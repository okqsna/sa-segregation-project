import numpy as np
import pandas as pd

def summarize_metrics(results, column='condition', reference=None):
    rows = []
    for label, result in results.items():
        start_w, start_b = result['history'][0]
        w, b = result['history'][-1]
        row = {column: label, 'initial_W': start_w, 'initial_B': start_b,
               'final_W': w, 'final_B': b,
               'moves': len(result['history']) - 1, 'reason': result['reason']}
        if reference is not None:
            distances = np.abs(result['history'] - np.asarray(reference)).sum(axis=1)
            row.update(initial_distance=distances[0], final_distance=distances[-1],
                       returned=bool(distances[-1] == 0))
        rows.append(row)
    return pd.DataFrame(rows)
