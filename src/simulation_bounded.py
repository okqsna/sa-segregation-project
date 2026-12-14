import numpy as np


def create_population(group_w=100, group_b=100, tolerance_w=2, tolerance_b=2):
    populations = {}
    for group, size, maximum in [('W', group_w, tolerance_w), ('B', group_b, tolerance_b)]:
        if not isinstance(size, (int, np.integer)) or size < 1:
            raise ValueError('Group sizes must be positive integers.')
        if not np.isfinite(maximum) or maximum <= 0:
            raise ValueError('Maximum tolerances must be finite and positive.')
        # Midpoints of equally spaced tolerance bins, most tolerant first.
        populations[group] = maximum * (1 - (np.arange(size) + 0.5) / size)
    return populations


def choose_move(own, other, tolerances):
    ratio = other / own if own else (float('inf') if other else 0)
    if own > 0 and ratio > tolerances[own - 1] + 1e-12:
        return -1
    if own < len(tolerances) and ratio <= tolerances[own] + 1e-12:
        return 1
    return 0


def run(population, initial=(20, 20), order='W_first', max_rounds=2000):
    if order not in ('W_first', 'B_first'):
        raise ValueError('Choose W_first or B_first.')
    if not isinstance(max_rounds, int) or max_rounds < 1:
        raise ValueError('max_rounds must be a positive integer.')
    if len(initial) != 2 or any(not isinstance(v, (int, np.integer)) for v in initial):
        raise ValueError('Initial counts must be two integers.')
    counts = dict(zip(('W', 'B'), initial))
    if any(not 0 <= counts[g] <= len(population[g]) for g in counts):
        raise ValueError('Initial counts must lie within the group populations.')
    groups = ('W', 'B') if order == 'W_first' else ('B', 'W')
    history, actions = [list(initial)], ['Initial state']
    seen = {tuple(initial)}  # Round boundaries always have the same next group.
    reason = 'max_rounds'
    for round_index in range(max_rounds):
        moved = False
        for group in groups:
            other = 'B' if group == 'W' else 'W'
            change = choose_move(counts[group], counts[other], population[group])
            if change:
                counts[group] += change
                history.append([counts['W'], counts['B']])
                actions.append(f'{group} {"enters" if change > 0 else "leaves"}')
                moved = True
        if not moved:
            reason = 'equilibrium'
            break
        state = (counts['W'], counts['B'])
        if state in seen:
            reason = 'cycle'
            break
        seen.add(state)
    return {'population': population, 'history': np.array(history), 'actions': actions,
            'reason': reason, 'rounds': round_index + 1, 'order': order}
