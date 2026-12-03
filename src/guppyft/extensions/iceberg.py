"""Iceberg code extension."""

import functools

from hugr.ext import Extension, OpDef, TypeDef
from hugr.ops import ExtOp
from hugr.std.float import FLOAT_T
from hugr.std.int import int_t
from hugr.tys import BoundedNatArg, ExtType, FunctionType, Option
from tket_exts import measurement

from ._util import load_extension

_IDX_T = int_t(6)
_MEAS_T = measurement.measurement_t


class IcebergTypesExtension:
    """Extension providing the Iceberg logical types."""

    def __call__(self) -> Extension:
        """Returns the Iceberg types extension."""
        return load_extension("guppyft.iceberg.types")

    @functools.cached_property
    def iceberg_block_def(self) -> TypeDef:
        """An Iceberg code block.

        This is the generic type definition. For the instantiated type, see
        `iceberg_block`.
        """
        return self().get_type("block")

    def iceberg_block(self, k: int) -> ExtType:
        """An Iceberg code block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        return self.iceberg_block_def.instantiate([BoundedNatArg(k)])

    @functools.cached_property
    def iceberg_borrowed_block_def(self) -> TypeDef:
        """A borrowed Iceberg code block.

        This is the generic type definition. For the instantiated type, see
        `iceberg_borrowed_block`.
        """
        return self().get_type("borrowed_block")

    def iceberg_borrowed_block(self, k: int) -> ExtType:
        """A borrowed Iceberg code block.

        Args:
            k: The number of logical qubits encoded in the original block.
        """
        return self.iceberg_borrowed_block_def.instantiate([BoundedNatArg(k)])

    @functools.cached_property
    def iceberg_pre_block_def(self) -> TypeDef:
        """An Iceberg code pre-block.

        This is the generic type definition. For the instantiated type, see
        `iceberg_pre_block`.
        """
        return self().get_type("pre_block")

    def iceberg_pre_block(self, k: int) -> ExtType:
        """An Iceberg code pre-block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        return self.iceberg_pre_block_def.instantiate([BoundedNatArg(k)])

    @functools.cached_property
    def iceberg_qubit_def(self) -> TypeDef:
        """A "dynamic" logical qubit belonging to an unspecified block.

        This is the generic type definition. For the instantiated type, see
        `iceberg_qubit`.
        """
        return self().get_type("qubit")

    def iceberg_qubit(self) -> ExtType:
        """A "dynamic" logical qubit belonging to an unspecified block."""
        return self.iceberg_qubit_def.instantiate([])


_ICEBERG_TYPES = IcebergTypesExtension()
_DYNQ_T = _ICEBERG_TYPES.iceberg_qubit()


class IcebergOpsExtension:
    """Extension providing the Iceberg logical operations."""

    def __call__(self) -> Extension:
        """Returns the Iceberg ops extension."""
        return load_extension(
            "guppyft.iceberg.ops", ("guppyft.std.types", "guppyft.iceberg.types")
        )

    # x

    @functools.cached_property
    def x_def(self) -> OpDef:
        """Apply an X gate to one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `x`."""
        return self().get_op("x")

    def x(self, k: int) -> ExtOp:
        """Apply an X gate to one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.x_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # y

    @functools.cached_property
    def y_def(self) -> OpDef:
        """Apply a Y gate to one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `y`."""
        return self().get_op("y")

    def y(self, k: int) -> ExtOp:
        """Apply a Y gate to one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.y_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # z

    @functools.cached_property
    def z_def(self) -> OpDef:
        """Apply a Z gate to one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `z`."""
        return self().get_op("z")

    def z(self, k: int) -> ExtOp:
        """Apply a Z gate to one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.z_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # xx_intrablock

    @functools.cached_property
    def xx_intrablock_def(self) -> OpDef:
        """Apply an X gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `xx_intrablock`."""
        return self().get_op("xx_intrablock")

    def xx_intrablock(self, k: int) -> ExtOp:
        """Apply an X gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.xx_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T, _IDX_T], [block_type]),
        )

    # yy_intrablock

    @functools.cached_property
    def yy_intrablock_def(self) -> OpDef:
        """Apply a Y gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `yy_intrablock`."""
        return self().get_op("yy_intrablock")

    def yy_intrablock(self, k: int) -> ExtOp:
        """Apply a Y gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.yy_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T, _IDX_T], [block_type]),
        )

    # zz_intrablock

    @functools.cached_property
    def zz_intrablock_def(self) -> OpDef:
        """Apply a Z gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `zz_intrablock`."""
        return self().get_op("zz_intrablock")

    def zz_intrablock(self, k: int) -> ExtOp:
        """Apply a Z gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.zz_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T, _IDX_T], [block_type]),
        )

    # x_all_except_at

    @functools.cached_property
    def x_all_except_at_def(self) -> OpDef:
        """Apply an X gate to all but one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `x_all_except_at`."""
        return self().get_op("x_all_except_at")

    def x_all_except_at(self, k: int) -> ExtOp:
        """Apply an X gate to all but one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.x_all_except_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # z_all_except_at

    @functools.cached_property
    def z_all_except_at_def(self) -> OpDef:
        """Apply a Z gate to all but one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `z_all_except_at`."""
        return self().get_op("z_all_except_at")

    def z_all_except_at(self, k: int) -> ExtOp:
        """Apply a Z gate to all but one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.z_all_except_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # x_all

    @functools.cached_property
    def x_all_def(self) -> OpDef:
        """Apply an X gate to all qubits.

        This is the generic operation definition. For the instantiated operation, see
        `x_all`."""
        return self().get_op("x_all")

    def x_all(self, k: int) -> ExtOp:
        """Apply an X gate to all qubits.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.x_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type], [block_type]),
        )

    # y_all

    @functools.cached_property
    def y_all_def(self) -> OpDef:
        """Apply a Y gate to all qubits.

        This is the generic operation definition. For the instantiated operation, see
        `y_all`."""
        return self().get_op("y_all")

    def y_all(self, k: int) -> ExtOp:
        """Apply a Y gate to all qubits.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.y_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type], [block_type]),
        )

    # z_all

    @functools.cached_property
    def z_all_def(self) -> OpDef:
        """Apply a Z gate to all qubits.

        This is the generic operation definition. For the instantiated operation, see
        `z_all`."""
        return self().get_op("z_all")

    def z_all(self, k: int) -> ExtOp:
        """Apply a Z gate to all qubits.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.z_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type], [block_type]),
        )

    # z_all_except_x_at

    @functools.cached_property
    def z_all_except_x_at_def(self) -> OpDef:
        """Apply an X gate to one qubit and a Z to the rest.

        This is the generic operation definition. For the instantiated operation, see
        `z_all_except_x_at`."""
        return self().get_op("z_all_except_x_at")

    def z_all_except_x_at(self, k: int) -> ExtOp:
        """Apply an X gate to one qubit and a Z to the rest.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.z_all_except_x_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # x_all_except_z_at

    @functools.cached_property
    def x_all_except_z_at_def(self) -> OpDef:
        """Apply a Z gate to one qubit and an X to the rest.

        This is the generic operation definition. For the instantiated operation, see
        `x_all_except_z_at`."""
        return self().get_op("x_all_except_z_at")

    def x_all_except_z_at(self, k: int) -> ExtOp:
        """Apply a Z gate to one qubit and an X to the rest.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.x_all_except_z_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # fan_out

    @functools.cached_property
    def fan_out_def(self) -> OpDef:
        """Fan out from one qubit to the rest.

        This is the generic operation definition. For the instantiated operation, see
        `fan_out`."""
        return self().get_op("fan_out")

    def fan_out(self, k: int) -> ExtOp:
        """Fan out from one qubit to the rest.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.fan_out_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # fan_in

    @functools.cached_property
    def fan_in_def(self) -> OpDef:
        """Fan in to one qubit from the rest.

        This is the generic operation definition. For the instantiated operation, see
        `fan_in`."""
        return self().get_op("fan_in")

    def fan_in(self, k: int) -> ExtOp:
        """Fan in to one qubit from the rest.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.fan_in_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T], [block_type]),
        )

    # rx

    @functools.cached_property
    def rx_def(self) -> OpDef:
        """Apply an Rx gate to one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `rx`."""
        return self().get_op("rx")

    def rx(self, k: int) -> ExtOp:
        """Apply an Rx gate to one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.rx_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # rz

    @functools.cached_property
    def rz_def(self) -> OpDef:
        """Apply an Rz gate to one qubit.

        This is the generic operation definition. For the instantiated operation, see
        `rz`."""
        return self().get_op("rz")

    def rz(self, k: int) -> ExtOp:
        """Apply an Rz gate to one qubit.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.rz_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # pauli_exp_x_all

    @functools.cached_property
    def pauli_exp_x_all_def(self) -> OpDef:
        r"""Apply the logical all-X Pauli exponential.

        .. math::

            \exp(-i \theta X^{\otimes k} / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_x_all``.
        """
        return self().get_op("pauli_exp_x_all")

    def pauli_exp_x_all(self, k: int) -> ExtOp:
        r"""Apply the logical all-X Pauli exponential.

        .. math::

            \exp(-i \theta X^{\otimes k} / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_x_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, FLOAT_T], [block_type]),
        )

    # pauli_exp_y_all

    @functools.cached_property
    def pauli_exp_y_all_def(self) -> OpDef:
        r"""Apply the logical all-Y Pauli exponential.

        .. math::

            \exp(-i \theta Y^{\otimes k} / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_y_all``.
        """
        return self().get_op("pauli_exp_y_all")

    def pauli_exp_y_all(self, k: int) -> ExtOp:
        r"""Apply the logical all-Y Pauli exponential.

        .. math::

            \exp(-i \theta Y^{\otimes k} / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_y_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, FLOAT_T], [block_type]),
        )

    # pauli_exp_z_all

    @functools.cached_property
    def pauli_exp_z_all_def(self) -> OpDef:
        r"""Apply the logical all-Z Pauli exponential.

        .. math::

            \exp(-i \theta Z^{\otimes k} / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_z_all``.
        """
        return self().get_op("pauli_exp_z_all")

    def pauli_exp_z_all(self, k: int) -> ExtOp:
        r"""Apply the logical all-Z Pauli exponential.

        .. math::

            \exp(-i \theta Z^{\otimes k} / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_z_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, FLOAT_T], [block_type]),
        )

    # pauli_exp_x_all_except_at

    @functools.cached_property
    def pauli_exp_x_all_except_at_def(self) -> OpDef:
        r"""Apply the Pauli exponential with I at ``i`` and X elsewhere.

        .. math::

            \exp(-i \theta (
                X^{\otimes i} \otimes I \otimes X^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_x_all_except_at``.
        """
        return self().get_op("pauli_exp_x_all_except_at")

    def pauli_exp_x_all_except_at(self, k: int) -> ExtOp:
        r"""Apply the Pauli exponential with I at ``i`` and X elsewhere.

        .. math::

            \exp(-i \theta (
                X^{\otimes i} \otimes I \otimes X^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_x_all_except_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # pauli_exp_z_all_except_at

    @functools.cached_property
    def pauli_exp_z_all_except_at_def(self) -> OpDef:
        r"""Apply the Pauli exponential with I at ``i`` and Z elsewhere.

        .. math::

            \exp(-i \theta (
                Z^{\otimes i} \otimes I \otimes Z^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_z_all_except_at``.
        """
        return self().get_op("pauli_exp_z_all_except_at")

    def pauli_exp_z_all_except_at(self, k: int) -> ExtOp:
        r"""Apply the Pauli exponential with I at ``i`` and Z elsewhere.

        .. math::

            \exp(-i \theta (
                Z^{\otimes i} \otimes I \otimes Z^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_z_all_except_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # pauli_exp_x_all_except_z_at

    @functools.cached_property
    def pauli_exp_x_all_except_z_at_def(self) -> OpDef:
        r"""Apply the Pauli exponential with Z at ``i`` and X elsewhere.

        .. math::

            \exp(-i \theta (
                X^{\otimes i} \otimes Z \otimes X^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_x_all_except_z_at``.
        """
        return self().get_op("pauli_exp_x_all_except_z_at")

    def pauli_exp_x_all_except_z_at(self, k: int) -> ExtOp:
        r"""Apply the Pauli exponential with Z at ``i`` and X elsewhere.

        .. math::

            \exp(-i \theta (
                X^{\otimes i} \otimes Z \otimes X^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_x_all_except_z_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # pauli_exp_z_all_except_x_at

    @functools.cached_property
    def pauli_exp_z_all_except_x_at_def(self) -> OpDef:
        r"""Apply the Pauli exponential with X at ``i`` and Z elsewhere.

        .. math::

            \exp(-i \theta (
                Z^{\otimes i} \otimes X \otimes Z^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        This is the generic operation definition. For the instantiated
        operation, see ``pauli_exp_z_all_except_x_at``.
        """
        return self().get_op("pauli_exp_z_all_except_x_at")

    def pauli_exp_z_all_except_x_at(self, k: int) -> ExtOp:
        r"""Apply the Pauli exponential with X at ``i`` and Z elsewhere.

        .. math::

            \exp(-i \theta (
                Z^{\otimes i} \otimes X \otimes Z^{\otimes(k-i-1)}
            ) / 2)

        The operation's angle :math:`\theta` is in radians and :math:`k`
        is the number of logical qubits in the block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.pauli_exp_z_all_except_x_at_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # h_all

    @functools.cached_property
    def h_all_def(self) -> OpDef:
        """Apply an H gate to all qubits.

        This is the generic operation definition. For the instantiated operation, see
        `h_all`."""
        return self().get_op("h_all")

    def h_all(self, k: int) -> ExtOp:
        """Apply an H gate to all qubits.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.h_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type], [block_type]),
        )

    # xx_phase_intrablock

    @functools.cached_property
    def xx_phase_intrablock_def(self) -> OpDef:
        """Apply an XXPhase gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `xx_phase_intrablock`."""
        return self().get_op("xx_phase_intrablock")

    def xx_phase_intrablock(self, k: int) -> ExtOp:
        """Apply an XXPhase gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.xx_phase_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # yy_phase_intrablock

    @functools.cached_property
    def yy_phase_intrablock_def(self) -> OpDef:
        """Apply a YYPhase gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `yy_phase_intrablock`."""
        return self().get_op("yy_phase_intrablock")

    def yy_phase_intrablock(self, k: int) -> ExtOp:
        """Apply a YYPhase gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.yy_phase_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # zz_phase_intrablock

    @functools.cached_property
    def zz_phase_intrablock_def(self) -> OpDef:
        """Apply a ZZPhase gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `zz_phase_intrablock`."""
        return self().get_op("zz_phase_intrablock")

    def zz_phase_intrablock(self, k: int) -> ExtOp:
        """Apply a ZZPhase gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.zz_phase_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T, _IDX_T, FLOAT_T], [block_type]
            ),
        )

    # cx_intrablock

    @functools.cached_property
    def cx_intrablock_def(self) -> OpDef:
        """Apply a CX gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `cx_intrablock`."""
        return self().get_op("cx_intrablock")

    def cx_intrablock(self, k: int) -> ExtOp:
        """Apply a CX gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.cx_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T, _IDX_T], [block_type]),
        )

    # swap_intrablock

    @functools.cached_property
    def swap_intrablock_def(self) -> OpDef:
        """Apply a SWAP gate to two logical qubits within a block.

        This is the generic operation definition. For the instantiated operation, see
        `swap_intrablock`."""
        return self().get_op("swap_intrablock")

    def swap_intrablock(self, k: int) -> ExtOp:
        """Apply a SWAP gate to two logical qubits within a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.swap_intrablock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type, _IDX_T, _IDX_T], [block_type]),
        )

    # xx_phase_interblock

    @functools.cached_property
    def xx_phase_interblock_def(self) -> OpDef:
        """Apply an XXPhase gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        This is the generic operation definition. For the instantiated operation, see
        `xx_phase_interblock`."""
        return self().get_op("xx_phase_interblock")

    def xx_phase_interblock(self, k: int) -> ExtOp:
        """Apply an XXPhase gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        Args:
            k: The number of logical qubits encoded in the blocks.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.xx_phase_interblock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, block_type, _IDX_T, _IDX_T, FLOAT_T],
                [block_type, block_type],
            ),
        )

    # yy_phase_interblock

    @functools.cached_property
    def yy_phase_interblock_def(self) -> OpDef:
        """Apply a YYPhase gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        This is the generic operation definition. For the instantiated operation, see
        `yy_phase_interblock`."""
        return self().get_op("yy_phase_interblock")

    def yy_phase_interblock(self, k: int) -> ExtOp:
        """Apply a YYPhase gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        Args:
            k: The number of logical qubits encoded in the blocks.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.yy_phase_interblock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, block_type, _IDX_T, _IDX_T, FLOAT_T],
                [block_type, block_type],
            ),
        )

    # zz_phase_interblock

    @functools.cached_property
    def zz_phase_interblock_def(self) -> OpDef:
        """Apply a ZZPhase gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        This is the generic operation definition. For the instantiated operation, see
        `zz_phase_interblock`."""
        return self().get_op("zz_phase_interblock")

    def zz_phase_interblock(self, k: int) -> ExtOp:
        """Apply a ZZPhase gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        Args:
            k: The number of logical qubits encoded in the blocks.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.zz_phase_interblock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, block_type, _IDX_T, _IDX_T, FLOAT_T],
                [block_type, block_type],
            ),
        )

    # cx_interblock

    @functools.cached_property
    def cx_interblock_def(self) -> OpDef:
        """Apply a CX gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        This is the generic operation definition. For the instantiated operation, see
        `cx_interblock`."""
        return self().get_op("cx_interblock")

    def cx_interblock(self, k: int) -> ExtOp:
        """Apply a CX gate to one logical qubit in each of two different blocks.

        The blocks must have the same size. The qubit indices are runtime inputs.

        Args:
            k: The number of logical qubits encoded in the blocks.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.cx_interblock_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, block_type, _IDX_T, _IDX_T], [block_type, block_type]
            ),
        )

    # cx_all

    @functools.cached_property
    def cx_all_def(self) -> OpDef:
        """Apply CX gates to all corresponding pairs of logical qubits in two blocks.

        The blocks must have the same size. For every index, the qubit in the first
        block controls a CX targeting the qubit with that index in the second block.

        This is the generic operation definition. For the instantiated operation, see
        `cx_all`."""
        return self().get_op("cx_all")

    def cx_all(self, k: int) -> ExtOp:
        """Apply CX gates to all corresponding pairs of logical qubits in two blocks.

        The blocks must have the same size. For every index, the qubit in the first
        block controls a CX targeting the qubit with that index in the second block.

        Args:
            k: The number of logical qubits encoded in the blocks.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.cx_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, block_type], [block_type, block_type]
            ),
        )

    # alloc_zero

    @functools.cached_property
    def alloc_zero_def(self) -> OpDef:
        """Allocate a block in the all-zero state.

        This is the generic operation definition. For the instantiated operation, see
        `alloc_zero`."""
        return self().get_op("alloc_zero")

    def alloc_zero(self, k: int) -> ExtOp:
        """Allocate a block in the all-zero state.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.alloc_zero_def.instantiate(
            args=[BoundedNatArg(k)], concrete_signature=FunctionType([], [block_type])
        )

    # try_alloc_zero

    @functools.cached_property
    def try_alloc_zero_def(self) -> OpDef:
        """Allocate a `PreBlock` in the all-zero state.

        This is the generic operation definition. For the instantiated operation, see
        `alloc_zero`."""
        return self().get_op("try_alloc_zero")

    def try_alloc_zero(self, k: int) -> ExtOp:
        """Allocate a `PreBlock` in the all-zero state.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        preblock_type = _ICEBERG_TYPES.iceberg_pre_block(k)
        return self.try_alloc_zero_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([], [preblock_type]),
        )

    # check_pre_block

    @functools.cached_property
    def check_pre_block_def(self) -> OpDef:
        """Check if a `PreBlock` is in a valid logical state.

        This is the generic operation definition. For the instantiated operation, see
        `check`."""
        return self().get_op("check_pre_block")

    def check_pre_block(self, k: int) -> ExtOp:
        """Check if a `PreBlock` is in a valid logical state.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        preblock_type = _ICEBERG_TYPES.iceberg_pre_block(k)
        return self.check_pre_block_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([preblock_type], [Option(block_type)]),
        )

    # free

    @functools.cached_property
    def free_def(self) -> OpDef:
        """Free a block.

        This is the generic operation definition. For the instantiated operation, see
        `free`."""
        return self().get_op("free")

    def free(self, k: int) -> ExtOp:
        """Free a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.free_def.instantiate(
            args=[BoundedNatArg(k)], concrete_signature=FunctionType([block_type], [])
        )

    # measure_syndrome

    @functools.cached_property
    def measure_syndrome_def(self) -> OpDef:
        """Perform a syndrome measurement, producing (X,Z) error indicators.

        This is the generic operation definition. For the instantiated operation, see
        `measure_syndrome`."""
        return self().get_op("measure_syndrome")

    def measure_syndrome(self, k: int) -> ExtOp:
        """Perform a syndrome measurement, producing (X,Z) error indicators.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.measure_syndrome_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type], [block_type, _MEAS_T, _MEAS_T]
            ),
        )

    # measure_all

    @functools.cached_property
    def measure_all_def(self) -> OpDef:
        """Destructively measure all qubits in the Z basis.

        This is the generic operation definition. For the instantiated operation, see
        `measure_all`."""
        return self().get_op("measure_all")

    def measure_all(self, k: int) -> ExtOp:
        """Destructively measure all qubits in the Z basis.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        from guppyft.extensions import std_types

        block_type = _ICEBERG_TYPES.iceberg_block(k)
        lmeas_type = std_types.logical_measurement(k)
        return self.measure_all_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType([block_type], [lmeas_type]),
        )

    # try_measure_one_x

    @functools.cached_property
    def try_measure_one_x_def(self) -> OpDef:
        """Non-destructively measure one qubit in the X basis.

        This operation is fallible and produces a future optional bool. A "none"
        value indicates a probable single-qubit error; QED may then be used to
        detect whether this was just a measurement error or whether it affected
        the data qubits.

        This is the generic operation definition. For the instantiated operation, see
        `try_measure_one_x`."""
        return self().get_op("try_measure_one_x")

    def try_measure_one_x(self, k: int) -> ExtOp:
        """Non-destructively measure one qubit in the X basis.

        This operation is fallible and produces a future optional bool. A "none"
        value indicates a probable single-qubit error; QED may then be used to
        detect whether this was just a measurement error or whether it affected
        the data qubits.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.try_measure_one_x_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T], [Option(_MEAS_T), block_type]
            ),
        )

    # try_measure_one_z

    @functools.cached_property
    def try_measure_one_z_def(self) -> OpDef:
        """Non-destructively measure one qubit in the Z basis.

        This operation is fallible and produces a future optional bool. A "none"
        value indicates a probable single-qubit error; QED may then be used to
        detect whether this was just a measurement error or whether it affected
        the data qubits.

        This is the generic operation definition. For the instantiated operation, see
        `try_measure_one_z`."""
        return self().get_op("try_measure_one_z")

    def try_measure_one_z(self, k: int) -> ExtOp:
        """Non-destructively measure one qubit in the Z basis.

        This operation is fallible and produces a future optional bool. A "none"
        value indicates a probable single-qubit error; QED may then be used to
        detect whether this was just a measurement error or whether it affected
        the data qubits.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.try_measure_one_z_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T], [Option(_MEAS_T), block_type]
            ),
        )

    @functools.cached_property
    def measure_one_z_def(self) -> OpDef:
        """Destructively measure one qubit in the Z basis."""
        return self().get_op("measure_one_z")

    def measure_one_z(self, k: int) -> ExtOp:
        """Destructively measure one qubit in the Z basis.
        
        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        return self.measure_one_z_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type, _IDX_T], [_MEAS_T, block_type]
            ),
        )

    # alloc_dynq

    @functools.cached_property
    def alloc_dynq_def(self) -> OpDef:
        """Allocate a dynamic logical qubit in the zero state.

        This is the generic operation definition. For the instantiated operation, see
        `alloc_dynq`."""
        return self().get_op("alloc_dynq")

    @functools.cached_property
    def alloc_dynq(self) -> ExtOp:
        """Allocate a dynamic logical qubit in the zero state."""
        return self.alloc_dynq_def.instantiate([])

    # try_alloc_dynq

    @functools.cached_property
    def try_alloc_dynq_def(self) -> OpDef:
        """Try to allocate a dynamic logical qubit in the zero state.

        This is the generic operation definition. For the instantiated operation, see
        `try_alloc_dynq`."""
        return self().get_op("try_alloc_dynq")

    @functools.cached_property
    def try_alloc_dynq(self) -> ExtOp:
        """Try to allocate a dynamic logical qubit in the zero state."""
        return self.try_alloc_dynq_def.instantiate([])

    # free_dynq

    @functools.cached_property
    def free_dynq_def(self) -> OpDef:
        """Discard a dynamic logical qubit.

        This is the generic operation definition. For the instantiated operation, see
        `free_dynq`."""
        return self().get_op("free_dynq")

    @functools.cached_property
    def free_dynq(self) -> ExtOp:
        """Discard a dynamic logical qubit."""
        return self.free_dynq_def.instantiate([])

    # x_dynq

    @functools.cached_property
    def x_dynq_def(self) -> OpDef:
        """X gate on a dynamic logical qubit.

        This is the generic operation definition. For the instantiated operation, see
        `x_dynq`."""
        return self().get_op("x_dynq")

    @functools.cached_property
    def x_dynq(self) -> ExtOp:
        """X gate on a dynamic logical qubit."""
        return self.x_dynq_def.instantiate([])

    # y_dynq

    @functools.cached_property
    def y_dynq_def(self) -> OpDef:
        """Y gate on a dynamic logical qubit.

        This is the generic operation definition. For the instantiated operation, see
        `y_dynq`."""
        return self().get_op("y_dynq")

    @functools.cached_property
    def y_dynq(self) -> ExtOp:
        """Y gate on a dynamic logical qubit."""
        return self.y_dynq_def.instantiate([])

    # z_dynq

    @functools.cached_property
    def z_dynq_def(self) -> OpDef:
        """Z gate on a dynamic logical qubit.

        This is the generic operation definition. For the instantiated operation, see
        `z_dynq`."""
        return self().get_op("z_dynq")

    @functools.cached_property
    def z_dynq(self) -> ExtOp:
        """Z gate on a dynamic logical qubit."""
        return self.z_dynq_def.instantiate([])

    # rx_dynq

    @functools.cached_property
    def rx_dynq_def(self) -> OpDef:
        """Rx gate on a dynamic logical qubit.

        This is the generic operation definition. For the instantiated operation, see
        `rx_dynq`."""
        return self().get_op("rx_dynq")

    @functools.cached_property
    def rx_dynq(self) -> ExtOp:
        """Rx gate on a dynamic logical qubit."""
        return self.rx_dynq_def.instantiate([])

    # rz_dynq

    @functools.cached_property
    def rz_dynq_def(self) -> OpDef:
        """Rz gate on a dynamic logical qubit.

        This is the generic operation definition. For the instantiated operation, see
        `rz_dynq`."""
        return self().get_op("rz_dynq")

    @functools.cached_property
    def rz_dynq(self) -> ExtOp:
        """Rz gate on a dynamic logical qubit."""
        return self.rz_dynq_def.instantiate([])

    # xx_phase_dynq

    @functools.cached_property
    def xx_phase_dynq_def(self) -> OpDef:
        """XXPhase gate on two dynamic logical qubits.

        This is the generic operation definition. For the instantiated operation, see
        `xx_phase_dynq`."""
        return self().get_op("xx_phase_dynq")

    @functools.cached_property
    def xx_phase_dynq(self) -> ExtOp:
        """XXPhase gate on two dynamic logical qubits."""
        return self.xx_phase_dynq_def.instantiate([])

    # yy_phase_dynq

    @functools.cached_property
    def yy_phase_dynq_def(self) -> OpDef:
        """YYPhase gate on two dynamic logical qubits.

        This is the generic operation definition. For the instantiated operation, see
        `yy_phase_dynq`."""
        return self().get_op("yy_phase_dynq")

    @functools.cached_property
    def yy_phase_dynq(self) -> ExtOp:
        """YYPhase gate on two dynamic logical qubits."""
        return self.yy_phase_dynq_def.instantiate([])

    # zz_phase_dynq

    @functools.cached_property
    def zz_phase_dynq_def(self) -> OpDef:
        """ZZPhase gate on two dynamic logical qubits.

        This is the generic operation definition. For the instantiated operation, see
        `zz_phase_dynq`."""
        return self().get_op("zz_phase_dynq")

    @functools.cached_property
    def zz_phase_dynq(self) -> ExtOp:
        """ZZPhase gate on two dynamic logical qubits."""
        return self.zz_phase_dynq_def.instantiate([])

    # cx_dynq

    @functools.cached_property
    def cx_dynq_def(self) -> OpDef:
        """CX gate on two dynamic logical qubits.

        This is the generic operation definition. For the instantiated operation, see
        `cx_dynq`."""
        return self().get_op("cx_dynq")

    @functools.cached_property
    def cx_dynq(self) -> ExtOp:
        """CX gate on two dynamic logical qubits."""
        return self.cx_dynq_def.instantiate([])

    # try_measure_x_dynq

    @functools.cached_property
    def try_measure_x_dynq_def(self) -> OpDef:
        """Fallible non-destructive measurement of a dynamic logical qubit in the X
        basis.

        This is the generic operation definition. For the instantiated operation, see
        `try_measure_x_dynq`."""
        return self().get_op("try_measure_x_dynq")

    @functools.cached_property
    def try_measure_x_dynq(self) -> ExtOp:
        """Fallible non-destructive measurement of a dynamic logical qubit in the X
        basis."""
        return self.try_measure_x_dynq_def.instantiate([])

    # try_measure_z_dynq

    @functools.cached_property
    def try_measure_z_dynq_def(self) -> OpDef:
        """Fallible non-destructive measurement of a dynamic logical qubit in the Z
        basis.

        This is the generic operation definition. For the instantiated operation, see
        `try_measure_z_dynq`."""
        return self().get_op("try_measure_z_dynq")

    @functools.cached_property
    def try_measure_z_dynq(self) -> ExtOp:
        """Fallible non-destructive measurement of a dynamic logical qubit in the Z
        basis."""
        return self.try_measure_z_dynq_def.instantiate([])

    @functools.cached_property
    def measure_z_dynq_def(self) -> OpDef:
        """Consume a dynamic logical qubit and request a Z measurement."""
        return self().get_op("measure_z_dynq")

    @functools.cached_property
    def measure_z_dynq(self) -> ExtOp:
        """Consume a dynamic logical qubit and request a Z measurement."""
        return self.measure_z_dynq_def.instantiate([])

    # take

    @functools.cached_property
    def take_def(self) -> OpDef:
        """Extraction of a dynamic logical qubit from a borrowed block.

        This is the generic operation definition. For the instantiated operation, see
        `take`."""
        return self().get_op("take")

    def take(self, k: int) -> ExtOp:
        """Extraction of a dynamic logical qubit from a borrowed block.

        Args:
            k: The number of logical qubits encoded in the borrowed block.
        """
        bblock_type = _ICEBERG_TYPES.iceberg_borrowed_block(k)
        return self.take_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [bblock_type, _IDX_T],
                [_DYNQ_T, bblock_type],
            ),
        )

    # borrow

    @functools.cached_property
    def borrow_def(self) -> OpDef:
        """Convert a block to a borrowed block.

        This is the generic operation definition. For the instantiated operation, see
        `borrow`."""
        return self().get_op("borrow")

    def borrow(self, k: int) -> ExtOp:
        """Convert a block to a borrowed block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        bblock_type = _ICEBERG_TYPES.iceberg_borrowed_block(k)
        return self.borrow_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [block_type],
                [bblock_type],
            ),
        )

    # restore

    @functools.cached_property
    def restore_def(self) -> OpDef:
        """Convert a complete borrowed block to a block.

        This is the generic operation definition. For the instantiated operation, see
        `restore`."""
        return self().get_op("restore")

    def restore(self, k: int) -> ExtOp:
        """Convert a complete borrowed block to a block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        block_type = _ICEBERG_TYPES.iceberg_block(k)
        bblock_type = _ICEBERG_TYPES.iceberg_borrowed_block(k)
        return self.restore_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [bblock_type],
                [block_type],
            ),
        )

    # put

    @functools.cached_property
    def put_def(self) -> OpDef:
        """Return a dynamic logical qubit to its originating block.

        This is the generic operation definition. For the instantiated operation, see
        `put`."""
        return self().get_op("put")

    def put(self, k: int) -> ExtOp:
        """Return a dynamic logical qubit to its originating block.

        Args:
            k: The number of logical qubits encoded in the block.
        """
        bblock_type = _ICEBERG_TYPES.iceberg_borrowed_block(k)
        return self.put_def.instantiate(
            args=[BoundedNatArg(k)],
            concrete_signature=FunctionType(
                [bblock_type, _DYNQ_T],
                [bblock_type],
            ),
        )
