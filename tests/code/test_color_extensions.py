"""Tests for the color code HUGR extensions."""

import pytest
from hugr.build.dfg import Dfg
from hugr.cli import validate
from hugr.tys import BoundedNatArg, FunctionType, TypeBound
from tket.extensions import rotation

from guppyft.extensions import color_ops, color_types, std_types


def test_exported_extensions() -> None:
    types = color_types()
    assert set(types.types) == {"block", "syndrome"}
    assert not types.operations
    assert color_types.color_block_def == types.get_type("block")
    assert color_types.color_block(19, 5).type_def == color_types.color_block_def
    assert color_types.color_syndrome_def == types.get_type("syndrome")
    assert color_types.color_syndrome(19, 5).type_def == color_types.color_syndrome_def
    ops = color_ops()
    assert len(ops.operations) == 17
    assert not ops.types


@pytest.mark.parametrize("name", sorted(color_ops().operations))
def test_op_instantiations(name: str) -> None:
    definition = getattr(color_ops, f"{name}_def")
    assert definition == color_ops().get_op(name)
    op = getattr(color_ops, name)(19, 5)
    assert op.op_def() == definition
    assert op.args == [BoundedNatArg(19), BoundedNatArg(5)]


@pytest.mark.parametrize(("n", "d"), [(7, 3), (19, 5)])
def test_color_logical_circuit(n: int, d: int) -> None:
    block = color_types.color_block(n, d)
    args = [BoundedNatArg(n), BoundedNatArg(d)]
    assert block.args == args
    assert block.type_bound() == TypeBound.Linear

    dfg = Dfg(rotation.rotation)
    [angle] = dfg.inputs()
    control = dfg.add_op(color_ops.prep_zero(n, d))
    target = dfg.add_op(color_ops.prep_zero(n, d))
    for gate in (
        color_ops.x,
        color_ops.y,
        color_ops.z,
        color_ops.h,
        color_ops.s,
        color_ops.sdg,
    ):
        control = dfg.add_op(gate(n, d), control)
    rz = color_ops.rz(n, d)
    assert rz.outer_signature() == FunctionType([block, rotation.rotation], [block])
    control = dfg.add_op(rz, control, angle)
    cx = color_ops.cx(n, d)
    assert cx.args == args
    control, target = dfg.add_op(cx, control, target)
    control, target = dfg.add_op(color_ops.cz(n, d), control, target)
    measure_syn = color_ops.measure_syndrome(n, d)
    decode_syn = color_ops.decode_syndrome(n, d)
    syn_type = color_types.color_syndrome(n, d)
    assert syn_type.args == args
    assert syn_type.type_bound() == TypeBound.Copyable
    assert measure_syn.outer_signature() == FunctionType([block], [block, syn_type])
    assert decode_syn.outer_signature() == FunctionType([block, syn_type], [block])
    target, syndrome = dfg.add_op(measure_syn, target)
    target = dfg.add_op(decode_syn, target, syndrome)
    for inject in (color_ops.inject_t, color_ops.inject_tdg):
        magic = dfg.add_op(color_ops.prep_tplus(n, d))
        op = inject(n, d)
        assert op.outer_signature() == FunctionType([block, block], [block])
        target = dfg.add_op(op, target, magic)
    dfg.add_op(color_ops.free(n, d), control)
    measure = color_ops.measure_z(n, d)
    assert measure.outer_signature() == FunctionType(
        [block], [std_types.logical_measurement(1)]
    )
    dfg.set_outputs(dfg.add_op(measure, target))
    validate(dfg.hugr.to_bytes())


def test_copy_and_discard_syndrome() -> None:
    syndrome = color_types.color_syndrome(19, 5)
    dfg = Dfg(syndrome, syndrome)
    first, _ = dfg.inputs()
    dfg.set_outputs(first, first)
    validate(dfg.hugr.to_bytes())


def test_block_type_distinguishes_both_parameters() -> None:
    assert color_types.color_block(19, 5) != color_types.color_block(17, 5)
    assert color_types.color_block(19, 5) != color_types.color_block(19, 3)
