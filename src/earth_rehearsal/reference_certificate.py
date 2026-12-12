"""Local ODE residual certificates; never generate or replace a retained trajectory.

A degree-12 endpoint identity with a rigorous induced-norm remainder verifies
piecewise affine physics. Direct flux derivatives are independent of both kernels.
"""
import math
from operator import pos
from .network_layout import Layout


def certificate(study, segment, arm, active, x, y, dt, time_error=0.0):
    layout=Layout(study); nodes={n['id']:n for n in study['nodes']}; at=layout.at
    devices={c['edge']:c for c in study['capture']}
    factor=study['source_factor']['value'] if arm=='SOURCE_REDUCTION' else 1.0
    # Resolve coordinates and coefficients once: derivative() runs 28 times per interval.
    # Every sum below keeps the per-coordinate order and operands of the direct loops.
    forced=[(at('mass',n['id'],c),at('source',n['id'],c),segment['sources'][n['id']][c]['value']*factor) for n in study['nodes'] for c in layout.classes]
    waters=[(at('water',e['id']),segment['flows'][e['id']]['value']) for e in study['edges']]
    fluxes=[]
    for edge in study['edges']:
        if edge['from']=='outside':continue
        flow=segment['flows'][edge['id']]['value'];device=devices.get(edge['id'])
        for cls in study['classes']:
            name=cls['id'];receiver=at('escaped',edge['id'],name) if edge['to']=='outside' else at('mass',edge['to'],name)
            fluxes.append((at('mass',edge['from'],name),flow*cls['mobility']['value']/nodes[edge['from']]['volume']['value'],at('edge',edge['id'],name),receiver,
                           device['fraction']['value'] if device and device['id'] in active else None,at('captured',device['id'],name) if device else None,at('stored',device['id'],name) if device else None))
    conversions=[(at('mass',cv['node'],cv['from_class']),at('mass',cv['node'],cv['to_class']),at('converted',cv['id']),cv['rate']['value']) for cv in study['conversions']]
    storages=[(at('stored',c['id'],cls),at('unknown',c['id'],cls),at('released',c['id'],cls),at('leaked',c['id'],cls),at('mass',c['leak_destination'],cls),c['release_rate']['value'],c['leak_rate']['value']) for c in study['capture'] for cls in layout.classes]
    def derivative(v, forcing, absolute=False):
        d=[0.0]*len(v);size=abs if absolute else pos
        if forcing:
            for mass,source,flux in forced:d[mass]+=size(flux);d[source]+=size(flux)
            for water,flow in waters:d[water]+=size(flow)
        for origin,rate,edge,receiver,fraction,captured,stored in fluxes:
            flux=rate*v[origin];intercepted=flux*fraction if fraction is not None else 0.0
            d[origin]+=size(-flux);d[edge]+=size(flux);d[receiver]+=size(flux-intercepted)
            if captured is not None:d[captured]+=size(intercepted);d[stored]+=size(intercepted)
        for origin,target,ledger,rate in conversions:
            flux=v[origin]*rate
            d[origin]+=size(-flux);d[target]+=size(flux);d[ledger]+=size(flux)
        for stored,unknown,released,leaked,mass,release_rate,leak_rate in storages:
            release=v[stored]*release_rate;leak=v[stored]*leak_rate
            d[stored]+=size(-release-leak);d[unknown]+=size(release);d[released]+=size(release);d[leaked]+=size(leak);d[mass]+=size(leak)
        return d
    # Four times the sum of physical transfer coefficients bounds every absolute
    # row sum, including capture partitions and cumulative diagnostic coordinates.
    rates=[segment['flows'][e['id']]['value']/nodes[e['from']]['volume']['value']*c['mobility']['value'] for e in study['edges'] if e['from']!='outside' for c in study['classes']]
    rates.extend(c['rate']['value'] for c in study['conversions'])
    rates.extend(c[k]['value'] for c in study['capture'] for k in ('release_rate','leak_rate'))
    norm=4*math.fsum(rates);z=norm*dt
    if dt<0 or z>16:raise ValueError('reference certificate interval exceeds admitted residual budget')
    first=derivative(x,True);term=[dt*v for v in first];columns=[[a,b] for a,b in zip(x,term)]
    bound=[abs(v) for v in term]
    for degree in range(2,13):
        bound=[dt/degree*v for v in derivative(bound,False,True)]
        term=[dt/degree*v for v in derivative(term,False)]
        for col,v in zip(columns,term):col.append(v)
    # Positive Taylor tail through degree 16 plus a valid uniform norm bound
    # on all later powers. Multiplying individual coordinates by exp(z)
    # would miss mass first reachable after degree 13.
    tails=[[] for _ in x]
    for degree in range(13,17):
        bound=[dt/degree*v for v in derivative(bound,False,True)]
        for col,v in zip(tails,bound):col.append(v)
    uniform=max(bound,default=0.0)*z/17*math.exp(z)
    bounds=[math.fsum(col)+uniform for col in tails]
    # Absolute event times are rounded separately from the producer's local
    # propagation duration. Bound their uncertainty by the endpoint rate scale.
    end_rate=derivative(y,True)
    time_bounds=[time_error*max(abs(a),abs(b))*math.exp(z) for a,b in zip(first,end_rate)]
    for i,(col,actual) in enumerate(zip(columns,y)):
        expected=math.fsum(col)
        rounding=256*math.ulp(max(abs(x[i]),abs(actual),math.fsum(abs(v) for v in col),1e-300))
        if abs(expected-actual)>bounds[i]+rounding+time_bounds[i]:
            raise ValueError('reference ODE residual failed for '+str(layout.slots[i]))
