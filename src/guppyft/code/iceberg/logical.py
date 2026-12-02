"""Guppy functions and types for the Iceberg QEC architecture."""

from collections.abc import Callable, Sequence
from math import pi
from typing import Generic, no_type_check

from guppylang import guppy
from guppylang.std.builtins import comptime
from guppylang.std.lang import owned
from guppylang.std.option import Option
from guppylang.std.quantum import Measurement
from guppylang_internals.decorator import custom_type, hugr_op
from guppylang_internals.tys import Effect
from guppylang_internals.tys.arg import Argument, ConstArg
from guppylang_internals.tys.common import ToHugrContext
from guppylang_internals.tys.param import ConstParam
from guppylang_internals.tys.ty import NumericType
from hugr import tys as ht
from hugr.ext import TypeDef

from guppyft.code._util import logical_op
from guppyft.extensions import iceberg_ops, iceberg_types
from guppyft.std import LogicalMeasurement


def _custom_block_type[T](block_ty_def: TypeDef) -> Callable[[type[T]], type[T]]:
    def to_hugr_ty(args: Sequence[Argument], ctx: ToHugrContext) -> ht.Type:
        [k_arg] = args
        assert isinstance(k_arg, ConstArg)
        return ht.ExtType(block_ty_def, [k_arg.to_hugr(ctx)])

    return custom_type(
        to_hugr_ty,
        copyable=False,
        droppable=False,
        params=[ConstParam(1, "k", NumericType(NumericType.Kind.Nat))],
    )


k = guppy.nat_var("k")


@_custom_block_type(iceberg_types.iceberg_block_def)
class Block(Generic[k]):  # type: ignore[misc]
    """An Iceberg logical block containing `k` logical qubits."""

    @hugr_op(logical_op(iceberg_ops.alloc_zero_def), effects=[Effect.ANY])
    @no_type_check
    def __new__() -> "Block[k]":
        """Allocate a block in the all-zero logical state."""

    @guppy
    @staticmethod
    @no_type_check
    def restore(block: "BorrowedBlock[k]" @ owned) -> "Block[k]":
        """Convert borrowed block (with all dynamic logical qubits restored) to
        block.

        :meta private:
        """
        return restore(block)

    @guppy
    @no_type_check
    def borrow(self: "Block[k]" @ owned) -> "BorrowedBlock[k]":
        """Convert block to borrowed block to allow dynamic logical qubits to be
        borrowed.

        :meta private:
        """
        return borrow(self)

    @guppy
    @no_type_check
    def x(self: "Block[k]", i: int) -> None:
        """X gate on the qubit with index ``i``."""
        x(self, i)

    @guppy
    @no_type_check
    def y(self: "Block[k]", i: int) -> None:
        """Y gate on the qubit with index ``i``."""
        y(self, i)

    @guppy
    @no_type_check
    def z(self: "Block[k]", i: int) -> None:
        """Z gate on the qubit with index ``i``."""
        z(self, i)

    @guppy
    @no_type_check
    def xx_intrablock(self: "Block[k]", i: int, j: int) -> None:
        """X gate on logical qubits ``i`` and ``j`` within a block."""
        xx_intrablock(self, i, j)

    @guppy
    @no_type_check
    def yy_intrablock(self: "Block[k]", i: int, j: int) -> None:
        """Y gate on logical qubits ``i`` and ``j`` within a block."""
        yy_intrablock(self, i, j)

    @guppy
    @no_type_check
    def zz_intrablock(self: "Block[k]", i: int, j: int) -> None:
        """Z gate on logical qubits ``i`` and ``j`` within a block."""
        zz_intrablock(self, i, j)

    @guppy
    @no_type_check
    def x_all_except_at(self: "Block[k]", i: int) -> None:
        """X gate on all qubits except that with index ``i``."""
        x_all_except_at(self, i)

    @guppy
    @no_type_check
    def z_all_except_at(self: "Block[k]", i: int) -> None:
        """Z gate on all qubits except that with index ``i``."""
        z_all_except_at(self, i)

    @guppy
    @no_type_check
    def x_all(self: "Block[k]") -> None:
        """X gate on all qubits."""
        x_all(self)

    @guppy
    @no_type_check
    def y_all(self: "Block[k]") -> None:
        """Y gate on all qubits."""
        y_all(self)

    @guppy
    @no_type_check
    def z_all(self: "Block[k]") -> None:
        """Z gate on all qubits."""
        z_all(self)

    @guppy
    @no_type_check
    def z_all_except_x_at(self: "Block[k]", i: int) -> None:
        """X gate on the qubit with index ``i``; Z on all others."""
        z_all_except_x_at(self, i)

    @guppy
    @no_type_check
    def x_all_except_z_at(self: "Block[k]", i: int) -> None:
        """Z gate on the qubit with index ``i``; X on all others."""
        x_all_except_z_at(self, i)

    @guppy
    @no_type_check
    def fan_out(self: "Block[k]", i: int) -> None:
        r"""Fan-out from the qubit with index ``i`` to all others.

        This is equivalent to applying the set of gates
        :math:`\{CX(i, j) \mid \forall j \neq i \}`, where ``i`` acts as the
        control for all of them.

        Note:
            This is performed via physical qubit relabelling, so it is free on
            Quantinuum devices thanks to all-to-all connectivity.
        """
        fan_out(self, i)

    @guppy
    @no_type_check
    def fan_in(self: "Block[k]", i: int) -> None:
        r"""Fan-in to the qubit with index ``i`` from all others.

        This is equivalent to applying the set of gates
        :math:`\{CX(j, i) \mid \forall j \neq i \}`, where ``i`` acts as the
        target for all of them.

        Note:
            This is performed via physical qubit relabelling, so it is free on
            Quantinuum devices thanks to all-to-all connectivity.
        """
        fan_in(self, i)

    @guppy
    @no_type_check
    def rx(self: "Block[k]", i: int, phase: float) -> None:
        """Rx rotation of ``phase`` radians on the qubit with index ``i``."""
        rx(self, i, phase)

    @guppy
    @no_type_check
    def ry(self: "Block[k]", i: int, phase: float) -> None:
        r"""Ry rotation of ``phase`` radians on logical qubit ``i``.

        This is implemented as the following product of logical unitaries:

        .. math::
            R_y(\theta) = R_x(-\pi/2) R_z(\theta) R_x(\pi/2)

        where :math:`\theta` is ``phase``.
        """
        ry(self, i, phase)

    @guppy
    @no_type_check
    def rz(self: "Block[k]", i: int, phase: float) -> None:
        """Rz rotation of ``phase`` radians on the qubit with index ``i``."""
        rz(self, i, phase)

    @guppy
    @no_type_check
    def pauli_exp_x_all(self: "Block[k]", phase: float) -> None:
        r"""Apply the logical all-X Pauli exponential.

        .. math::
            \exp(-i \tfrac{\theta}{2} X^{\otimes k})

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_x_all(self, phase)

    @guppy
    @no_type_check
    def pauli_exp_y_all(self: "Block[k]", phase: float) -> None:
        r"""Apply the logical all-Y Pauli exponential.

        .. math::
            \exp(-i \tfrac{\theta}{2} Y^{\otimes k})

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_y_all(self, phase)

    @guppy
    @no_type_check
    def pauli_exp_z_all(self: "Block[k]", phase: float) -> None:
        r"""Apply the logical all-Z Pauli exponential.

        .. math::
            \exp(-i \tfrac{\theta}{2} Z^{\otimes k})

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_z_all(self, phase)

    @guppy
    @no_type_check
    def pauli_exp_x_all_except_at(self: "Block[k]", i: int, phase: float) -> None:
        r"""Apply the Pauli exponential with I at ``i`` and X elsewhere.

        .. math::
            \exp(-i \tfrac{\theta}{2} (
                X^{\otimes i} \otimes I \otimes X^{\otimes(k-i-1)}
            ))

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_x_all_except_at(self, i, phase)

    @guppy
    @no_type_check
    def pauli_exp_z_all_except_at(self: "Block[k]", i: int, phase: float) -> None:
        r"""Apply the Pauli exponential with I at ``i`` and Z elsewhere.

        .. math::
            \exp(-i \tfrac{\theta}{2} (
                Z^{\otimes i} \otimes I \otimes Z^{\otimes(k-i-1)}
            ))

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_z_all_except_at(self, i, phase)

    @guppy
    @no_type_check
    def pauli_exp_x_all_except_z_at(self: "Block[k]", i: int, phase: float) -> None:
        r"""Apply the Pauli exponential with Z at ``i`` and X elsewhere.

        .. math::
            \exp(-i \tfrac{\theta}{2} (
                X^{\otimes i} \otimes Z \otimes X^{\otimes(k-i-1)}
            ))

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_x_all_except_z_at(self, i, phase)

    @guppy
    @no_type_check
    def pauli_exp_z_all_except_x_at(self: "Block[k]", i: int, phase: float) -> None:
        r"""Apply the Pauli exponential with X at ``i`` and Z elsewhere.

        .. math::
            \exp(-i \tfrac{\theta}{2} (
                Z^{\otimes i} \otimes X \otimes Z^{\otimes(k-i-1)}
            ))

        where :math:`\theta` is ``phase`` in radians and :math:`k` is the
        number of logical qubits in the block.
        """
        pauli_exp_z_all_except_x_at(self, i, phase)

    @guppy
    @no_type_check
    def h_all(self: "Block[k]") -> None:
        """H gate on all qubits."""
        h_all(self)

    @guppy
    @no_type_check
    def xx_phase_intrablock(self: "Block[k]", i: int, j: int, phase: float) -> None:
        """XXPhase rotation of ``phase`` radians on logical qubits ``i`` and ``j``
        within a block."""
        xx_phase_intrablock(self, i, j, phase)

    @guppy
    @no_type_check
    def yy_phase_intrablock(self: "Block[k]", i: int, j: int, phase: float) -> None:
        """YYPhase rotation of ``phase`` radians on logical qubits ``i`` and ``j``
        within a block."""
        yy_phase_intrablock(self, i, j, phase)

    @guppy
    @no_type_check
    def zz_phase_intrablock(self: "Block[k]", i: int, j: int, phase: float) -> None:
        """ZZPhase rotation of ``phase`` radians on logical qubits ``i`` and ``j``
        within a block."""
        zz_phase_intrablock(self, i, j, phase)

    @guppy
    @no_type_check
    def cx_intrablock(self: "Block[k]", i: int, j: int) -> None:
        """CX gate within a block, with logical control ``i`` and logical target
        ``j``."""
        cx_intrablock(self, i, j)

    @guppy
    @no_type_check
    def discard(self: "Block[k]" @ owned) -> None:
        """Free the block."""
        discard(self)

    @guppy
    @no_type_check
    def measure_all(self: "Block[k]" @ owned) -> LogicalMeasurement[k]:
        """Destructive measurement of all qubits in the block.

        Returns:
            The measurement outcomes for all logical qubits in the block, ordered
            by their index.

        Note:
            This detects single flip errors by measuring the Z stabilizer, and
            may exit the program upon error detection.
            The Z stabilizer is always measured, since it can be computed directly
            from the physical outcomes with no additional overhead.
            Optionally, the X stabilizer may be measured as well: see
            :py:meth:`~guppyft.code.iceberg.encode.IcebergBuilder.with_syndrome_extraction_during_measurement`.
        """
        return measure_all(self)

    @guppy
    @no_type_check
    def swap_intrablock(self: "Block[k]", i: int, j: int) -> None:
        """Swap of logical qubits ``i`` and ``j`` within a block.

        Note:
            This is performed via physical qubit relabelling, so it is free on
            Quantinuum devices thanks to all-to-all connectivity.
        """
        swap_intrablock(self, i, j)

    @guppy
    @no_type_check
    def measure_syndrome(self: "Block[k]") -> tuple[Measurement, Measurement]:
        r"""Syndrome measurement.

        Returns:
            The stabilizer measurement outcomes in the order
            :math:`(X^{\otimes (k+2)}, Z^{\otimes (k+2)})`.
        """
        return measure_syndrome(self)

    @guppy
    @no_type_check
    def try_measure_one_x(self: "Block[k]", i: int) -> Option[Measurement]:
        """Fallible non-destructive measurement in the X basis of the qubit
        with index ``i``.

        Returns:
            The measurement outcome, if no error was detected *during* the gadget,
            otherwise ``nothing``.

        Note:
            It does not detect errors that occur before the gadget.
            To do so, use :py:func:`measure_syndrome` instead.
        """
        return try_measure_one_x(self, i)

    @guppy
    @no_type_check
    def try_measure_one_z(self: "Block[k]", i: int) -> Option[Measurement]:
        """Fallible non-destructive measurement in the Z basis of the qubit
        with index ``i``.

        Returns:
            The measurement outcome, if no error was detected *during* the gadget,
            otherwise ``nothing``.

        Note:
            It does not detect errors that occur before the gadget.
            To do so, use :py:func:`measure_syndrome` instead.
        """
        return try_measure_one_z(self, i)


@custom_type(iceberg_types.iceberg_qubit(), copyable=False, droppable=False)
class Qubit:
    """A dynamic logical qubit from an Iceberg logical block.

    :meta private:
    """

    @hugr_op(logical_op(iceberg_ops.alloc_dynq_def), effects=[Effect.ANY])
    @no_type_check
    def __new__() -> "Qubit":
        """Allocate a dynamic logical qubit."""

    @guppy
    @no_type_check
    def x(self: "Qubit") -> None:
        """X gate."""
        x_dynq(self)

    @guppy
    @no_type_check
    def y(self: "Qubit") -> None:
        """Y gate."""
        y_dynq(self)

    @guppy
    @no_type_check
    def z(self: "Qubit") -> None:
        """Z gate."""
        z_dynq(self)

    @guppy
    @no_type_check
    def rx(self: "Qubit", phase: float) -> None:
        """Rx rotation of `phase` radians."""
        rx_dynq(self, phase)

    @guppy
    @no_type_check
    def ry(self: "Qubit", phase: float) -> None:
        r"""Ry rotation of ``phase`` radians on a dynamic logical qubit.

        Ry is not a primitive and is implemented here as
        .. math::

            R_y(\theta) = R_x(-\pi/2) R_z(\theta) R_x(\pi/2)

        where :math:`\theta` is ``phase``.
        """
        ry_dynq(self, phase)

    @guppy
    @no_type_check
    def rz(self: "Qubit", phase: float) -> None:
        """Rz rotation of `phase` radians."""
        rz_dynq(self, phase)

    @guppy
    @no_type_check
    def measure_z(self: "Qubit" @ owned) -> Measurement:
        """Consume the qubit and request a Z-basis measurement.

        Note:
            The measurement may not be performed immediately. The runtime
            will defer pending Z measurements on the same block and attempt
            to perform whole-block measurements where possible.
        """
        return measure_z_dynq(self)

    @guppy
    @no_type_check
    def try_measure_x(self: "Qubit") -> Option[Measurement]:
        """Fallible non-destructive measurement in the X basis."""
        return try_measure_x_dynq(self)

    @guppy
    @no_type_check
    def try_measure_z(self: "Qubit") -> Option[Measurement]:
        """Fallible non-destructive measurement in the Z basis."""
        return try_measure_z_dynq(self)


@_custom_block_type(iceberg_types.iceberg_borrowed_block_def)
class BorrowedBlock(Generic[k]):  # type: ignore[misc]
    """A borrowed Iceberg logical block.

    :meta private:
    """

    @guppy
    @no_type_check
    def take(self: "BorrowedBlock[k]", idx: int) -> Qubit:
        """Extract a dynamic logical qubit from a borrowed block."""
        return take(self, idx)

    @guppy
    @no_type_check
    def put(self: "BorrowedBlock[k]", qb: Qubit @ owned) -> None:
        """Return a dynamic logical qubit to its originating block."""
        put(self, qb)


@_custom_block_type(iceberg_types.iceberg_pre_block_def)
class PreBlock(Generic[k]):  # type: ignore[misc]
    """A candidate Iceberg logical block whose preparation may have failed."""

    @hugr_op(logical_op(iceberg_ops.try_alloc_zero_def), effects=[Effect.ANY])
    @no_type_check
    def __new__() -> "PreBlock[k]":
        """Attempt to allocate a block in the all-zero logical state."""

    @hugr_op(logical_op(iceberg_ops.check_pre_block_def), effects=())
    @no_type_check
    def check(self: "PreBlock[k]" @ owned) -> Option[Block[k]]:
        """Check whether state preparation succeeded."""


@hugr_op(logical_op(iceberg_ops.x_def), effects=())
@no_type_check
def x(block: Block[k], i: int) -> None:
    """X gate on the qubit with index ``i``."""


@hugr_op(logical_op(iceberg_ops.y_def), effects=())
@no_type_check
def y(block: Block[k], i: int) -> None:
    """Y gate on the qubit with index ``i``."""


@hugr_op(logical_op(iceberg_ops.z_def), effects=())
@no_type_check
def z(block: Block[k], i: int) -> None:
    """Z gate on the qubit with index ``i``."""


@hugr_op(logical_op(iceberg_ops.xx_intrablock_def), effects=())
@no_type_check
def xx_intrablock(block: Block[k], i: int, j: int) -> None:
    """X gate on logical qubits ``i`` and ``j`` within a block."""


@hugr_op(logical_op(iceberg_ops.yy_intrablock_def), effects=())
@no_type_check
def yy_intrablock(block: Block[k], i: int, j: int) -> None:
    """Y gate on logical qubits ``i`` and ``j`` within a block."""


@hugr_op(logical_op(iceberg_ops.zz_intrablock_def), effects=())
@no_type_check
def zz_intrablock(block: Block[k], i: int, j: int) -> None:
    """Z gate on logical qubits ``i`` and ``j`` within a block."""


@hugr_op(logical_op(iceberg_ops.x_all_except_at_def), effects=())
@no_type_check
def x_all_except_at(block: Block[k], i: int) -> None:
    """X gate on all qubits except that with index ``i``."""


@hugr_op(logical_op(iceberg_ops.z_all_except_at_def), effects=())
@no_type_check
def z_all_except_at(block: Block[k], i: int) -> None:
    """Z gate on all qubits except that with index ``i``."""


@hugr_op(logical_op(iceberg_ops.x_all_def), effects=())
@no_type_check
def x_all(block: Block[k]) -> None:
    """X gate on all qubits."""


@hugr_op(logical_op(iceberg_ops.y_all_def), effects=())
@no_type_check
def y_all(block: Block[k]) -> None:
    """Y gate on all qubits."""


@hugr_op(logical_op(iceberg_ops.z_all_def), effects=())
@no_type_check
def z_all(block: Block[k]) -> None:
    """Z gate on all qubits."""


@hugr_op(logical_op(iceberg_ops.z_all_except_x_at_def), effects=())
@no_type_check
def z_all_except_x_at(block: Block[k], i: int) -> None:
    """X gate on the qubit with index ``i``; Z on all others."""


@hugr_op(logical_op(iceberg_ops.x_all_except_z_at_def), effects=())
@no_type_check
def x_all_except_z_at(block: Block[k], i: int) -> None:
    """Z gate on the qubit with index ``i``; X on all others."""


@hugr_op(logical_op(iceberg_ops.fan_out_def), effects=())
@no_type_check
def fan_out(block: Block[k], i: int) -> None:
    r"""Fan-out from the qubit with index ``i`` to all others.

    This is equivalent to applying the set of gates
    :math:`\{CX(i, j) \mid \forall j \neq i \}`, where ``i`` acts as the
    control for all of them.

    Note:
        This is performed via physical qubit relabelling, so it is free on
        Quantinuum devices thanks to all-to-all connectivity.
    """


@hugr_op(logical_op(iceberg_ops.fan_in_def), effects=())
@no_type_check
def fan_in(block: Block[k], i: int) -> None:
    r"""Fan-in to the qubit with index ``i`` from all others.

    This is equivalent to applying the set of gates
    :math:`\{CX(j, i) \mid \forall j \neq i \}`, where ``i`` acts as the
    target for all of them.

    Note:
        This is performed via physical qubit relabelling, so it is free on
        Quantinuum devices thanks to all-to-all connectivity.
    """


@hugr_op(logical_op(iceberg_ops.rx_def), effects=())
@no_type_check
def rx(block: Block[k], i: int, phase: float) -> None:
    """Rx rotation of ``phase`` radians on the qubit with index ``i``."""


@guppy
@no_type_check
def ry(block: Block[k], i: int, phase: float) -> None:
    r"""Ry rotation of ``phase`` radians on logical qubit ``i``.

    This is implemented as the following product of logical unitaries:

    .. math::
        R_y(\theta) = R_x(-\pi/2) R_z(\theta) R_x(\pi/2)

    where :math:`\theta` is ``phase``.
    """
    rx(block, i, comptime(pi / 2))
    rz(block, i, phase)
    rx(block, i, comptime(-pi / 2))


@hugr_op(logical_op(iceberg_ops.rz_def), effects=())
@no_type_check
def rz(block: Block[k], i: int, phase: float) -> None:
    """Rz rotation of ``phase`` radians on the qubit with index ``i``."""


@hugr_op(logical_op(iceberg_ops.pauli_exp_x_all_def), effects=())
@no_type_check
def pauli_exp_x_all(block: Block[k], phase: float) -> None:
    r"""Apply the logical all-X Pauli exponential.

    .. math::
        \exp(-i \tfrac{\theta}{2} X^{\otimes k})

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.pauli_exp_y_all_def), effects=())
@no_type_check
def pauli_exp_y_all(block: Block[k], phase: float) -> None:
    r"""Apply the logical all-Y Pauli exponential.

    .. math::
        \exp(-i \tfrac{\theta}{2} Y^{\otimes k})

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.pauli_exp_z_all_def), effects=())
@no_type_check
def pauli_exp_z_all(block: Block[k], phase: float) -> None:
    r"""Apply the logical all-Z Pauli exponential.

    .. math::
        \exp(-i \tfrac{\theta}{2} Z^{\otimes k})

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.pauli_exp_x_all_except_at_def), effects=())
@no_type_check
def pauli_exp_x_all_except_at(block: Block[k], i: int, phase: float) -> None:
    r"""Apply the Pauli exponential with I at ``i`` and X elsewhere.

    .. math::
        \exp(-i \tfrac{\theta}{2} (
            X^{\otimes i} \otimes I \otimes X^{\otimes(k-i-1)}
        ))

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.pauli_exp_z_all_except_at_def), effects=())
@no_type_check
def pauli_exp_z_all_except_at(block: Block[k], i: int, phase: float) -> None:
    r"""Apply the Pauli exponential with I at ``i`` and Z elsewhere.

    .. math::
        \exp(-i \tfrac{\theta}{2} (
            Z^{\otimes i} \otimes I \otimes Z^{\otimes(k-i-1)}
        ))

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.pauli_exp_x_all_except_z_at_def), effects=())
@no_type_check
def pauli_exp_x_all_except_z_at(block: Block[k], i: int, phase: float) -> None:
    r"""Apply the Pauli exponential with Z at ``i`` and X elsewhere.

    .. math::
        \exp(-i \tfrac{\theta}{2} (
            X^{\otimes i} \otimes Z \otimes X^{\otimes(k-i-1)}
        ))

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.pauli_exp_z_all_except_x_at_def), effects=())
@no_type_check
def pauli_exp_z_all_except_x_at(block: Block[k], i: int, phase: float) -> None:
    r"""Apply the Pauli exponential with X at ``i`` and Z elsewhere.

    .. math::
        \exp(-i \tfrac{\theta}{2} (
            Z^{\otimes i} \otimes X \otimes Z^{\otimes(k-i-1)}
        ))

    where :math:`\theta` is ``phase`` in radians and :math:`k` is the
    number of logical qubits in the block.
    """


@hugr_op(logical_op(iceberg_ops.h_all_def), effects=())
@no_type_check
def h_all(block: Block[k]) -> None:
    """H gate on all qubits."""


@hugr_op(logical_op(iceberg_ops.xx_phase_intrablock_def), effects=())
@no_type_check
def xx_phase_intrablock(block: Block[k], i: int, j: int, phase: float) -> None:
    """XXPhase rotation of ``phase`` radians on logical qubits ``i`` and ``j``
    within a block."""


@hugr_op(logical_op(iceberg_ops.yy_phase_intrablock_def), effects=())
@no_type_check
def yy_phase_intrablock(block: Block[k], i: int, j: int, phase: float) -> None:
    """YYPhase rotation of ``phase`` radians on logical qubits ``i`` and ``j``
    within a block."""


@hugr_op(logical_op(iceberg_ops.zz_phase_intrablock_def), effects=())
@no_type_check
def zz_phase_intrablock(block: Block[k], i: int, j: int, phase: float) -> None:
    """ZZPhase rotation of ``phase`` radians on logical qubits ``i`` and ``j``
    within a block."""


@hugr_op(logical_op(iceberg_ops.cx_intrablock_def), effects=())
@no_type_check
def cx_intrablock(block: Block[k], i: int, j: int) -> None:
    """CX gate within a block, with logical control ``i`` and logical target
    ``j``."""


@hugr_op(logical_op(iceberg_ops.swap_intrablock_def), effects=())
@no_type_check
def swap_intrablock(block: Block[k], i: int, j: int) -> None:
    """Swap of logical qubits ``i`` and ``j`` within a block.

    Note:
        This is performed via physical qubit relabelling, so it is free on
        Quantinuum devices thanks to all-to-all connectivity.
    """


@hugr_op(logical_op(iceberg_ops.xx_phase_interblock_def), effects=())
@no_type_check
def xx_phase_interblock(
    block0: Block[k], block1: Block[k], i0: int, i1: int, phase: float
) -> None:
    """XXPhase rotation of ``phase`` radians on two logical qubits in different blocks.

    The targets are index ``i0`` in ``block0`` and index ``i1`` in ``block1``."""


@hugr_op(logical_op(iceberg_ops.yy_phase_interblock_def), effects=())
@no_type_check
def yy_phase_interblock(
    block0: Block[k], block1: Block[k], i0: int, i1: int, phase: float
) -> None:
    """YYPhase rotation of ``phase`` radians on two logical qubits in different blocks.

    The targets are index ``i0`` in ``block0`` and index ``i1`` in ``block1``."""


@hugr_op(logical_op(iceberg_ops.zz_phase_interblock_def), effects=())
@no_type_check
def zz_phase_interblock(
    block0: Block[k], block1: Block[k], i0: int, i1: int, phase: float
) -> None:
    """ZZPhase rotation of ``phase`` radians on two logical qubits in different blocks.

    The targets are index ``i0`` in ``block0`` and index ``i1`` in ``block1``."""


@hugr_op(logical_op(iceberg_ops.cx_interblock_def), effects=())
@no_type_check
def cx_interblock(block0: Block[k], block1: Block[k], i0: int, i1: int) -> None:
    """CX gate on two logical qubits in different blocks.

    The control is index ``i0`` in ``block0``; the target is index ``i1`` in
    ``block1``."""


@hugr_op(logical_op(iceberg_ops.cx_all_def), effects=())
@no_type_check
def cx_all(block0: Block[k], block1: Block[k]) -> None:
    """CX gates between all corresponding pairs of logical qubits in two blocks.

    For every index ``i``, logical qubit ``i`` in ``block0`` controls a CX targeting
    logical qubit ``i`` in ``block1``."""


@hugr_op(logical_op(iceberg_ops.free_def), effects=[Effect.ANY])
@no_type_check
def discard(block: Block[k] @ owned) -> None:
    """Free the block."""


@hugr_op(logical_op(iceberg_ops.measure_syndrome_def), effects=())
@no_type_check
def measure_syndrome(block: Block[k]) -> tuple[Measurement, Measurement]:
    r"""Syndrome measurement.

    Returns:
        The stabilizer measurement outcomes in the order
        :math:`(X^{\otimes (k+2)}, Z^{\otimes (k+2)})`.
    """


@hugr_op(logical_op(iceberg_ops.measure_all_def), effects=[Effect.ANY])
@no_type_check
def measure_all(block: Block[k] @ owned) -> LogicalMeasurement[k]:
    """Destructive measurement of all qubits in the block.

    Returns:
        The measurement outcomes for all logical qubits in the block, ordered
        by their index.

    Note:
        This detects single flip errors by measuring the Z stabilizer, and
        may exit the program upon error detection.
        The Z stabilizer is always measured, since it can be computed directly
        from the physical outcomes with no additional overhead.
        Optionally, the X stabilizer may be measured as well: see
        :py:meth:`~guppyft.code.iceberg.encode.IcebergBuilder.with_syndrome_extraction_during_measurement`.
    """


@hugr_op(logical_op(iceberg_ops.try_measure_one_x_def), effects=())
@no_type_check
def try_measure_one_x(block: Block[k], i: int) -> Option[Measurement]:
    """Fallible non-destructive measurement in the X basis of the qubit
    with index ``i``.

    Returns:
        The measurement outcome, if no error was detected *during* the gadget,
        otherwise ``nothing``.

    Note:
        It does not detect errors that occur before the gadget.
        To do so, use :py:func:`measure_syndrome` instead.
    """


@hugr_op(logical_op(iceberg_ops.try_measure_one_z_def), effects=())
@no_type_check
def try_measure_one_z(block: Block[k], i: int) -> Option[Measurement]:
    """Fallible non-destructive measurement in the Z basis of the qubit
    with index ``i``.

    Returns:
        The measurement outcome, if no error was detected *during* the gadget,
        otherwise ``nothing``.

    Note:
        It does not detect errors that occur before the gadget.
        To do so, use :py:func:`measure_syndrome` instead.
    """


@hugr_op(logical_op(iceberg_ops.try_alloc_dynq_def), effects=[Effect.ANY])
@no_type_check
def try_alloc_dynq() -> Option[Qubit]:
    """Fallible allocation of a qubit in the zero state.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.free_dynq_def), effects=[Effect.ANY])
@no_type_check
def free_dynq(qubit: Qubit @ owned) -> None:
    """Free ``qubit``.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.x_dynq_def), effects=())
@no_type_check
def x_dynq(qubit: Qubit) -> None:
    """X gate.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.y_dynq_def), effects=())
@no_type_check
def y_dynq(qubit: Qubit) -> None:
    """Y gate.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.z_dynq_def), effects=())
@no_type_check
def z_dynq(qubit: Qubit) -> None:
    """Z gate.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.rx_dynq_def), effects=())
@no_type_check
def rx_dynq(qubit: Qubit, phase: float) -> None:
    """Rx rotation of ``phase`` radians.

    :meta private:
    """


@guppy
@no_type_check
def ry_dynq(qubit: Qubit, phase: float) -> None:
    r"""Ry rotation of ``phase`` radians on a dynamic logical qubit.

    Ry is not a primitive and is implemented here as
    .. math::

        R_y(\theta) = R_x(-\pi/2) R_z(\theta) R_x(\pi/2)

    where :math:`\theta` is ``phase``.

    :meta private:
    """
    rx_dynq(qubit, comptime(pi / 2))
    rz_dynq(qubit, phase)
    rx_dynq(qubit, comptime(-pi / 2))


@hugr_op(logical_op(iceberg_ops.rz_dynq_def), effects=())
@no_type_check
def rz_dynq(qubit: Qubit, phase: float) -> None:
    """Rz rotation of ``phase`` radians.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.try_measure_x_dynq_def), effects=())
@no_type_check
def try_measure_x_dynq(qubit: Qubit) -> Option[Measurement]:
    """Fallible non-destructive measurement in the X basis.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.try_measure_z_dynq_def), effects=())
@no_type_check
def try_measure_z_dynq(qubit: Qubit) -> Option[Measurement]:
    """Fallible non-destructive measurement in the Z basis.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.measure_z_dynq_def), effects=[Effect.ANY])
@no_type_check
def measure_z_dynq(qubit: Qubit @ owned) -> Measurement:
    """Consume a dynamic logical qubit and request a Z measurement.

    The result can be read later. A detected measurement error exits the shot.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.xx_phase_dynq_def), effects=())
@no_type_check
def xx_phase_dynq(qubit0: Qubit, qubit1: Qubit, phase: float) -> None:
    """XXPhase rotation of ``phase`` radians on two qubits.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.yy_phase_dynq_def), effects=())
@no_type_check
def yy_phase_dynq(qubit0: Qubit, qubit1: Qubit, phase: float) -> None:
    """YYPhase rotation of ``phase`` radians on two qubits.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.zz_phase_dynq_def), effects=())
@no_type_check
def zz_phase_dynq(qubit0: Qubit, qubit1: Qubit, phase: float) -> None:
    """ZZPhase rotation of ``phase`` radians on two qubits.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.cx_dynq_def), effects=())
@no_type_check
def cx_dynq(qubit0: Qubit, qubit1: Qubit) -> None:
    """CX gate on ``qubit0`` (control) and ``qubit1`` (target).

    :meta private:
    """


@hugr_op(
    logical_op(iceberg_ops.take_def),
    effects=[Effect.PANIC],  # Panics if `qubit` has already been borrowed
)
@no_type_check
def take(block: BorrowedBlock[k], idx: int) -> Qubit:
    """Extract a dynamic logical qubit from a borrowed block.

    :meta private:
    """


@hugr_op(logical_op(iceberg_ops.borrow_def), effects=())
@no_type_check
def borrow(block: Block[k] @ owned) -> BorrowedBlock[k]:
    """Convert block to borrowed block to allow dynamic logical qubits to be
    borrowed.

    :meta private:
    """


@hugr_op(
    logical_op(iceberg_ops.restore_def),
    effects=[Effect.PANIC],  # Panics if not all borrowed qubits have been returned
)
@no_type_check
def restore(block: BorrowedBlock[k] @ owned) -> Block[k]:
    """Convert borrowed block (with all dynamic logical qubits restored) to
    block.

    :meta private:
    """


@hugr_op(
    logical_op(iceberg_ops.put_def),
    effects=[Effect.PANIC],  # Panics if `qubit` does not belong to block
)
@no_type_check
def put(block: BorrowedBlock[k], qb: Qubit @ owned) -> None:
    """Return a dynamic logical qubit to its originating block.

    :meta private:
    """
