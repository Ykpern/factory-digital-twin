"""Compare production-line capacity scenarios, calculate throughput, unfinished work and queue peaks, and identify the best simulated configuration."""
from factory_flow import simulate

def base_run(data):
    arrivals = data['arrivals']
    reports = []
    for case in data['scenarios']:
        states = simulate(arrivals, case['stage_a'], case['stage_b'])
        if not states:
            raise ValueError('Arrival history required')
        last = states[-1]
        reports.append({'id': case['id'], 'finished': last['finished'], 'unfinished': last['queue_a'] + last['queue_b'], 'peak_queue': max((s['queue_a'] + s['queue_b'] for s in states)), 'trace': states, 'conserved': last['finished'] + last['queue_a'] + last['queue_b'] == sum(arrivals)})
    return {'scenarios': reports, 'best': max(reports, key=lambda r: (r['finished'], -r['peak_queue']))['id']}


from capacity_search import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
