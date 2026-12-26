def simulate(arrivals, a_capacity, b_capacity):
    if a_capacity < 0 or b_capacity < 0:
        raise ValueError('Capacity')
    a = b = finished = 0
    trace = []
    for t, n in enumerate(arrivals):
        if n < 0:
            raise ValueError('Arrival')
        a += n
        done = min(b, b_capacity)
        b -= done
        finished += done
        moved = min(a, a_capacity)
        a -= moved
        b += moved
        trace.append({'tick': t, 'queue_a': a, 'queue_b': b, 'finished': finished})
    return trace
if __name__ == '__main__':
    print(simulate([4, 4, 4, 0, 0], 3, 2))
