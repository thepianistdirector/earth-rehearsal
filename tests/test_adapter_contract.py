"""External Simulator Adapter Contract: admission, ledger and claim falsifiers."""
from __future__ import annotations

import copy
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.adapter_contract import (
    AdapterBoundary,
    AdapterSpec,
    AdapterValidationError,
    admit_claim,
    check_ledger,
    parse_spec,
)

FIXTURE_SHA = 'a' * 64
BINARY_SHA = 'b' * 64


def drainage_spec() -> dict:
    """A parse-only SWMM report adapter: no binary runs, no network."""
    return {
        'adapter_id': 'swmm-report',
        'adapter_version': '0.1.0',
        'simulator': {'name': 'EPA SWMM', 'version': '5.2.4'},
        'provenance': {
            'source_url': 'https://www.epa.gov/water-research/storm-water-management-model-swmm',
            'license': 'public-domain',
            'artifact_sha256': FIXTURE_SHA,
        },
        'boundary': {
            'domain': 'URBAN_DRAINAGE',
            'quantities': [
                {'name': 'runoff_volume', 'kind': 'volume', 'unit': 'm3'},
                {'name': 'tss_mass', 'kind': 'mass', 'unit': 'kg'},
            ],
            'conserved': ['runoff_volume', 'tss_mass'],
            'pathways': [
                {'name': 'rainfall', 'role': 'inflow'},
                {'name': 'outfall', 'role': 'outflow'},
                {'name': 'evaporation', 'role': 'outflow'},
                {'name': 'infiltration', 'role': 'outflow'},
                {'name': 'node_storage', 'role': 'storage'},
                {'name': 'capture_sump', 'role': 'terminal_custody'},
            ],
            'omitted_pathways': [
                {'name': 'groundwater_return', 'reason': 'not simulated by the declared SWMM options'},
            ],
            'spatial_support': {'kind': 'network', 'element_count': 12},
            'temporal_support': {'step_s': 60.0, 'duration_s': 86400.0},
        },
        'isolation': {'execution': 'parse_only', 'network_policy': 'none'},
        'claims': ['URBAN_DRAINAGE_CONTINUITY'],
        'ledger_tolerance': 1e-6,
    }


def subprocess_spec() -> dict:
    spec = drainage_spec()
    spec['isolation'] = {
        'execution': 'subprocess',
        'network_policy': 'none',
        'binary_sha256': BINARY_SHA,
        'wall_clock_s': 600.0,
        'memory_mb': 2048,
        'writes': 'run_directory_only',
    }
    return spec


def balanced_ledger() -> dict:
    return {
        'quantity': 'runoff_volume',
        'unit': 'm3',
        'flows': {
            'rainfall': 1000.0,
            'outfall': 700.0,
            'evaporation': 50.0,
            'infiltration': 150.0,
            'node_storage': 60.0,
            'capture_sump': 40.0,
        },
    }


class AdapterSpecAdmissionTests(unittest.TestCase):
    def test_valid_parse_only_and_subprocess_specs_are_admitted(self) -> None:
        spec = parse_spec(drainage_spec())
        self.assertIsInstance(spec, AdapterSpec)
        self.assertIsInstance(spec.boundary, AdapterBoundary)
        self.assertEqual(spec.boundary.domain, 'URBAN_DRAINAGE')
        self.assertEqual(spec.boundary.unit_of('tss_mass'), 'kg')
        self.assertEqual(parse_spec(subprocess_spec()).isolation['binary_sha256'], BINARY_SHA)

    def test_every_supported_domain_has_a_valid_minimal_spec(self) -> None:
        cases = {
            'PRESSURIZED_WATER_NETWORK': ('demand_volume', 'volume', 'm3', ['PRESSURIZED_WATER_CONTINUITY']),
            'URBAN_COOLING': ('sensible_heat', 'energy', 'J', ['URBAN_COOLING_ENERGY_BALANCE']),
            'CLIMATE_FORCING': ('precipitation_depth', 'length', 'm', ['CLIMATE_FORCING_PROVENANCE']),
        }
        for domain, (name, kind, unit, claims) in cases.items():
            raw = drainage_spec()
            raw['boundary']['domain'] = domain
            raw['boundary']['quantities'] = [{'name': name, 'kind': kind, 'unit': unit}]
            raw['boundary']['conserved'] = [] if domain == 'CLIMATE_FORCING' else [name]
            raw['claims'] = claims
            with self.subTest(domain=domain):
                self.assertEqual(parse_spec(raw).boundary.domain, domain)

    def assertRejected(self, raw: dict, fragment: str) -> AdapterValidationError:
        with self.assertRaises(AdapterValidationError) as caught:
            parse_spec(raw)
        self.assertTrue(
            any(fragment in error for error in caught.exception.errors),
            f'{fragment!r} not in {caught.exception.errors}',
        )
        return caught.exception

    def test_missing_unit_is_rejected(self) -> None:
        raw = drainage_spec()
        del raw['boundary']['quantities'][0]['unit']
        self.assertRejected(raw, 'runoff_volume: unit required')

    def test_unit_mismatch_with_si_kind_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['boundary']['quantities'][0]['unit'] = 'ft3'
        self.assertRejected(raw, "runoff_volume: unit 'ft3' is not the SI unit 'm3' for volume")

    def test_missing_provenance_is_rejected(self) -> None:
        for field in ('source_url', 'license', 'artifact_sha256'):
            raw = drainage_spec()
            del raw['provenance'][field]
            with self.subTest(field=field):
                self.assertRejected(raw, f'provenance.{field} required')

    def test_malformed_artifact_hash_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['provenance']['artifact_sha256'] = 'not-a-hash'
        self.assertRejected(raw, 'provenance.artifact_sha256 must be 64 lowercase hex')

    def test_network_without_explicit_admission_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['isolation']['network_policy'] = 'restricted'
        self.assertRejected(raw, "network_policy 'restricted' requires an explicit network_admission")
        raw['isolation']['network_admission'] = 'docs/decisions/0099-example.md'
        self.assertEqual(parse_spec(raw).isolation['network_policy'], 'restricted')

    def test_full_network_is_never_admitted(self) -> None:
        raw = drainage_spec()
        raw['isolation'].update(network_policy='full', network_admission='anything')
        self.assertRejected(raw, "network_policy must be 'none' or 'restricted'")

    def test_forbidden_execution_authority_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['isolation']['execution'] = 'shell'
        self.assertRejected(raw, "isolation.execution must be 'parse_only' or 'subprocess'")

    def test_subprocess_without_pinned_binary_or_bounds_is_rejected(self) -> None:
        for field, fragment in (
            ('binary_sha256', 'isolation.binary_sha256 required for subprocess execution'),
            ('wall_clock_s', 'isolation.wall_clock_s must be a positive finite number'),
            ('memory_mb', 'isolation.memory_mb must be a positive integer'),
            ('writes', "isolation.writes must be 'run_directory_only'"),
        ):
            raw = subprocess_spec()
            del raw['isolation'][field]
            with self.subTest(field=field):
                self.assertRejected(raw, fragment)

    def test_conserved_quantity_must_be_declared(self) -> None:
        raw = drainage_spec()
        raw['boundary']['conserved'].append('nitrate_mass')
        self.assertRejected(raw, 'conserved quantity nitrate_mass is not declared')

    def test_omitted_pathway_needs_a_reason(self) -> None:
        raw = drainage_spec()
        raw['boundary']['omitted_pathways'][0]['reason'] = ' '
        self.assertRejected(raw, 'omitted pathway groundwater_return needs a reason')

    def test_destruction_or_transformation_credit_is_not_a_pathway_role(self) -> None:
        raw = drainage_spec()
        raw['boundary']['pathways'].append({'name': 'treated_away', 'role': 'destroyed'})
        self.assertRejected(raw, "pathway treated_away: role 'destroyed' is not admitted")

    def test_conserving_domain_needs_inflow_outflow_and_storage(self) -> None:
        raw = drainage_spec()
        raw['boundary']['pathways'] = [p for p in raw['boundary']['pathways'] if p['role'] != 'storage']
        self.assertRejected(raw, 'conserving boundary needs at least one storage pathway')

    def test_claim_outside_the_domain_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['claims'].append('PRESSURIZED_WATER_CONTINUITY')
        self.assertRejected(raw, 'claim PRESSURIZED_WATER_CONTINUITY is outside domain URBAN_DRAINAGE')

    def test_benefit_claims_are_never_admitted(self) -> None:
        for claim in ('DISPOSAL_BENEFIT', 'LIFECYCLE_BENEFIT', 'ECOLOGICAL_BENEFIT', 'HEALTH_BENEFIT'):
            raw = drainage_spec()
            raw['claims'].append(claim)
            with self.subTest(claim=claim):
                self.assertRejected(raw, f'claim {claim} is never admitted by an adapter')

    def test_loose_ledger_tolerance_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['ledger_tolerance'] = 0.05
        self.assertRejected(raw, 'ledger_tolerance must be finite and in (0, 1e-3]')

    def test_unhashable_domain_or_kind_is_rejected_not_crashed(self) -> None:
        raw = drainage_spec()
        raw['boundary']['domain'] = ['URBAN_DRAINAGE']
        self.assertRejected(raw, 'boundary.domain must be one of')
        raw = drainage_spec()
        raw['boundary']['quantities'][0]['kind'] = ['volume']
        self.assertRejected(raw, 'runoff_volume: kind must be one of')

    def test_hostless_or_non_https_source_url_is_rejected(self) -> None:
        for url in ('https://', 'https:///path', 'http://example.org/swmm', 'ftp://example.org',
                    'https://example.org:bogus/data', 'https://example.org:99999/data'):
            raw = drainage_spec()
            raw['provenance']['source_url'] = url
            with self.subTest(url=url):
                self.assertRejected(raw, 'provenance.source_url must be an https URL with a host')

    def test_repeated_or_non_string_conserved_name_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['boundary']['conserved'] = ['runoff_volume', 'runoff_volume']
        self.assertRejected(raw, 'boundary.conserved must not repeat a name')
        raw = drainage_spec()
        raw['boundary']['conserved'] = [['runoff_volume']]
        self.assertRejected(raw, "conserved quantity ['runoff_volume'] is not declared")

    def test_non_string_keys_and_unrepresentable_numbers_are_rejected_not_crashed(self) -> None:
        raw = drainage_spec()
        raw['isolation'][1] = 'x'
        self.assertRejected(raw, 'isolation keys must be strings')
        raw = subprocess_spec()
        raw['isolation']['wall_clock_s'] = 10 ** 400
        self.assertRejected(raw, 'isolation.wall_clock_s must be a positive finite number')
        raw = drainage_spec()
        raw['boundary']['temporal_support']['duration_s'] = 10 ** 400
        self.assertRejected(raw, 'boundary.temporal_support.duration_s must be a positive finite number')

    def test_unknown_top_level_field_is_rejected(self) -> None:
        raw = drainage_spec()
        raw['shell_command'] = 'swmm5 model.inp'
        self.assertRejected(raw, 'unknown field shell_command')

    def test_all_errors_are_reported_in_a_deterministic_order(self) -> None:
        raw = drainage_spec()
        del raw['provenance']['license']
        raw['boundary']['quantities'][0]['unit'] = 'L'
        raw['boundary']['temporal_support']['step_s'] = 172800.0
        raw['isolation']['network_policy'] = 'restricted'
        raw['claims'].append('PRESSURIZED_WATER_CONTINUITY')
        expected = [
            'provenance.license required',
            "runoff_volume: unit 'L' is not the SI unit 'm3' for volume",
            'conserved quantity runoff_volume is not declared',
            'boundary.temporal_support.step_s exceeds duration_s',
            "isolation.network_policy 'restricted' requires an explicit network_admission",
            'claim PRESSURIZED_WATER_CONTINUITY is outside domain URBAN_DRAINAGE',
        ]
        for _ in range(2):
            with self.assertRaises(AdapterValidationError) as caught:
                parse_spec(copy.deepcopy(raw))
            self.assertEqual(caught.exception.errors, expected)


class LedgerFalsifierTests(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = parse_spec(drainage_spec())

    def test_balanced_ledger_passes_with_independent_residual(self) -> None:
        verdict = check_ledger(self.spec, balanced_ledger())
        self.assertTrue(verdict.closed)
        self.assertEqual(verdict.residual, 0.0)
        self.assertEqual(verdict.terminal_custody, {'capture_sump': 40.0})

    def test_mass_leak_beyond_tolerance_is_rejected(self) -> None:
        ledger = balanced_ledger()
        ledger['flows']['outfall'] -= 0.01
        verdict = check_ledger(self.spec, ledger)
        self.assertFalse(verdict.closed)
        self.assertTrue(math.isclose(verdict.residual, 0.01, rel_tol=1e-9))
        self.assertIn('residual', verdict.reason)

    def test_undeclared_pathway_is_rejected(self) -> None:
        ledger = balanced_ledger()
        ledger['flows']['vanished'] = 0.0
        with self.assertRaisesRegex(AdapterValidationError, 'undeclared pathway vanished'):
            check_ledger(self.spec, ledger)

    def test_missing_declared_pathway_is_rejected(self) -> None:
        ledger = balanced_ledger()
        del ledger['flows']['capture_sump']
        with self.assertRaisesRegex(AdapterValidationError, 'missing declared pathway capture_sump'):
            check_ledger(self.spec, ledger)

    def test_wrong_unit_or_unconserved_quantity_is_rejected(self) -> None:
        ledger = balanced_ledger()
        ledger['unit'] = 'L'
        with self.assertRaisesRegex(AdapterValidationError, "unit 'L' does not match declared 'm3'"):
            check_ledger(self.spec, ledger)
        ledger = balanced_ledger()
        ledger['quantity'] = 'nitrate_mass'
        with self.assertRaisesRegex(AdapterValidationError, 'nitrate_mass is not a conserved quantity'):
            check_ledger(self.spec, ledger)

    def test_negative_or_nonfinite_flows_are_rejected(self) -> None:
        for bad in (-1.0, math.nan, math.inf, True, '1'):
            ledger = balanced_ledger()
            ledger['flows']['evaporation'] = bad
            with self.subTest(value=bad), self.assertRaises(AdapterValidationError):
                check_ledger(self.spec, ledger)

    def test_storage_release_is_signed_and_still_balances(self) -> None:
        ledger = balanced_ledger()
        ledger['flows']['node_storage'] = -40.0
        ledger['flows']['outfall'] = 800.0
        self.assertTrue(check_ledger(self.spec, ledger).closed)


    def test_cancellation_cannot_hide_a_pathway(self) -> None:
        ledger = balanced_ledger()
        ledger['flows'] = {name: 0.0 for name in ledger['flows']}
        ledger['flows'].update(node_storage=-1e20, outfall=1e20, capture_sump=1.0)
        verdict = check_ledger(self.spec, ledger)
        self.assertEqual(verdict.residual, -1.0)

    def test_zero_available_amount_requires_an_exact_balance(self) -> None:
        ledger = balanced_ledger()
        ledger['flows'] = {name: 0.0 for name in ledger['flows']}
        ledger['flows'].update(node_storage=-40.0, outfall=40.0)
        self.assertTrue(check_ledger(self.spec, ledger).closed)
        ledger['flows'].update(node_storage=0.0, outfall=1e-310)
        verdict = check_ledger(self.spec, ledger)
        self.assertFalse(verdict.closed)
        self.assertLess(verdict.residual, 0.0)

    def test_unrepresentable_amounts_and_totals_are_rejected_not_crashed(self) -> None:
        ledger = balanced_ledger()
        ledger['flows']['outfall'] = 10 ** 400
        with self.assertRaisesRegex(AdapterValidationError, 'pathway outfall: amount must be a finite number'):
            check_ledger(self.spec, ledger)
        ledger = balanced_ledger()
        ledger['flows'].update(outfall=1e308, evaporation=1e308)
        with self.assertRaisesRegex(AdapterValidationError, 'not representable as finite numbers'):
            check_ledger(self.spec, ledger)

    def test_integer_amounts_that_lose_precision_are_rejected(self) -> None:
        raw = drainage_spec()
        raw['ledger_tolerance'] = 1e-20
        spec = parse_spec(raw)
        ledger = balanced_ledger()
        ledger['flows'] = {name: 0 for name in ledger['flows']}
        ledger['flows'].update(rainfall=2 ** 53 + 1, outfall=2 ** 53)
        with self.assertRaisesRegex(AdapterValidationError, 'pathway rainfall: amount must be a finite number exactly representable'):
            check_ledger(spec, ledger)
        ledger['flows'].update(rainfall=2 ** 53, outfall=2 ** 53 - 1)
        verdict = check_ledger(spec, ledger)
        self.assertEqual(verdict.residual, 1.0)
        self.assertFalse(verdict.closed)

    def test_non_string_flow_keys_are_rejected(self) -> None:
        ledger = balanced_ledger()
        ledger['flows'][('tuple',)] = 1.0
        with self.assertRaisesRegex(AdapterValidationError, 'ledger.flows keys must be strings'):
            check_ledger(self.spec, ledger)

class ClaimSeparationTests(unittest.TestCase):
    def test_admitted_claim_passes_and_cross_domain_claim_is_refused(self) -> None:
        spec = parse_spec(drainage_spec())
        self.assertEqual(admit_claim(spec, 'URBAN_DRAINAGE_CONTINUITY'), 'URBAN_DRAINAGE_CONTINUITY')
        with self.assertRaisesRegex(AdapterValidationError, 'not declared by adapter swmm-report'):
            admit_claim(spec, 'PRESSURIZED_WATER_CONTINUITY')
        with self.assertRaisesRegex(AdapterValidationError, 'never admitted'):
            admit_claim(spec, 'HEALTH_BENEFIT')
        with self.assertRaisesRegex(AdapterValidationError, 'claim must be a string label'):
            admit_claim(spec, ['URBAN_DRAINAGE_CONTINUITY'])


if __name__ == '__main__':
    unittest.main()
