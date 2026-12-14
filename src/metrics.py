import numpy as np
import pandas as pd
from src.board import (EMPTY, GROUP_A, GROUP_B, create_board, neighbor_counts, is_satisfied)

def ci(values):
    values = np.asarray(values, dtype=float)
    mean = values.mean()
    error = 1.96 * values.std(ddof=1) / np.sqrt(len(values))
    return mean, error

def board_metrics(board, rule, radius=1):
    positions = [(r, c) for r, row in enumerate(board) for c, cell in enumerate(row) if cell != EMPTY]
    counts = [neighbor_counts(board, r, c, board[r][c], radius) for r, c in positions]

    n = len(positions)
    shares = [same / occupied for same, occupied in counts if occupied > 0]

    return {
        "same_share": np.mean(shares) if shares else np.nan,
        "homogeneous_share": (sum(same == occupied for same, occupied in counts) / n if n else np.nan),
        "isolated_share": (sum(occupied == 0 for same, occupied in counts) / n if n else np.nan),
        "unhappy_share": (sum(not is_satisfied(board, r, c, rule, radius) for r, c in positions) / n if n else np.nan)
    }

def group_ratios(board, radius=1):
    """Like-to-unlike neighbor ratio of each group, summed over its members.

    This is Schelling's measure for unequal numbers (pp. 160-161): in Figure 13
    the minority's ratio goes from about 1:2 to 2:1.
    """
    totals = {GROUP_A: [0, 0], GROUP_B: [0, 0]}
    for r, row in enumerate(board):
        for c, cell in enumerate(row):
            if cell != EMPTY:
                same, occupied = neighbor_counts(board, r, c, cell, radius)
                totals[cell][0] += same
                totals[cell][1] += occupied - same
    return {f"like_unlike_{name}": (same / unlike if unlike else np.inf)
            for name, (same, unlike) in zip("ab", (totals[GROUP_A], totals[GROUP_B]))}


def summarize_metrics(experiments, column="rule"):
    rows = []

    for condition, results in experiments.items():
        for metric in results[0]["after"]:
            before = np.array([row["before"][metric] for row in results])
            after = np.array([row["after"][metric] for row in results])

            before_mean, before_error = ci(before)
            after_mean, after_error = ci(after)
            change, change_error = ci(after - before)

            rows.append({
                column: condition,
                "metric": metric,
                "before_mean": before_mean,
                "before_ci95": before_error,
                "after_mean": after_mean,
                "after_ci95": after_error,
                "change_mean": change,
                "change_ci95": change_error
            })

    return pd.DataFrame(rows)

from itertools import groupby
from src.simulation_1d import neighbor_counts as line_neighbor_counts
from src.simulation_1d import is_satisfied as line_is_satisfied, clusters


def line_metrics(line, rule, radius=4):
    counts = [line_neighbor_counts(line, i, radius) for i in range(len(line))]
    n = len(line)
    shares = [same / total for same, total in counts if total > 0]
    total_neighbors = sum(total for same, total in counts)
    sizes = clusters(line)
    minority_sizes = [len(list(members)) for group, members in groupby(line) if group == GROUP_B]

    return {
        "same_share": np.mean(shares) if shares else np.nan,
        "homogeneous_share": sum(same == total for same, total in counts) / n if n else np.nan,
        "unhappy_share": (
            sum(not line_is_satisfied(line, i, rule, radius) for i in range(n)) / n if n else np.nan
        ),
        "pooled_same_share": (
            sum(same for same, total in counts) / total_neighbors if total_neighbors else np.nan
        ),
        "cluster_count": len(sizes),
        "mean_cluster_size": np.mean(sizes) if sizes else np.nan,
        "minority_cluster_count": len(minority_sizes),
        "minority_mean_cluster_size": np.mean(minority_sizes) if minority_sizes else np.nan,
    }
