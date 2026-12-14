"""Draw the figures for schelling-report.tex.

Run from the repository root: python -m figures.make_figures
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from src.board import create_board
from src.metrics import board_metrics
from src.simulation import run as run_board
from src.simulation_1d import FIGURE_1, parse, run as run_line

OUT = Path(__file__).parent
GROUP_A, GROUP_B, VACANT = "#2a78d6", "#eb6834", "#e6e5e1"
TEXT, MUTED, GRID = "#0b0b0b", "#52514e", "#d9d8d4"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 9.5,
    "text.color": TEXT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42,
})


def legend(fig, vacant=True, loc="outside lower center"):
    handles = [Patch(color=GROUP_A, label="Група A"), Patch(color=GROUP_B, label="Група B")]
    if vacant:
        handles.append(Patch(color=VACANT, label="Вільна клітинка"))
    fig.legend(handles=handles, loc=loc, ncol=len(handles), frameon=False)


def board_figure():
    """The same random board before and after moving under both rules."""
    seed = 0
    start = create_board(seed)
    panels = [("Початок", start, "half")]
    panels += [(title, run_board(start, rule, seed=seed).board, rule)
               for title, rule in [("Правило половини", "half"),
                                   ("Правило однієї третини", "third")]]

    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.6))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.13, wspace=0.06)
    for ax, (title, board, rule) in zip(axes, panels):
        share = board_metrics(board, rule)["same_share"]
        ax.pcolormesh(board, cmap=ListedColormap([VACANT, GROUP_A, GROUP_B]), vmin=0, vmax=2,
                      edgecolors="white", linewidth=0.8)
        ax.set_aspect("equal")
        ax.invert_yaxis()
        ax.axis("off")
        ax.set_title(f"{title}\nсвоїх сусідів {share:.0%}".replace("%", " %"))
    legend(fig, loc="lower center")
    fig.savefig(OUT / "board.pdf")
    plt.close(fig)


def line_figure():
    """Schelling's Figure 1 line, our equilibrium for it and his Figure 2 line."""
    figure_2 = "00000000+++++++++++++++0000000000+++++++++++++++0000000000000000++++++"
    rows = [("Рис. 1 у статті", parse(FIGURE_1)),
            ("Наша модель", run_line(parse(FIGURE_1), seed=2).line),
            ("Рис. 2 у статті", parse(figure_2))]

    fig, axes = plt.subplots(3, 1, figsize=(6.3, 1.45), layout="constrained")
    for ax, (label, line) in zip(axes, rows):
        ax.pcolormesh([line], cmap=ListedColormap([GROUP_A, GROUP_B]), vmin=1, vmax=2,
                      edgecolors="white", linewidth=0.6)
        ax.set_xticks([])
        ax.set_yticks([0.5], [label])
        ax.tick_params(left=False)
        for spine in ax.spines.values():
            spine.set_visible(False)
    legend(fig, vacant=False)
    fig.savefig(OUT / "line.pdf")
    plt.close(fig)


if __name__ == "__main__":
    board_figure()
    line_figure()
