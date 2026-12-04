# Getting started

Guppy FT is an extension of the [Guppy](https://docs.quantinuum.com/guppy/) quantum programming language to enable fault-tolerant quantum programs.

The purpose of Guppy FT is to provide tools for users that wish to
use quantum error correction (QEC) or error detection on their programs.
We target two kinds of users:
* QEC-agnostic users that wish to use QEC in their experiments, treating encoding
as a black-box pass they can apply to their program. See the notebook example:
{doc}`examples/steane_encoding`.
* Advanced users that wish to co-design their experiments with particular QEC architectures,
having more control over how their program is encoded. See the notebook example:
{doc}`/examples/logical_program`.

Additionally, we encourage developers to define their own QEC architectures
following the Guppy FT framework, as described in the
[QEC architecture developer guide](architecture_dev.md).


## Installation

As a Python package, `guppyft` can be installed from [PyPI](https://pypi.org/project/guppyft/) using `pip` or `uv`.

```{eval-rst}
.. tabs::

   .. code-tab:: shell pip

      pip install guppyft

   .. code-tab:: shell uv

      uv add guppyft
```

The source for `guppyft` is available on [GitHub](https://github.com/quantinuum/guppyft/). If you have a feature request or think you have found a bug, feel free to raise a [GitHub issue](https://github.com/quantinuum/guppyft/issues).


## Early Fault Tolerance

Guppy FT enables QEC-agnostic users to explore the regime of early
fault-tolerant quantum computing.
Early fault tolerance is an exciting milestone for the field of quantum computing,
but it is important to be aware of its limitations.

**We cannot guarantee that encoding a program will reduce the error rate.**

The error rate on Quantinuum devices on unencoded programs is already
exceptional.
Encoding introduces more qubits and gates into the program and, hence, more
locations where errors can occur.
Our record-low physical error rate is a great advantage for QEC theory,
since it positions us in the regime where the [threshold theorem](https://arxiv.org/abs/2605.29137)
proves error suppression scales faster than the overheads of encoding.
But, in practice, the current scale of the QEC codes we support (namely, the code distance)
is too small to consistently improve upon the fidelity of unencoded programs.


**Performance is program-dependent.**

The QEC architectures provided in Guppy FT have multiple configuration parameters
that users can tune to maximize performance.
Expert users may wish to write logical programs directly for maximum control; see the notebook example:
{doc}`/examples/logical_program`.

Users are strongly encouraged to use emulation to study the effect of encoding
on their programs.
Guppy FT encoded programs are compatible with [Selene](https://docs.quantinuum.com/selene/)
for local emulation and with [Nexus Console](https://docs.quantinuum.com/nexus/)
for hosted emulation with physics-informed noise models of Quantinuum devices.

**Encoded programs are more expensive to run.**

Since programs increase in size when encoded, the cost to run them on
quantum computers is considerably larger.
This will manifest as a encoded programs spending many more HQC on [Nexus Console](https://docs.quantinuum.com/nexus/) than their original, unencoded version.
We encourage users use classical simulation backends, such as [coinflip](https://docs.quantinuum.com/selene/user_guide/simulation.html#coinflip) and [classical replay](https://docs.quantinuum.com/selene/user_guide/simulation.html#classical-replay) to estimate the HQC cost of their programs before submission to
quantum devices.

For the sake of quantum emulation, it will often be necessary to use a
Clifford-circuit approximation of the program, so that the scalable [stabilizer simulation](https://docs.quantinuum.com/selene/user_guide/simulation.html#stabilizer)
backend can be used.


## Naming convention

In Guppy FT, we refer to a QEC architecture as the combination of a QEC code
definition, its collection of logical gadgets and their implementations, the
program transformation passes that let users encode their programs automatically, and
any code-specific policies used to manage resources at runtime, for instance
automated QEC insertion and state factories.

For the sake of separation of concerns, we find it useful to think about programs
at three different levels of abstraction:
* **Computational** - The program assumes a noiseless device and arbitrary gate set. This is the kind of program that the QEC-agnostic users write, using Guppy.
* **Logical** - The program uses the gate set of the QEC architecture, using a logical Guppy library provided by the QEC architecture.
The user may want to specify where to introduce QEC cycles and how to handle state preparation explicitly, or defer to automated methods.
* **Physical** - The program with all of its logical gadgets implemented as physical circuits. These programs are ready for submission to a quantum device.

Guppy FT provides transformations to lower the user program through these levels of
abstraction. We use the following naming convention:
* `encode` refers to the end-to-end transformation of a computational program into a physical program. It involves two steps: a logical synthesis step that transforms the program to use the logical gate set, followed by the `implement_ops` step described below.
* `implement_ops` refers to the transformation of a logical program into a physical program. It involves linking the opaque logical gadget declarations to their physical implementation, which can include arbitrary classical logic for the real-time management of the QEC architecture's resources.



## Example: encoding with Steane

Let's demonstrate automatic encoding using Guppy FT. We begin by writing our quantum program in Guppy. At this stage, we are writing a _computational_ program that is QEC-agnostic. For this example, we use the quantum teleportation primitive.

```python
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import cx, h, measure, qubit, x, z


@guppy
def teleportation() -> None:
    # Init source qubit in the |1> state
    src = qubit()
    x(src)

    # Create Bell pair
    tmp = qubit()
    tgt = qubit()
    h(tmp)
    cx(tmp, tgt)

    # Teleport
    cx(src, tmp)
    h(src)
    if measure(src).read():
        z(tgt)
    if measure(tmp).read():
        x(tgt)

    output("tgt", measure(tgt).read())
```

Notice that our teleportation program is written using only `guppylang` operations, and does not require any knowledge of QEC. The intention at this stage is to ensure that the algorithm is correct, without taking noise into consideration.

We can now select the QEC code architecture that we would like to use to encode our program. In this example, we will use the Steane architecture available in {py:mod}`guppyft.code.steane`. We can define an instance of the architecture using {py:class}`~guppyft.code.steane.encode.SteaneBuilder` by providing the number of logical blocks, `n_blocks`, available during execution. In our case, we need 3 blocks for our teleportation program.

```python
from guppyft.code.steane.encode import SteaneBuilder

steane = SteaneBuilder.new(n_blocks=3).build()
```

With our Steane architecture instance, we can encode our program using {py:meth}`~guppyft.code.steane.encode.SteaneInstance.encode` to produce a HUGR package composed of lowered, logical primitives.

```python
pkg = steane.encode(teleportation.compile())
```

The resulting package is runnable and fully compatible with Selene, locally or through the Nexus Console, and can
be submitted to quantum devices. `SteaneInstance` includes an `emulator` helper method to aid with emulating the resulting encoded program locally. Below, we demonstrate simulating our encoded program using Stim:

```python
from selene_sim import Stim

steane.emulator(teleportation.compile(), n_qubits=22).with_simulator(
    Stim()
).run().collated_shots()
```
