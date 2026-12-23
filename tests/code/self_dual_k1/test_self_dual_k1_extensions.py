"""Tests for the self-dual CSS code HUGR extensions."""

import pytest
from hugr.build.dfg import Dfg
from hugr.cli import validate
from hugr.tys import BoundedNatArg, FunctionType, TypeBound
from tket.extensions import rotation

from guppyft.extensions import self_dual_k1_ops, self_dual_k1_types, std_types


def test_exported_extensions() -> None:
    types = self_dual_k1_types()
    assert types.name == "guppyft.self_dual_k1.types"
    assert set(types.types) == {"block", "syndrome"}
    assert not types.operations
    assert self_dual_k1_types.block_def == types.get_type("block")
    assert self_dual_k1_types.block(19, 5).type_def == self_dual_k1_types.block_def
    assert self_dual_k1_types.syndrome_def == types.get_type("syndrome")
    assert self_dual_k1_types.syndrome(18).type_def == self_dual_k1_types.syndrome_def
    ops = self_dual_k1_ops()
    assert ops.name == "guppyft.self_dual_k1.ops"
    assert len(ops.operations) == 17
    assert not ops.types


@pytest.mark.parametrize("name", sorted(self_dual_k1_ops().operations))
def test_op_instantiations(name: str) -> None:
    definition = getattr(self_dual_k1_ops, f"{name}_def")
    assert definition == self_dual_k1_ops().get_op(name)
    op = getattr(self_dual_k1_ops, name)(19, 5)
    assert op.op_def() == definition
    args = [BoundedNatArg(19), BoundedNatArg(5)]
    if name in {"measure_syndrome", "decode_syndrome"}:
        args.append(BoundedNatArg(18))
    assert op.args == args


@pytest.mark.parametrize(("n", "d"), [(7, 3), (19, 5)])
def test_self_dual_k1_logical_circuit(n: int, d: int) -> None:
    block = self_dual_k1_types.block(n, d)
    args = [BoundedNatArg(n), BoundedNatArg(d)]
    assert block.args == args
    assert block.type_bound() == TypeBound.Linear

    dfg = Dfg(rotation.rotation)
    [angle] = dfg.inputs()
    control = dfg.add_op(self_dual_k1_ops.prep_zero(n, d))
    target = dfg.add_op(self_dual_k1_ops.prep_zero(n, d))
    for gate in (
        self_dual_k1_ops.x,
        self_dual_k1_ops.y,
        self_dual_k1_ops.z,
        self_dual_k1_ops.h,
        self_dual_k1_ops.s,
        self_dual_k1_ops.sdg,
    ):
        control = dfg.add_op(gate(n, d), control)
    rz = self_dual_k1_ops.rz(n, d)
    assert rz.outer_signature() == FunctionType([block, rotation.rotation], [block])
    control = dfg.add_op(rz, control, angle)
    cx = self_dual_k1_ops.cx(n, d)
    assert cx.args == args
    control, target = dfg.add_op(cx, control, target)
    control, target = dfg.add_op(self_dual_k1_ops.cz(n, d), control, target)
    measure_syn = self_dual_k1_ops.measure_syndrome(n, d)
    decode_syn = self_dual_k1_ops.decode_syndrome(n, d)
    syn_type = self_dual_k1_types.syndrome(n - 1)
    assert syn_type.args == [BoundedNatArg(n - 1)]
    assert syn_type.type_bound() == TypeBound.Copyable
    assert measure_syn.outer_signature() == FunctionType([block], [block, syn_type])
    assert decode_syn.outer_signature() == FunctionType([block, syn_type], [block])
    target, syndrome = dfg.add_op(measure_syn, target)
    target = dfg.add_op(decode_syn, target, syndrome)
    for inject in (self_dual_k1_ops.inject_t, self_dual_k1_ops.inject_tdg):
        magic = dfg.add_op(self_dual_k1_ops.prep_tplus(n, d))
        op = inject(n, d)
        assert op.outer_signature() == FunctionType([block, block], [block])
        target = dfg.add_op(op, target, magic)
    dfg.add_op(self_dual_k1_ops.free(n, d), control)
    measure = self_dual_k1_ops.measure_z(n, d)
    assert measure.outer_signature() == FunctionType(
        [block], [std_types.logical_measurement(1)]
    )
    dfg.set_outputs(dfg.add_op(measure, target))
    validate(dfg.hugr.to_bytes())


def test_copy_and_discard_syndrome() -> None:
    syndrome = self_dual_k1_types.syndrome(18)
    dfg = Dfg(syndrome, syndrome)
    first, _ = dfg.inputs()
    dfg.set_outputs(first, first)
    validate(dfg.hugr.to_bytes())


def test_block_type_distinguishes_both_parameters() -> None:
    assert self_dual_k1_types.block(19, 5) != self_dual_k1_types.block(17, 5)
    assert self_dual_k1_types.block(19, 5) != self_dual_k1_types.block(19, 3)
