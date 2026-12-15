import numpy as np
import matplotlib.pyplot as plt

from src.board import EMPTY, is_satisfied
from src.metrics import ci, board_metrics
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

def plot_boards(initial_board, result, rule, colors, radius=1):
    cmap = ListedColormap(colors)

    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    fig.suptitle(f"Rule: {rule}")

    for ax, board, title in zip(axes, [initial_board, result.board], ["Initial board", "Final board"]):
        unhappy = sum(not is_satisfied(board, r, c, rule, radius) for r, row in enumerate(board)
                      for c, cell in enumerate(row) if cell != EMPTY)
        ax.imshow(board, cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
        ax.set_title(f"{title}\nUnhappy agents: {unhappy}")
        ax.axis("off")

    fig.legend(
        handles=[Patch(facecolor=color, edgecolor="gray", label=label)
                 for color, label in zip(colors, ["Vacancy", "Group A", "Group B"])],
        loc="lower center", ncol=3)

    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.show()


def plot_metrics(experiments, colors, rule=None, legend_title="Rule"):
    metrics = {"same_share": "Mean same-group share",
               "homogeneous_share": "No opposite-group neighbors",
               "unhappy_share": "Unhappy agents"}

    last_round = max(row["result"].rounds for results in experiments.values() for row in results)
    rounds = np.arange(last_round + 1)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    for label, results in experiments.items():
        current_rule = label if rule is None else rule

        histories = [[board_metrics(board, current_rule, radius=row.get("radius", 1)) for board in row["result"].history]
                     for row in results]

        for ax, metric in zip(axes, metrics):
            trajectories = np.array([[history[min(step, len(history) - 1)][metric] for step in rounds]
                                     for history in histories])

            estimates = np.array([ci(trajectories[:, step]) for step in rounds])
            mean, error = estimates.T

            ax.plot(rounds, mean, marker="o", color=colors[label], label=label)
            ax.fill_between(rounds, mean - error, mean + error, color=colors[label], alpha=0.2)

    for ax, title in zip(axes, metrics.values()):
        ax.set_title(title)
        ax.set_xlabel("Round")
        ax.set_xticks(rounds)
        ax.set_ylim(-0.02, 1.02)

    axes[0].set_ylabel("Fraction")
    axes[0].legend(title=legend_title)

    plt.tight_layout()
    plt.show()

from src.metrics import line_metrics
from src.simulation_1d import is_satisfied as line_is_satisfied


def plot_lines(initial_line, result, rule, colors, radius=4):
    cmap = ListedColormap(colors[1:])
    fig, axes = plt.subplots(2, 1, figsize=(12, 4))
    fig.suptitle(f"Rule: {rule}, radius: {radius}")

    for ax, line, title in zip(axes, [initial_line, result.line], ["Initial line", "Final line"]):
        unhappy = sum(not line_is_satisfied(line, i, rule, radius) for i in range(len(line)))
        ax.imshow([line], cmap=cmap, vmin=1, vmax=2, aspect="auto", interpolation="nearest")
        ax.set_title(f"{title}\nUnhappy agents: {unhappy}")
        ax.axis("off")

    fig.legend(
        handles=[Patch(facecolor=color, edgecolor="gray", label=label)
                 for color, label in zip(colors[1:], ["Group A", "Group B"])],
        loc="lower center", ncol=2)
    plt.tight_layout(rect=[0, 0.08, 1, 0.95])
    plt.show()


def plot_line_metrics(experiments, colors, rule="half", legend_title="Condition"):
    metrics = {"same_share": "Mean same-group share",
               "homogeneous_share": "No opposite-group neighbors",
               "unhappy_share": "Unhappy agents"}

    last_round = max(row["result"].rounds for results in experiments.values() for row in results)
    rounds = np.arange(last_round + 1)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    for label, results in experiments.items():
        histories = [[line_metrics(line, rule, row["radius"]) for line in row["result"].history]
                     for row in results]

        for ax, metric in zip(axes, metrics):
            trajectories = np.array([[history[min(step, len(history) - 1)][metric] for step in rounds]
                                     for history in histories])
            estimates = np.array([ci(trajectories[:, step]) for step in rounds])
            mean, error = estimates.T

            ax.plot(rounds, mean, marker="o", color=colors[label], label=label)
            ax.fill_between(rounds, mean - error, mean + error, color=colors[label], alpha=0.2)

    for ax, title in zip(axes, metrics.values()):
        ax.set_title(title)
        ax.set_xlabel("Round")
        ax.set_xticks(rounds)
        ax.set_ylim(-0.02, 1.02)

    axes[0].set_ylabel("Fraction")
    axes[0].legend(title=legend_title)
    plt.tight_layout()
    plt.show()


