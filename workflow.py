"""Compare production-line capacity scenarios, calculate throughput, unfinished work and queue peaks, and identify the best simulated configuration."""
from app import simulate

def run(data):
    arrivals = data['arrivals']
    reports = []
    for case in data['scenarios']:
        states = simulate(arrivals, case['stage_a'], case['stage_b'])
        if not states:
            raise ValueError('Arrival history required')
        last = states[-1]
        reports.append({'id': case['id'], 'finished': last['finished'], 'unfinished': last['queue_a'] + last['queue_b'], 'peak_queue': max((s['queue_a'] + s['queue_b'] for s in states)), 'trace': states, 'conserved': last['finished'] + last['queue_a'] + last['queue_b'] == sum(arrivals)})
    return {'scenarios': reports, 'best': max(reports, key=lambda r: (r['finished'], -r['peak_queue']))['id']}
