"""External Simulator Adapter Contract (decision 0006).

Every adapter to an external simulator (SWMM, EPANET, urban cooling, climate
forcing) is admitted through one typed specification before any of its output
is read. The contract is standard-library only and never runs a simulator: it
declares what an adapter may claim, which units and pathways it reports, how
it is isolated, and it checks an adapter's reported ledger independently of the
simulator's own continuity figure.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re
from urllib.parse import urlsplit
from types import MappingProxyType
from typing import Any, Mapping

SI_UNITS = MappingProxyType({
    'volume': 'm3',
    'mass': 'kg',
    'energy': 'J',
    'length': 'm',
    'time': 's',
    'temperature': 'K',
    'pressure': 'Pa',
    'power': 'W',
    'volumetric_flow': 'm3 s-1',
    'mass_flow': 'kg s-1',
})

# Claims an adapter of each domain may make. A claim never crosses domains.
DOMAIN_CLAIMS = MappingProxyType({
    'URBAN_DRAINAGE': frozenset({'URBAN_DRAINAGE_CONTINUITY', 'URBAN_DRAINAGE_POLLUTANT_CUSTODY'}),
    'PRESSURIZED_WATER_NETWORK': frozenset({'PRESSURIZED_WATER_CONTINUITY', 'PRESSURIZED_WATER_QUALITY_CUSTODY'}),
    'URBAN_COOLING': frozenset({'URBAN_COOLING_ENERGY_BALANCE'}),
    'CLIMATE_FORCING': frozenset({'CLIMATE_FORCING_PROVENANCE'}),
})
# Real-world benefit claims stay NOT_EVALUATED everywhere in Earth Rehearsal.
NEVER_ADMITTED_CLAIMS = frozenset({'DISPOSAL_BENEFIT', 'LIFECYCLE_BENEFIT', 'ECOLOGICAL_BENEFIT', 'HEALTH_BENEFIT'})

# Material leaves a boundary only through a declared pathway; nothing is
# credited as destroyed, treated away or disposed of.
PATHWAY_ROLES = ('inflow', 'outflow', 'storage', 'terminal_custody')
EXECUTION_MODES = ('parse_only', 'subprocess')
NETWORK_POLICIES = ('none', 'restricted')
MAX_LEDGER_TOLERANCE = 1e-3

_TOP_LEVEL = ('adapter_id', 'adapter_version', 'simulator', 'provenance', 'boundary', 'isolation', 'claims', 'ledger_tolerance')
_BOUNDARY = ('domain', 'quantities', 'conserved', 'pathways', 'omitted_pathways', 'spatial_support', 'temporal_support')
_ISOLATION = ('execution', 'network_policy', 'network_admission', 'binary_sha256', 'wall_clock_s', 'memory_mb', 'writes')
_SHA256 = re.compile(r'[0-9a-f]{64}')
_IDENT = re.compile(r'[a-z][a-z0-9_.-]{0,63}')


class AdapterValidationError(ValueError):
    """Raised with every violated rule, in a deterministic order."""

    def __init__(self, errors: list[str]):
        self.errors = list(errors)
        super().__init__('; '.join(self.errors))


@dataclass(frozen=True)
class Quantity:
    name: str
    kind: str
    unit: str


@dataclass(frozen=True)
class AdapterBoundary:
    domain: str
    quantities: tuple[Quantity, ...]
    conserved: tuple[str, ...]
    pathways: Mapping[str, str]
    omitted_pathways: Mapping[str, str]
    spatial_support: Mapping[str, Any]
    temporal_support: Mapping[str, float]

    def unit_of(self, name: str) -> str:
        for quantity in self.quantities:
            if quantity.name == name:
                return quantity.unit
        raise KeyError(name)


@dataclass(frozen=True)
class AdapterSpec:
    adapter_id: str
    adapter_version: str
    simulator: Mapping[str, str]
    provenance: Mapping[str, str]
    boundary: AdapterBoundary
    isolation: Mapping[str, Any]
    claims: tuple[str, ...]
    ledger_tolerance: float


@dataclass(frozen=True)
class LedgerVerdict:
    quantity: str
    closed: bool
    residual: float
    scale: float
    terminal_custody: Mapping[str, float]
    reason: str


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _finite(value: Any) -> bool:
    """A real int or float exactly representable as a finite float (never bool).

    Integers that would lose precision in float conversion are refused, so no
    amount is silently rounded before the ledger sum.
    """
    if type(value) not in (int, float):
        return False
    try:
        converted = float(value)
    except OverflowError:
        return False
    return math.isfinite(converted) and (type(value) is float or int(converted) == value)


def _positive(value: Any) -> bool:
    return _finite(value) and value > 0


def _unknown(raw: Mapping, allowed: tuple[str, ...], where: str, errors: list[str]) -> None:
    for key in sorted(set(raw) - set(allowed), key=repr):
        errors.append(f'unknown field {where}{key}')


def _mapping(raw: Any, where: str, errors: list[str]) -> dict:
    if isinstance(raw, Mapping):
        if all(isinstance(key, str) for key in raw):
            return dict(raw)
        errors.append(f'{where} keys must be strings')
        return {}
    errors.append(f'{where} must be an object')
    return {}


def parse_spec(raw: Any) -> AdapterSpec:
    """Admit an adapter specification or raise with every violation found."""
    errors: list[str] = []
    raw = _mapping(raw, 'spec', errors)
    _unknown(raw, _TOP_LEVEL, '', errors)
    for key in ('adapter_id', 'adapter_version'):
        if not _text(raw.get(key)):
            errors.append(f'{key} required')
    if _text(raw.get('adapter_id')) and not _IDENT.fullmatch(raw['adapter_id']):
        errors.append('adapter_id must be a lowercase identifier')

    simulator = _mapping(raw.get('simulator'), 'simulator', errors)
    for key in ('name', 'version'):
        if not _text(simulator.get(key)):
            errors.append(f'simulator.{key} required')

    provenance = _mapping(raw.get('provenance'), 'provenance', errors)
    for key in ('source_url', 'license', 'artifact_sha256'):
        if not _text(provenance.get(key)):
            errors.append(f'provenance.{key} required')
    if _text(provenance.get('source_url')):
        try:
            url = urlsplit(provenance['source_url'])
            host = url.hostname
            url.port  # raises ValueError for a non-numeric or out-of-range port
        except ValueError:
            url, host = None, None
        if url is None or url.scheme != 'https' or not host:
            errors.append('provenance.source_url must be an https URL with a host')
    if _text(provenance.get('artifact_sha256')) and not _SHA256.fullmatch(provenance['artifact_sha256']):
        errors.append('provenance.artifact_sha256 must be 64 lowercase hex')

    boundary, domain = _parse_boundary(_mapping(raw.get('boundary'), 'boundary', errors), errors)
    isolation = _parse_isolation(_mapping(raw.get('isolation'), 'isolation', errors), errors)

    claims = raw.get('claims')
    if not isinstance(claims, list) or not claims or not all(_text(c) for c in claims):
        errors.append('claims must be a non-empty list of claim labels')
        claims = []
    allowed = DOMAIN_CLAIMS.get(domain, frozenset()) if domain else frozenset()
    for claim in claims:
        if claim in NEVER_ADMITTED_CLAIMS:
            errors.append(f'claim {claim} is never admitted by an adapter')
        elif domain and claim not in allowed:
            errors.append(f'claim {claim} is outside domain {domain}')
    if len(set(claims)) != len(claims):
        errors.append('claims must not repeat')

    tolerance = raw.get('ledger_tolerance')
    if not _positive(tolerance) or tolerance > MAX_LEDGER_TOLERANCE:
        errors.append('ledger_tolerance must be finite and in (0, 1e-3]')

    if errors:
        raise AdapterValidationError(errors)
    return AdapterSpec(
        adapter_id=raw['adapter_id'],
        adapter_version=raw['adapter_version'],
        simulator=MappingProxyType(simulator),
        provenance=MappingProxyType(provenance),
        boundary=boundary,
        isolation=MappingProxyType(isolation),
        claims=tuple(claims),
        ledger_tolerance=float(tolerance),
    )


def _parse_boundary(raw: dict, errors: list[str]) -> tuple[AdapterBoundary | None, str | None]:
    start = len(errors)
    _unknown(raw, _BOUNDARY, 'boundary.', errors)
    domain = raw.get('domain')
    if not isinstance(domain, str) or domain not in DOMAIN_CLAIMS:
        errors.append(f'boundary.domain must be one of {", ".join(sorted(DOMAIN_CLAIMS))}')
        domain = None

    quantities: list[Quantity] = []
    raw_quantities = raw.get('quantities')
    if not isinstance(raw_quantities, list) or not raw_quantities:
        errors.append('boundary.quantities must be a non-empty list')
        raw_quantities = []
    for index, item in enumerate(raw_quantities):
        item = _mapping(item, f'boundary.quantities[{index}]', errors)
        name = item.get('name')
        if not _text(name) or not _IDENT.fullmatch(name):
            errors.append(f'boundary.quantities[{index}]: name must be a lowercase identifier')
            continue
        kind, unit = item.get('kind'), item.get('unit')
        if not isinstance(kind, str) or kind not in SI_UNITS:
            errors.append(f'{name}: kind must be one of {", ".join(sorted(SI_UNITS))}')
        elif not _text(unit):
            errors.append(f'{name}: unit required')
        elif unit != SI_UNITS[kind]:
            errors.append(f"{name}: unit {unit!r} is not the SI unit {SI_UNITS[kind]!r} for {kind}")
        else:
            quantities.append(Quantity(name, kind, unit))
    names = [q.name for q in quantities]
    if len(set(names)) != len(names):
        errors.append('boundary.quantities must not repeat a name')

    conserved = raw.get('conserved')
    if not isinstance(conserved, list):
        errors.append('boundary.conserved must be a list')
        conserved = []
    for name in conserved:
        if not isinstance(name, str) or name not in names:
            errors.append(f'conserved quantity {name} is not declared')
    if all(isinstance(name, str) for name in conserved) and len(set(conserved)) != len(conserved):
        errors.append('boundary.conserved must not repeat a name')
    if domain in ('URBAN_DRAINAGE', 'PRESSURIZED_WATER_NETWORK', 'URBAN_COOLING') and not conserved:
        errors.append(f'domain {domain} must conserve at least one quantity')

    pathways: dict[str, str] = {}
    raw_pathways = raw.get('pathways')
    if not isinstance(raw_pathways, list):
        errors.append('boundary.pathways must be a list')
        raw_pathways = []
    for index, item in enumerate(raw_pathways):
        item = _mapping(item, f'boundary.pathways[{index}]', errors)
        name, role = item.get('name'), item.get('role')
        if not _text(name) or not _IDENT.fullmatch(name):
            errors.append(f'boundary.pathways[{index}]: name must be a lowercase identifier')
        elif role not in PATHWAY_ROLES:
            errors.append(f'pathway {name}: role {role!r} is not admitted (use one of {", ".join(PATHWAY_ROLES)})')
        elif name in pathways:
            errors.append(f'pathway {name} is declared twice')
        else:
            pathways[name] = role
    if conserved:
        for role in ('inflow', 'outflow', 'storage'):
            if role not in pathways.values():
                errors.append(f'conserving boundary needs at least one {role} pathway')

    omitted: dict[str, str] = {}
    raw_omitted = raw.get('omitted_pathways')
    if not isinstance(raw_omitted, list):
        errors.append('boundary.omitted_pathways must be a list (empty when nothing is omitted)')
        raw_omitted = []
    for index, item in enumerate(raw_omitted):
        item = _mapping(item, f'boundary.omitted_pathways[{index}]', errors)
        name = item.get('name')
        if not _text(name):
            errors.append(f'boundary.omitted_pathways[{index}]: name required')
        elif not _text(item.get('reason')):
            errors.append(f'omitted pathway {name} needs a reason')
        elif name in pathways or name in omitted:
            errors.append(f'omitted pathway {name} is also declared')
        else:
            omitted[name] = item['reason']

    spatial = _mapping(raw.get('spatial_support'), 'boundary.spatial_support', errors)
    if spatial.get('kind') not in ('point', 'network', 'grid', 'region'):
        errors.append('boundary.spatial_support.kind must be point, network, grid or region')
    temporal = _mapping(raw.get('temporal_support'), 'boundary.temporal_support', errors)
    for key in ('step_s', 'duration_s'):
        if not _positive(temporal.get(key)):
            errors.append(f'boundary.temporal_support.{key} must be a positive finite number')
    if _positive(temporal.get('step_s')) and _positive(temporal.get('duration_s')) and temporal['step_s'] > temporal['duration_s']:
        errors.append('boundary.temporal_support.step_s exceeds duration_s')

    if errors[start:]:
        return None, domain
    boundary = AdapterBoundary(
        domain=domain,
        quantities=tuple(quantities),
        conserved=tuple(conserved),
        pathways=MappingProxyType(pathways),
        omitted_pathways=MappingProxyType(omitted),
        spatial_support=MappingProxyType(spatial),
        temporal_support=MappingProxyType({k: float(temporal[k]) for k in ('step_s', 'duration_s')}),
    )
    return boundary, domain


def _parse_isolation(raw: dict, errors: list[str]) -> dict:
    _unknown(raw, _ISOLATION, 'isolation.', errors)
    execution = raw.get('execution')
    if execution not in EXECUTION_MODES:
        errors.append("isolation.execution must be 'parse_only' or 'subprocess'")
    policy = raw.get('network_policy')
    if policy not in NETWORK_POLICIES:
        errors.append("isolation.network_policy must be 'none' or 'restricted'")
    elif policy != 'none' and not _text(raw.get('network_admission')):
        errors.append(f"isolation.network_policy {policy!r} requires an explicit network_admission")
    if execution == 'subprocess':
        binary = raw.get('binary_sha256')
        if not _text(binary):
            errors.append('isolation.binary_sha256 required for subprocess execution')
        elif not _SHA256.fullmatch(binary):
            errors.append('isolation.binary_sha256 must be 64 lowercase hex')
        if not _positive(raw.get('wall_clock_s')):
            errors.append('isolation.wall_clock_s must be a positive finite number')
        if type(raw.get('memory_mb')) is not int or raw['memory_mb'] <= 0:
            errors.append('isolation.memory_mb must be a positive integer')
        if raw.get('writes') != 'run_directory_only':
            errors.append("isolation.writes must be 'run_directory_only'")
    elif execution == 'parse_only':
        for key in ('binary_sha256', 'wall_clock_s', 'memory_mb', 'writes'):
            if key in raw:
                errors.append(f'isolation.{key} is only meaningful for subprocess execution')
    return raw


def check_ledger(spec: AdapterSpec, ledger: Any) -> LedgerVerdict:
    """Close one conserved quantity's ledger without trusting the simulator.

    The adapter reports a non-negative amount for every declared pathway (storage
    is the signed change over the run). The residual is recomputed here as
    inflow - outflow - terminal custody - storage change and must stay within
    the spec's tolerance relative to the amount available to the boundary
    (inflow plus storage released); with nothing available it must be exactly 0.
    """
    errors: list[str] = []
    ledger = _mapping(ledger, 'ledger', errors)
    if errors:
        raise AdapterValidationError(errors)
    _unknown(ledger, ('quantity', 'unit', 'flows'), 'ledger.', errors)
    quantity = ledger.get('quantity')
    boundary = spec.boundary
    if quantity not in boundary.conserved:
        raise AdapterValidationError([f'{quantity} is not a conserved quantity of adapter {spec.adapter_id}'])
    declared_unit = boundary.unit_of(quantity)
    if ledger.get('unit') != declared_unit:
        errors.append(f"ledger unit {ledger.get('unit')!r} does not match declared {declared_unit!r}")
    flows = _mapping(ledger.get('flows'), 'ledger.flows', errors)
    for name in sorted(set(flows) - set(boundary.pathways)):
        errors.append(f'undeclared pathway {name}')
    for name in sorted(set(boundary.pathways) - set(flows)):
        errors.append(f'missing declared pathway {name}')
    for name in sorted(set(flows) & set(boundary.pathways)):
        value = flows[name]
        if not _finite(value):
            errors.append(f'pathway {name}: amount must be a finite number exactly representable as a float')
        elif value < 0 and boundary.pathways[name] != 'storage':
            errors.append(f'pathway {name}: amount must be non-negative')
    if errors:
        raise AdapterValidationError(errors)

    sign = {'inflow': 1.0, 'outflow': -1.0, 'terminal_custody': -1.0, 'storage': -1.0}
    try:
        # One exactly rounded sum over signed amounts, so no pathway is lost to
        # cancellation between partial totals.
        residual = math.fsum(sign[role] * float(flows[name]) for name, role in boundary.pathways.items())
        inflow = math.fsum(float(flows[n]) for n, r in boundary.pathways.items() if r == 'inflow')
        release = math.fsum(-float(flows[n]) for n, r in boundary.pathways.items() if r == 'storage' and flows[n] < 0)
        scale = inflow + release
    except OverflowError:
        raise AdapterValidationError(['ledger totals are not representable as finite numbers']) from None
    if not (math.isfinite(residual) and math.isfinite(scale)):
        raise AdapterValidationError(['ledger totals are not representable as finite numbers'])
    # Material available to the boundary is inflow plus storage released. With
    # none available, only an exactly zero residual closes.
    closed = abs(residual) <= spec.ledger_tolerance * scale
    custody = {n: float(flows[n]) for n, r in boundary.pathways.items() if r == 'terminal_custody'}
    reason = 'closed within tolerance' if closed else (
        f'residual {residual:.12g} {declared_unit} exceeds {spec.ledger_tolerance:g} of available amount {scale:.12g}')
    return LedgerVerdict(quantity, closed, residual, scale, MappingProxyType(custody), reason)


def admit_claim(spec: AdapterSpec, claim: str) -> str:
    """Return the claim if this adapter declared it; refuse anything else."""
    if not isinstance(claim, str):
        raise AdapterValidationError(['claim must be a string label'])
    if claim in NEVER_ADMITTED_CLAIMS:
        raise AdapterValidationError([f'claim {claim} is never admitted by an adapter'])
    if claim not in spec.claims:
        raise AdapterValidationError([f'claim {claim} is not declared by adapter {spec.adapter_id}'])
    return claim
