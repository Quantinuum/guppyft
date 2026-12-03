import matplotlib.pyplot as plt
from hugr.qsystem.result import QsysResult
from matplotlib.axes import Axes
from matplotlib.ticker import PercentFormatter


def _qft_axes(title: str, ylabel: str, width: float) -> Axes:
    _, ax = plt.subplots(figsize=(width, 4), constrained_layout=True)
    ax.set(title=f"Iceberg-encoded QFT · {title}", ylabel=ylabel)
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.2)
    ax.spines[["top", "right"]].set_visible(False)
    return ax


def plot_outcomes(sys_result: QsysResult) -> None:
    collated = sys_result.collated_counts()
    total = sum(collated.values())
    if not total:
        return

    # 'early' is the number of shots that exit before completion of the program.
    early = collated[()]
    completed = total - early
    counts = sys_result.register_counts().get("m_x", {})  # type: ignore[var-annotated]
    all_zero = sum(n for state, n in counts.items() if state and set(state) == {"0"})
    errors = completed - all_zero

    ax = _qft_axes("Early exits and completed shots", "Share of all shots", width=7)
    early_bar = ax.bar(
        "Early exit",
        early / total,
        color="0.55",
        width=0.55,
        label=f"Early exit · {early / total:.1%} ({early:,})",
    )
    ax.bar_label(early_bar, labels=[f"{early / total:.1%}"], padding=4)

    light_green = (48 / 255, 160 / 255, 142 / 255)
    orange = (255 / 255, 103 / 255, 1 / 255)

    if completed:
        ax.bar(
            "Completed",
            all_zero / total,
            color=light_green,
            width=0.55,
            label=rf"$0\cdots0$ bitstring · {all_zero / total:.1%} ({all_zero:,})",
        )
        error_bar = ax.bar(
            "Completed",
            errors / total,
            bottom=all_zero / total,
            color=orange,
            width=0.55,
            label=f"Undetected error · {errors / total:.1%} ({errors:,})",
        )
        ax.legend(
            title="Shot outcomes",
            frameon=False,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.12),
            ncols=3,
        )
        ax.bar_label(error_bar, labels=[f"{completed / total:.1%}"], padding=4)
    else:
        ax.bar("Completed", 0, color=light_green, width=0.55)
        ax.annotate(
            "0.0%",
            ("Completed", 0),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
        )

    ax.set(ylim=(0, 1.10), yticks=[0, 0.25, 0.50, 0.75, 1])
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    plt.show()


def plot_completed_shots(sys_result: QsysResult, n_strings: int) -> None:
    counts = sys_result.register_counts().get("m_x")
    top = counts.most_common(n_strings) if counts else []
    if not top:
        return

    states = [rf"{state}" for state, _ in top]
    shots = [count for _, count in top]
    light_green = (48 / 255, 160 / 255, 142 / 255)
    orange = (255 / 255, 103 / 255, 1 / 255)
    colors = [light_green] + [orange] * (len(shots) - 1)

    ax = _qft_axes(f"Top {len(top)} completed outcomes", "Number of shots", width=9)
    bars = ax.bar(states, shots, color=colors)
    ax.bar_label(bars, labels=[f"{count:,}" for count in shots], padding=4)
    ax.set(xlabel="Bitstring", ylim=(0, 1.1 * max(shots)))
    plt.show()
