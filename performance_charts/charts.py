import pathlib
from typing import Dict, List, Optional
import matplotlib.pyplot as plt


def plot_performance_chart(result, save_path=None, dpi=200):
    steps = result["steps"]
    n = len(steps)
    x = list(range(1, n + 1))

    lst_y1 = [s["f_beta"] for s in steps]
    lst_y2 = [s["fn_remaining"] for s in steps]
    lst_y3 = [s["fp_cumulative"] for s in steps]
    label_x = [s["sequence"] for s in steps]
    max_sum_fp = result["total_non_lesional"] + result["total_lesional"]

    plt.close('all')
    fig, ax = plt.subplots(1, 1, figsize=(6, 4))
    fig.suptitle(
        'Non-lesional MRIs: {} --- Lesional MRIs: {} \nmean F1: {:.2f}; mean FN: {:2.2f}; mean FP: {:2.2f}'.format(
            result['total_non_lesional'],
            result['total_lesional'],
            float(sum(lst_y1)) / len(lst_y1),
            float(sum(lst_y2)) / len(lst_y2),
            float(sum(lst_y3)) / len(lst_y3)),
        fontsize='medium'
    )
    plt.tight_layout(pad=10.0)

    ax.plot(x, lst_y1, color='#458b74', linestyle='-', marker='+', label='F1')
    ax.set_xlabel('MRI Seq.')
    ax.set_ylabel('F1-Score', color='#458b74')
    ax.set_ylim(0, 1)
    ax.tick_params(axis='y', labelcolor='#458b74')
    ax.set_xticks(x)
    ax.set_xticklabels([s.upper() for s in label_x])

    ax2 = ax.twinx()
    ax2.plot(x, lst_y2, '#ee3b3b', linestyle='--', marker='x', label='FN')
    ax2.plot(x, lst_y3, '#cd3333', linestyle='--', marker='o', label='FP')
    ax2.set_ylabel('Count FP or FN (Cummulative)', color='#cd3333')
    ax2.set_ylim(-1, max_sum_fp + 1)
    ax2.tick_params(axis='y', labelcolor='#cd3333')
    ax.legend(loc='upper left')
    ax2.legend(loc='upper right')

    if save_path:
        path = pathlib.Path(save_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(path), dpi=dpi)

    plt.close('all')
    return fig


def plot_all_permutations(results, save_path=None, dpi=200):
    n = len(results)
    ncols = 6
    nrows = (n + ncols - 1) // ncols

    max_sum_fp = results[0]["total_non_lesional"] + results[0]["total_lesional"]

    plt.close('all')
    fig, axs = plt.subplots(nrows, ncols, figsize=(30, 20))
    fig.suptitle('Healthy MRIs: {} --- Non-Healthy MRIs: {}'.format(
        results[0]['total_non_lesional'],
        results[0]['total_lesional']
    ))
    plt.tight_layout(pad=10.0)

    for i, result in enumerate(results):
        ax = axs.flat[i]

        steps = result["steps"]
        x = list(range(1, len(steps) + 1))
        lst_y1 = [s["f_beta"] for s in steps]
        lst_y2 = [s["fn_remaining"] for s in steps]
        lst_y3 = [s["fp_cumulative"] for s in steps]
        label_x = [s["sequence"] for s in steps]

        ax.set_title('{} \nmean F1: {:.2f}; mean FN: {:2.2f}; mean FP: {:2.2f}'.format(
            '->'.join(label_x),
            float(sum(lst_y1)) / len(lst_y1),
            float(sum(lst_y2)) / len(lst_y2),
            float(sum(lst_y3)) / len(lst_y3)))
        ax.plot(x, lst_y1, color='#458b74', linestyle='-', marker='+', label='F1')
        ax.set_xlabel('MRI Seq.')
        ax.set_ylabel('F1-Score', color='#458b74')
        ax.set_ylim(0, 1)
        ax.tick_params(axis='y', labelcolor='#458b74')
        ax.set_xticks(x)
        ax.set_xticklabels([s.upper() for s in label_x])

        ax2 = ax.twinx()
        ax2.plot(x, lst_y2, '#ee3b3b', linestyle='--', marker='x', label='FN')
        ax2.plot(x, lst_y3, '#cd3333', linestyle='--', marker='o', label='FP')
        ax2.set_ylabel('Count FP or FN (Cummulative)', color='#cd3333')
        ax2.set_ylim(-1, max_sum_fp + 1)
        ax2.tick_params(axis='y', labelcolor='#cd3333')
        ax.legend(loc='upper left')
        ax2.legend(loc='upper right')

    for i in range(n, nrows * ncols):
        axs.flat[i].set_visible(False)

    if save_path:
        path = pathlib.Path(save_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(path), dpi=dpi)

    plt.close('all')
    return fig