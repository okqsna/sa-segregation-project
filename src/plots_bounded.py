import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

GROUP_COLORS = {'W': '#00296f', 'B': '#7df9ff'}


def plot_composition(results, title='', colors=GROUP_COLORS):
    labels = list(results)
    starts = np.array([r['history'][0] for r in results.values()])
    ends = np.array([r['history'][-1] for r in results.values()])
    top = max(100, int(np.ceil(max(starts.sum(1).max(), ends.sum(1).max())/20)*20))
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True, layout='constrained')
    for ax, values, heading in zip(axes, (starts, ends), ('Initial', 'Final')):
        x = np.arange(len(labels))
        ax.bar(x, values[:, 0], color=colors['W'], label='W', width=.58)
        ax.bar(x, values[:, 1], bottom=values[:, 0], color=colors['B'], label='B', width=.58)
        for i, (w, b) in enumerate(values):
            if w >= 8:
                ax.text(i, w/2, str(w), color='white', ha='center', va='center', fontsize=10)
            if b >= 8:
                ax.text(i, w+b/2, str(b), color='#17304b', ha='center', va='center', fontsize=10)
            ax.text(i, w+b+3, f'{w}:{b}', ha='center', fontsize=10)
        ax.set(xticks=x, xticklabels=labels, title=heading, ylim=(0, top*1.17))
        ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
        ax.set_axisbelow(True)

    axes[0].set_ylabel('Agents inside')
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside upper right', ncols=2, frameon=False)
    fig.suptitle(title)
    plt.show()


def plot_metrics(results, colors, title='', legend_title='Condition'):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True, sharey=True,
                             layout='constrained')
    last_move = max(1, max(len(r['history'])-1 for r in results.values()))
    top = max(len(r['population'][g]) for r in results.values() for g in ('W', 'B'))
    for j, group in enumerate(('W', 'B')):
        for k, (label, result) in enumerate(results.items()):
            path = result['history'][:, j]
            padded = np.pad(path, (0, last_move+1-len(path)), mode='edge')
            axes[j].step(np.arange(last_move+1), padded, where='post', color=colors[label],
                         linestyle=['-', '--', ':'][k % 3], linewidth=2, label=label)
            axes[j].scatter(len(path)-1, path[-1], color=colors[label], s=30, zorder=5)
        axes[j].set(title=f'{group} inside', xlabel='Individual moves', ylim=(-3, top+6))
        axes[j].xaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
        axes[j].yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))

    axes[0].set_ylabel('Agents inside')
    axes[1].legend(title=legend_title, frameon=False, fontsize=9)
    fig.suptitle(title)
    plt.show()


def plot_disturbances(result_sets, references, colors):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout='constrained')
    for ax, (title, results) in zip(axes, result_sets.items()):
        last = max(1, max(len(r['history'])-1 for r in results.values()))
        for i, (label, result) in enumerate(results.items()):
            d = np.abs(result['history'] - references[title]).sum(axis=1)
            values = np.pad(d, (0, last+1-len(d)), mode='edge')
            ax.step(np.arange(last+1), values, where='post', color=colors[label],
                    linestyle=['-', '--', ':'][i % 3], linewidth=2.4, label=label)
            ax.scatter(len(d)-1, d[-1], color=colors[label], s=30, zorder=5)
        ax.set(title=title, xlabel='Individual moves')
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
        ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
        ax.legend(frameon=False, fontsize=8)
    axes[0].set_ylabel('Distance from reference')
    fig.suptitle('Response to a one-agent exchange')
    plt.show()
