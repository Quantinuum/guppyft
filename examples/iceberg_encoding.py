import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Using Nexus Console to encode programs with the Iceberg architecture

    > This feature is part of the 26.2 release of the Quantinuum Nexus developer platform and is available to Nexus Console users. See the [platform release notes](https://docs.quantinuum.com/platform/releases/).

    We have seen in the [Steane code example](https://docs.quantinuum.com/guppy/ft/examples/steane_encoding.html) that Guppy FT provides automatic encoding for Guppy programs. In this demonstration, we will show automatic encoding for the $[[k+2, k, 2]]$ Iceberg architecture. The Iceberg code has distance $2$, so it can detect an arbitrary single-qubit error. Once an error is detected, the program can exit early and skip any remaining gates.

    Iceberg encoding uses Nexus Console, Quantinuum's cloud platform. The workflow comprises three steps.

    1. Write and compile a computational program in Guppy independently of QEC or fault tolerance.
    2. Use the [`IcebergBuilder`](https://docs.quantinuum.com/guppy/ft/api/generated/guppyft.code.iceberg.encode.IcebergBuilder.html) class to specify the number of logical qubits per block, the number of blocks, and a policy for inserting quantum error detection (QED) cycles.
    3. Upload the annotated program to Nexus Console, which compiles it to physical gates and executes it on a device or simulator.

    > **Note**
    >
    > As discussed in our [Getting Started page](https://docs.quantinuum.com/guppy/ft/getting_started.html#early-fault-tolerance), the encoded program will be larger and more expensive to run, and we cannot guarantee that the error rate will be reduced.

    ## Setup

    This notebook compiles and annotates the program locally and displays results from a recorded run. To submit a live run, open the notebook in marimo and use the run buttons. The example dependency group includes the [`qnexus`](https://github.com/Quantinuum/qnexus) client. Live runs also require a [Nexus Console account](https://nexus.quantinuum.com/signup).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Write a computational program

    We will run a $k$-qubit Quantum Fourier Transform ($QFT$) followed by an $X$-basis measurement of all the logical qubits. In the absence of errors, the expected result is the all-zero bitstring. This is because $QFT |0\rangle^{\otimes k} = |+\rangle^{\otimes k}$ and an $X$-basis measurement on $|+\rangle$ deterministically returns $0$.

    The $k$-qubit $QFT$ uses $k$ Hadamard gates and $\frac{k(k-1)}{2}$ controlled rotations. With a quadratic number of two-qubit gates, the circuit is deep enough for a noise model to produce errors and demonstrate the effect of the QED policy.
    """)
    return


@app.cell
def _():
    from guppylang import guppy
    from guppylang.std.angles import angle, pi
    from guppylang.std.builtins import array, nat
    from guppylang.std.mem import mem_swap
    from guppylang.std.quantum import crz, h, qubit, rz

    @guppy
    def cphase(control: qubit, target: qubit, theta: angle) -> None:
        rz(control, theta / 2)
        crz(control, target, theta)

    @guppy
    def qft[k: nat](qs: array[qubit, k]) -> None:
        for i in range(k):
            h(qs[i])
            for j in range(i + 1, k):
                cphase(qs[j], qs[i], pi / 2 ** (j - i))

        # Reverse qubit order with swaps.
        for m in range(k // 2):
            mem_swap(qs[m], qs[k - m - 1])

    return array, guppy, h, nat, qft, qubit


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Next, define a helper to measure an array of $k$ qubits in the $X$ basis.
    """)
    return


@app.cell
def _(array, guppy, h, nat, qubit):
    from guppylang.std.builtins import owned
    from guppylang.std.quantum import Measurement, measure_array

    @guppy
    def measure_x_array[k: nat](
        qs: array[qubit, k] @ owned,
    ) -> array[Measurement, k]:
        for i in range(k):
            h(qs[i])
        return measure_array(qs)

    return (measure_x_array,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The quantum program's entry point allocates qubits, applies the $QFT$, and measures all qubits in the $X$ basis. We compile the instance with $k=6$ to the HUGR intermediate representation.
    """)
    return


@app.cell
def _(array, guppy, measure_x_array, qft, qubit):
    from guppylang.defs import GuppyFunctionDefinition
    from guppylang.std.platform import output
    from guppylang.std.quantum import collect_measurements

    def build_qft_main(num_logical_qubits: int) -> GuppyFunctionDefinition:
        """Build an entry point for the given number of logical qubits."""

        @guppy
        def main() -> None:
            qs = array(qubit() for _ in range(num_logical_qubits))
            qft(qs)
            measurements = measure_x_array(qs)
            output("m_x", collect_measurements(measurements))

        return main

    n_qft_qubits = 6
    qft_main = build_qft_main(n_qft_qubits)
    pkg = qft_main.compile()
    return n_qft_qubits, pkg, qft_main


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Define Iceberg encoding parameters

    The [`IcebergBuilder`](https://docs.quantinuum.com/guppy/ft/api/generated/guppyft.code.iceberg.encode.IcebergBuilder.html) takes an [`IcebergQEDPolicy`](https://docs.quantinuum.com/guppy/ft/api/generated/guppyft.code.iceberg.encode.IcebergQEDPolicy.html). The policy assigns costs to logical operations. These costs accumulate as the program runs, and a QED cycle is inserted whenever the threshold is reached.

    In the [Iceberg code](https://arxiv.org/abs/2211.06703), each logical Rx, Rz, and ZZPhase gate is implemented with a single physical two-qubit gate. We give all three gates a cost of `1.0` and initially insert a QED cycle when the total reaches `50`.
    """)
    return


@app.cell
def _():
    from guppyft.code.iceberg.encode import IcebergBuilder, IcebergQEDPolicy

    def make_qed_policy(threshold: int) -> IcebergQEDPolicy:
        """Assign the same cost to each of the three gates."""
        policy = IcebergQEDPolicy()
        policy.costs.rx = 1.0
        policy.costs.rz = 1.0
        policy.costs.zz_phase_intrablock = 1.0
        policy.threshold = threshold
        return policy

    baseline_threshold = 50
    qed_policy = make_qed_policy(baseline_threshold)
    return IcebergBuilder, baseline_threshold, make_qed_policy, qed_policy


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We use the builder to encode the six-qubit $QFT$ in a single $[[8, 6, 2]]$ Iceberg block. The resulting architecture annotates the HUGR package with the encoding parameters for compilation on Nexus Console.
    """)
    return


@app.cell
def _(IcebergBuilder, n_qft_qubits, pkg, qed_policy):
    n_blocks = 1
    iceberg_instance = (
        IcebergBuilder.new(block_size=n_qft_qubits, n_blocks=n_blocks)
        .with_qed_policy(qed_policy)
        .build()
    )
    iceberg_instance.annotate(pkg)
    annotated_pkg = pkg
    return annotated_pkg, n_blocks


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Upload to Nexus Console for execution

    We use the `qnexus` client to sign in, select the `iceberg_project` project, and upload the annotated HUGR. We then submit an execution job on `Helios-1E`, a remote emulator with a physics-informed noise model for the Helios-1 device.

    The Iceberg block needs at least eight physical qubits. State preparation and error detection require additional ancillas, so we allow up to 16 physical qubits. We request 500 shots and set the maximum job cost to 1,000 HQCs.

    > Before running an encoded program, test it with [coinflip or classical replay simulation](https://docs.quantinuum.com/nexus/trainings/notebooks/basics/selene_examples.html#coinflip-simulation) to check the physical qubit usage and catch potential runtime errors.

    In marimo, click **Run threshold 50 on Nexus Console** to submit the first job and replace the recorded results below.
    """)
    return


@app.cell
def _(n_blocks, n_qft_qubits):
    def run_on_nexus(package, threshold):
        """Upload the annotated HUGR, execute it, and download the shots."""
        import uuid

        import qnexus as qnx

        qnx.login()
        project = qnx.projects.get_or_create(name="iceberg_project")
        qnx.context.set_active_project(project)
        hugr_ref = qnx.hugr.upload(
            hugr_package=package, name=f"iceberg-nexus-{uuid.uuid4()}"
        )
        config = qnx.HeliosConfig(
            system_name="Helios-1E", emulator_config=qnx.models.HeliosEmulatorConfig()
        )
        job = qnx.start_execute_job(
            programs=[hugr_ref],
            n_shots=[500],
            backend_config=config,
            max_cost=1000,
            name=(
                f"Iceberg QFT (k={n_qft_qubits}, blocks={n_blocks}, "
                f"QED threshold={threshold})"
            ),
            n_qubits=16,
        )
        qnx.jobs.wait_for(job)
        return qnx.jobs.results(job)[0].download_result()

    return (run_on_nexus,)


@app.cell(hide_code=True)
def _(mo):
    run_baseline = mo.ui.run_button(label="Run threshold 50 on Nexus Console")
    run_baseline if mo.running_in_notebook() else None
    return (run_baseline,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Analyze the results

    The first plot shows how many shots exited early after an error was detected and how many completed. Among the completed shots, the all-zero outcome is the expected result. Other outcomes indicate undetected errors.
    """)
    return


@app.cell(hide_code=True)
def _():
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class ShotSummary:
        """Outcome counts and the most frequent completed bitstrings."""

        early_exits: int
        completed: int
        correct: int
        top_bitstrings: tuple[tuple[str, int], ...] = ()

        @property
        def total(self) -> int:
            """Return the total number of shots."""
            return self.early_exits + self.completed

    def summarize_shots(data) -> ShotSummary:
        """Count early exits, completed shots, and correct outcomes."""
        collated = data.collated_counts()
        total = sum(collated.values())
        early_exits = collated.get((), 0)
        counts = data.register_counts().get("m_x")
        top_bitstrings = (
            tuple((str(state), n) for state, n in counts.most_common(5))
            if counts
            else ()
        )
        correct = sum(
            n for state, n in (counts or {}).items() if state and set(state) == {"0"}
        )
        return ShotSummary(early_exits, total - early_exits, correct, top_bitstrings)

    return ShotSummary, summarize_shots


@app.cell
def _(
    ShotSummary,
    annotated_pkg,
    baseline_threshold,
    run_baseline,
    run_on_nexus,
    summarize_shots,
):
    if run_baseline.value:
        baseline_results = summarize_shots(
            run_on_nexus(annotated_pkg, baseline_threshold)
        )
        baseline_source = "Live Nexus Console run"
    else:
        # Aggregates from the recorded 500-shot run, including its five most
        # frequent completed bitstrings.
        baseline_results = ShotSummary(
            early_exits=266,
            completed=234,
            correct=207,
            top_bitstrings=(
                ("000000", 207),
                ("100000", 5),
                ("001000", 5),
                ("000100", 3),
                ("000010", 2),
            ),
        )
        baseline_source = "Recorded run"
    return baseline_results, baseline_source


@app.cell(hide_code=True)
def _():
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    green = "#30a08e"
    orange = "#ff6701"

    def make_qft_axes(title, ylabel, width):
        """Create axes with the styling shared by the Iceberg plots."""
        fig, ax = plt.subplots(figsize=(width, 4), layout="constrained")
        ax.set(title=f"Iceberg-encoded QFT · {title}", ylabel=ylabel)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
        return fig, ax

    def plot_outcomes(results, threshold, source):
        """Plot the proportion of early exits and completed outcomes."""
        fig, ax = make_qft_axes(
            f"QED threshold {threshold} · {source}", "Share of all shots", width=7
        )
        early = results.early_exits / results.total
        correct = results.correct / results.total
        errors = results.completed - results.correct
        incorrect = errors / results.total
        early_bar = ax.bar("Early exit", early, color="0.55", width=0.55)
        correct_bar = ax.bar("Completed", correct, color=green, width=0.55)
        error_bar = ax.bar(
            "Completed", incorrect, bottom=correct, color=orange, width=0.55
        )
        ax.bar_label(early_bar, labels=[f"{early:.1%}"], padding=4)
        ax.bar_label(error_bar, labels=[f"{correct + incorrect:.1%}"], padding=4)
        ax.legend(
            [early_bar, correct_bar, error_bar],
            [
                f"Early exit · {early:.1%} ({results.early_exits:,})",
                rf"$0\cdots0$ bitstring · {correct:.1%} ({results.correct:,})",
                f"Undetected error · {incorrect:.1%} ({errors:,})",
            ],
            title="Shot outcomes",
            frameon=False,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.12),
            ncols=3,
        )
        ax.set(ylim=(0, 1.10), yticks=[0, 0.25, 0.50, 0.75, 1])
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        plt.close(fig)
        return fig

    def plot_top_bitstrings(top_bitstrings):
        """Plot the most common completed bitstrings."""
        states, shots = zip(*top_bitstrings, strict=True)
        fig, ax = make_qft_axes(
            f"Top {len(states)} completed outcomes", "Number of shots", width=9
        )
        colors = [
            green if state and set(state) == {"0"} else orange for state in states
        ]
        bars = ax.bar(states, shots, color=colors)
        ax.bar_label(bars, labels=[f"{count:,}" for count in shots], padding=4)
        ax.set(xlabel="Bitstring", ylim=(0, 1.1 * max(shots)))
        plt.close(fig)
        return fig

    return plot_outcomes, plot_top_bitstrings


@app.cell(hide_code=True)
def _(
    baseline_results,
    baseline_source,
    baseline_threshold,
    mo,
    plot_outcomes,
):
    (
        plot_outcomes(baseline_results, baseline_threshold, baseline_source)
        if baseline_results.total
        else mo.md("No shots were returned.")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The histogram shows the five most frequent completed outcomes. The expected all-zero bitstring is green. Outcomes with undetected errors are orange.
    """)
    return


@app.cell(hide_code=True)
def _(baseline_results, mo, plot_top_bitstrings):
    (
        plot_top_bitstrings(baseline_results.top_bitstrings)
        if baseline_results.top_bitstrings
        else mo.md("No completed bitstrings were returned.")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Adjusting the discard rate trade-off

    We can catch more errors by inserting QED cycles more frequently. Reducing the threshold from `50` to `5` reduces the gap between cycles by a factor of ten. In marimo, click **Run threshold 5 on Nexus Console** to submit the second job with this policy.
    """)
    return


@app.cell
def _(IcebergBuilder, make_qed_policy, n_blocks, n_qft_qubits, qft_main):
    lower_threshold = 5
    lower_threshold_policy = make_qed_policy(lower_threshold)
    lower_threshold_instance = (
        IcebergBuilder.new(block_size=n_qft_qubits, n_blocks=n_blocks)
        .with_qed_policy(lower_threshold_policy)
        .build()
    )

    # Annotate a separate package so each job uses its own QED policy.
    lower_threshold_pkg = qft_main.compile()
    lower_threshold_instance.annotate(lower_threshold_pkg)
    return lower_threshold, lower_threshold_pkg


@app.cell(hide_code=True)
def _(mo):
    run_lower = mo.ui.run_button(label="Run threshold 5 on Nexus Console")
    run_lower if mo.running_in_notebook() else None
    return (run_lower,)


@app.cell
def _(
    ShotSummary,
    lower_threshold,
    lower_threshold_pkg,
    run_lower,
    run_on_nexus,
    summarize_shots,
):
    if run_lower.value:
        lower_results = summarize_shots(
            run_on_nexus(lower_threshold_pkg, lower_threshold)
        )
        lower_source = "Live Nexus Console run"
    else:
        lower_results = ShotSummary(early_exits=363, completed=137, correct=136)
        lower_source = "Recorded run"
    return lower_results, lower_source


@app.cell(hide_code=True)
def _(lower_results, lower_source, lower_threshold, mo, plot_outcomes):
    (
        plot_outcomes(lower_results, lower_threshold, lower_source)
        if lower_results.total
        else mo.md("No shots were returned.")
    )
    return


@app.cell(hide_code=True)
def _(
    baseline_results,
    baseline_source,
    baseline_threshold,
    lower_results,
    lower_source,
    lower_threshold,
    mo,
):
    from html import escape

    def format_fraction(numerator, denominator):
        """Format a ratio when there are shots to compare."""
        if not denominator:
            return "—"
        return f"{numerator}/{denominator} ({numerator / denominator:.2%})"

    rows = []
    for threshold, source, results in (
        (baseline_threshold, baseline_source, baseline_results),
        (lower_threshold, lower_source, lower_results),
    ):
        completed = format_fraction(results.completed, results.total)
        correct = format_fraction(results.correct, results.completed)
        rows.append(f"""
        <tr>
            <th scope="row"><p>{threshold}</p></th>
            <td><p>{escape(source)}</p></td>
            <td><p>{completed}</p></td>
            <td><p>{correct}</p></td>
        </tr>
        """)

    # Apply both themes' table styles without marimo's Markdown wrapper.
    mo.Html(f"""
    <div class="table-wrapper container markdown prose dark:prose-invert">
        <table class="docutils align-default">
            <thead>
                <tr>
                    <th scope="col"><p>QED threshold</p></th>
                    <th scope="col"><p>Results</p></th>
                    <th scope="col"><p>Completed / total</p></th>
                    <th scope="col"><p>Correct / completed</p></th>
                </tr>
            </thead>
            <tbody>{"".join(rows)}</tbody>
        </table>
    </div>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In the recorded runs, more frequent QED cycles increased the proportion of correct outcomes among completed shots and caused more shots to exit early. QED cycles themselves introduce gates that can also be faulty. As the threshold decreases, the proportion of discarded shots will generally increase faster than the fidelity of the completed shots.

    You can explore this trade-off using emulation. By rounding rotations to multiples of $\pi/2$, you can use a fast, scalable [stabilizer backend](https://docs.quantinuum.com/selene/user_guide/simulation.html#stabilizer). Tune the QED policy to a target discard rate on that version of the program. The same policy should provide roughly the same behavior on the program with the original angles.
    """)
    return


if __name__ == "__main__":
    app.run()
