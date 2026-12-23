"""Logical HUGR extensions for [[n, 1, d]] self-dual CSS codes."""

import functools

from hugr.ext import Extension, ExtensionRegistry, OpDef, TypeDef
from hugr.ops import ExtOp
from hugr.tys import BoundedNatArg, ExtType, FunctionType
from tket.extensions import rotation

from ._util import load_extension, load_extension_json
from .std import StdTypesExtension


class SelfDualK1TypesExtension:
    """Extension providing self-dual CSS code block and syndrome types."""

    def __call__(self) -> Extension:
        """Return the self-dual CSS code types extension."""
        return load_extension("guppyft.self_dual_k1.types")

    @functools.cached_property
    def block_def(self) -> TypeDef:
        """Return the generic self-dual CSS code block type definition."""
        return self().get_type("block")

    def block(self, n: int, d: int) -> ExtType:
        """Return a block encoding one logical qubit in `n` qubits with distance `d`."""
        return self.block_def.instantiate([BoundedNatArg(n), BoundedNatArg(d)])

    @functools.cached_property
    def syndrome_def(self) -> TypeDef:
        """Return the generic self-dual CSS code syndrome type definition."""
        return self().get_type("syndrome")

    def syndrome(self, s: int) -> ExtType:
        """Return the syndrome type for `s = n - 1` independent outcomes."""
        return self.syndrome_def.instantiate([BoundedNatArg(s)])


_SELF_DUAL_K1_TYPES = SelfDualK1TypesExtension()
_STD_TYPES = StdTypesExtension()


class SelfDualK1OpsExtension:
    """Logical operations parametrized by physical qubit count `n` and distance `d`."""

    def __call__(self) -> Extension:
        """Return the self-dual CSS code operations extension."""
        registry = ExtensionRegistry.from_extensions(
            [_SELF_DUAL_K1_TYPES(), _STD_TYPES(), rotation()]
        )
        return Extension.from_json(
            load_extension_json("guppyft.self_dual_k1.ops"), registry
        )

    def _block_op(
        self, definition: OpDef, n: int, d: int, *, inputs: int = 1, outputs: int = 1
    ) -> ExtOp:
        block = _SELF_DUAL_K1_TYPES.block(n, d)
        return definition.instantiate(
            [BoundedNatArg(n), BoundedNatArg(d)],
            FunctionType([block] * inputs, [block] * outputs),
        )

    @functools.cached_property
    def prep_zero_def(self) -> OpDef:
        """Return the generic definition of logical zero preparation."""
        return self().get_op("prep_zero")

    def prep_zero(self, n: int, d: int) -> ExtOp:
        """Prepare a block in the logical zero state."""
        return self._block_op(self.prep_zero_def, n, d, inputs=0)

    @functools.cached_property
    def free_def(self) -> OpDef:
        """Return the generic operation definition for freeing a logical block."""
        return self().get_op("free")

    def free(self, n: int, d: int) -> ExtOp:
        """Free a logical block."""
        return self._block_op(self.free_def, n, d, outputs=0)

    @functools.cached_property
    def measure_syndrome_def(self) -> OpDef:
        """Return the generic definition of syndrome measurement."""
        return self().get_op("measure_syndrome")

    def measure_syndrome(self, n: int, d: int) -> ExtOp:
        """Return the block and its measured syndrome."""
        block = _SELF_DUAL_K1_TYPES.block(n, d)
        s = n - 1
        return self.measure_syndrome_def.instantiate(
            [BoundedNatArg(n), BoundedNatArg(d), BoundedNatArg(s)],
            FunctionType([block], [block, _SELF_DUAL_K1_TYPES.syndrome(s)]),
        )

    @functools.cached_property
    def decode_syndrome_def(self) -> OpDef:
        """Return the generic definition of syndrome decoding."""
        return self().get_op("decode_syndrome")

    def decode_syndrome(self, n: int, d: int) -> ExtOp:
        """Submit the syndrome to the decoder and update the code block accordingly."""
        block = _SELF_DUAL_K1_TYPES.block(n, d)
        s = n - 1
        return self.decode_syndrome_def.instantiate(
            [BoundedNatArg(n), BoundedNatArg(d), BoundedNatArg(s)],
            FunctionType([block, _SELF_DUAL_K1_TYPES.syndrome(s)], [block]),
        )

    @functools.cached_property
    def x_def(self) -> OpDef:
        """Return the generic operation definition for applying a logical X gate."""
        return self().get_op("x")

    def x(self, n: int, d: int) -> ExtOp:
        """Apply a logical X gate."""
        return self._block_op(self.x_def, n, d)

    @functools.cached_property
    def y_def(self) -> OpDef:
        """Return the generic operation definition for applying a logical Y gate."""
        return self().get_op("y")

    def y(self, n: int, d: int) -> ExtOp:
        """Apply a logical Y gate."""
        return self._block_op(self.y_def, n, d)

    @functools.cached_property
    def z_def(self) -> OpDef:
        """Return the generic operation definition for applying a logical Z gate."""
        return self().get_op("z")

    def z(self, n: int, d: int) -> ExtOp:
        """Apply a logical Z gate."""
        return self._block_op(self.z_def, n, d)

    @functools.cached_property
    def h_def(self) -> OpDef:
        """Return the generic operation definition for applying a logical H gate."""
        return self().get_op("h")

    def h(self, n: int, d: int) -> ExtOp:
        """Apply a logical H gate."""
        return self._block_op(self.h_def, n, d)

    @functools.cached_property
    def s_def(self) -> OpDef:
        """Return the generic operation definition for applying a logical S gate."""
        return self().get_op("s")

    def s(self, n: int, d: int) -> ExtOp:
        """Apply a logical S gate."""
        return self._block_op(self.s_def, n, d)

    @functools.cached_property
    def sdg_def(self) -> OpDef:
        """Return the generic definition of the logical S dagger gate."""
        return self().get_op("sdg")

    def sdg(self, n: int, d: int) -> ExtOp:
        """Apply a logical S dagger gate."""
        return self._block_op(self.sdg_def, n, d)

    @functools.cached_property
    def rz_def(self) -> OpDef:
        """Return the generic definition of the logical Z rotation."""
        return self().get_op("rz")

    def rz(self, n: int, d: int) -> ExtOp:
        """Apply a logical Z rotation."""
        block = _SELF_DUAL_K1_TYPES.block(n, d)
        return self.rz_def.instantiate(
            [BoundedNatArg(n), BoundedNatArg(d)],
            FunctionType([block, rotation.rotation], [block]),
        )

    @functools.cached_property
    def cx_def(self) -> OpDef:
        """Return the generic operation definition for applying a logical CX gate."""
        return self().get_op("cx")

    def cx(self, n: int, d: int) -> ExtOp:
        """Apply a logical CX gate from the first block to the second."""
        return self._block_op(self.cx_def, n, d, inputs=2, outputs=2)

    @functools.cached_property
    def cz_def(self) -> OpDef:
        """Return the generic definition of the logical CZ gate."""
        return self().get_op("cz")

    def cz(self, n: int, d: int) -> ExtOp:
        """Apply a logical CZ gate."""
        return self._block_op(self.cz_def, n, d, inputs=2, outputs=2)

    @functools.cached_property
    def prep_tplus_def(self) -> OpDef:
        """Return the generic definition of logical T|+> preparation."""
        return self().get_op("prep_tplus")

    def prep_tplus(self, n: int, d: int) -> ExtOp:
        """Prepare a block in the logical T|+> state."""
        return self._block_op(self.prep_tplus_def, n, d, inputs=0)

    @functools.cached_property
    def inject_t_def(self) -> OpDef:
        """Return the generic definition of logical T injection."""
        return self().get_op("inject_t")

    def inject_t(self, n: int, d: int) -> ExtOp:
        """Apply T to the first block, consuming the second block in the T|+> state."""
        return self._block_op(self.inject_t_def, n, d, inputs=2)

    @functools.cached_property
    def inject_tdg_def(self) -> OpDef:
        """Return the generic definition of logical T dagger injection."""
        return self().get_op("inject_tdg")

    def inject_tdg(self, n: int, d: int) -> ExtOp:
        """Apply T dagger to the first block, consuming the second T|+> block."""
        return self._block_op(self.inject_tdg_def, n, d, inputs=2)

    @functools.cached_property
    def measure_z_def(self) -> OpDef:
        """Return the generic definition of destructive logical Z measurement."""
        return self().get_op("measure_z")

    def measure_z(self, n: int, d: int) -> ExtOp:
        """Consume a block and measure its logical qubit in the Z basis."""
        block = _SELF_DUAL_K1_TYPES.block(n, d)
        return self.measure_z_def.instantiate(
            [BoundedNatArg(n), BoundedNatArg(d)],
            FunctionType([block], [_STD_TYPES.logical_measurement(1)]),
        )
