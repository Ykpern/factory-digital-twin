from factory_flow import simulate
r = simulate([2, 0, 0], 2, 1)
assert r[-1]['finished'] == 2 and r[-1]['queue_b'] == 0
assert all((x['finished'] <= 2 for x in r))
print('Factory tests passed')
