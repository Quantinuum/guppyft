"""Logical HUGR extensions for [[n, 1, d]] color codes."""

import functools

from hugr.ext import Extension, TypeDef
from hugr.ops import ExtOp
from hugr.tys import BoundedNatArg, ExtType, FunctionType

from ._util import load_extension
from .std import StdTypesExtension


class ColorTypesExtension:
    """Extension providing the logical color code block type."""

    def __call__(self) -> Extension:
        """Return the color code types extension."""
        return load_extension("guppyft.color.types")

    @functools.cached_property
    def color_block_def(self) -> TypeDef:
        """Return the generic color code block type definition."""
        return self().get_type("block")

    def color_block(self, n: int, d: int) -> ExtType:
        """Return a block encoding one logical qubit in `n` qubits with distance `d`."""
        return self.color_block_def.instantiate([BoundedNatArg(n), BoundedNatArg(d)])


_COLOR_TYPES = ColorTypesExtension()
_STD_TYPES = StdTypesExtension()


class ColorOpsExtension:
    """Logical operations parametrized by physical qubit count `n` and distance `d`."""

    def __call__(self) -> Extension:
        """Return the color code operations extension."""
        return load_extension(
            "guppyft.color.ops", ("guppyft.color.types", "guppyft.std.types")
        )

    def _block_op(
        self, name: str, n: int, d: int, *, inputs: int = 1, outputs: int = 1
    ) -> ExtOp:
        block = _COLOR_TYPES.color_block(n, d)
        return (
            self()
            .get_op(name)
            .instantiate(
                [BoundedNatArg(n), BoundedNatArg(d)],
                FunctionType([block] * inputs, [block] * outputs),
            )
        )

    def prep_zero(self, n: int, d: int) -> ExtOp:
        """Prepare a block in the logical zero state."""
        return self._block_op("prep_zero", n, d, inputs=0)

    def free(self, n: int, d: int) -> ExtOp:
        """Free a logical block."""
        return self._block_op("free", n, d, outputs=0)

    def x(self, n: int, d: int) -> ExtOp:
        """Apply a logical X gate."""
        return self._block_op("x", n, d)

    def y(self, n: int, d: int) -> ExtOp:
        """Apply a logical Y gate."""
        return self._block_op("y", n, d)

    def z(self, n: int, d: int) -> ExtOp:
        """Apply a logical Z gate."""
        return self._block_op("z", n, d)

    def h(self, n: int, d: int) -> ExtOp:
        """Apply a logical H gate."""
        return self._block_op("h", n, d)

    def s(self, n: int, d: int) -> ExtOp:
        """Apply a logical S gate."""
        return self._block_op("s", n, d)

    def sdg(self, n: int, d: int) -> ExtOp:
        """Apply a logical S dagger gate."""
        return self._block_op("sdg", n, d)

    def cx(self, n: int, d: int) -> ExtOp:
        """Apply a logical CX gate from the first block to the second."""
        return self._block_op("cx", n, d, inputs=2, outputs=2)

    def measure_z(self, n: int, d: int) -> ExtOp:
        """Consume a block and measure its logical qubit in the Z basis."""
        block = _COLOR_TYPES.color_block(n, d)
        return (
            self()
            .get_op("measure_z")
            .instantiate(
                [BoundedNatArg(n), BoundedNatArg(d)],
                FunctionType([block], [_STD_TYPES.logical_measurement(1)]),
            )
        )
