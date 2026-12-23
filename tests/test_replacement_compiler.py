from typing import Any, no_type_check

import pytest
from guppylang import guppy
from guppylang.defs import GuppyFunctionDefinition
from guppylang.emulator import EmulatorBuilder
from guppylang.std.angles import angle
from guppylang.std.platform import output
from guppylang.std.quantum import h, measure, qubit, rz
from hugr import Hugr, tys
from hugr.build import Module
from hugr.ops import FuncDefn
from hugr.package import Package
from hugr.std import _std_extensions
from tket.extensions import measurement

from guppyft.encode import ExplicitTyReplacement, ReplacementCompiler
from guppyft.extensions import self_dual_k1_types


def _identity(inputs: list[tys.Type]) -> Package:
    module = Module()
    identity = module.define_function("identity", inputs, inputs)
    identity.set_outputs(*identity.inputs())
    module.hugr.entrypoint = identity.parent_node
    return module.hugr.to_package()


def test_explicit_ty_replacement() -> None:
    pkg = _identity([tys.Qubit, measurement.measurement_t])
    block = self_dual_k1_types.block(19, 5)
    readout = tys.Tuple(measurement.measurement_t, tys.Bool)
    replacements = (
        ExplicitTyReplacement(tys.Qubit, block),
        ExplicitTyReplacement(measurement.measurement_t, readout),
    )

    compiler = ReplacementCompiler(
        op_replacements={}, explicit_ty_replacements=replacements
    )
    [compiled] = compiler.compile(pkg).modules
    entrypoint = compiled.entrypoint_op()
    assert isinstance(entrypoint, FuncDefn)
    assert entrypoint.inputs == entrypoint.outputs == [block, readout]


@pytest.mark.parametrize(
    ("named_target", "explicit_target"),
    [("qubit", tys.Qubit), ("qubit", tys.Bool), ("missing", tys.Bool)],
)
def test_duplicate_named_and_explicit_source(
    named_target: str, explicit_target: tys.Type
) -> None:
    compiler = ReplacementCompiler(
        op_replacements={},
        ty_replacements={("prelude", "qubit"): ("prelude", named_target)},
        explicit_ty_replacements=[ExplicitTyReplacement(tys.Qubit, explicit_target)],
    )
    with pytest.raises(ValueError, match="both a named and an explicit replacement"):
        compiler.compile(_identity([tys.Qubit]))


@pytest.mark.parametrize("second_target", [tys.Bool, measurement.measurement_t])
def test_duplicate_explicit_source(second_target: tys.Type) -> None:
    compiler = ReplacementCompiler(
        op_replacements={},
        explicit_ty_replacements=[
            ExplicitTyReplacement(tys.Qubit, tys.Bool),
            ExplicitTyReplacement(tys.Qubit, second_target),
        ],
    )
    with pytest.raises(ValueError, match="Duplicate explicit type replacement"):
        compiler.compile(_identity([tys.Qubit]))


def test_explicit_replacement_matches_type_arguments() -> None:
    source = self_dual_k1_types.block(19, 5)
    other = self_dual_k1_types.block(7, 3)
    compiler = ReplacementCompiler(
        op_replacements={},
        explicit_ty_replacements=[ExplicitTyReplacement(source, tys.Qubit)],
    )
    [compiled] = compiler.compile(_identity([source, other])).modules
    entrypoint = compiled.entrypoint_op()
    assert isinstance(entrypoint, FuncDefn)
    assert entrypoint.inputs == entrypoint.outputs == [tys.Qubit, other]


def test_named_replacement_recurses_into_explicit_replacement() -> None:
    measurement_ty = measurement.measurement_t
    readout = tys.Tuple(measurement_ty, tys.Bool)
    compiler = ReplacementCompiler(
        op_replacements={},
        ty_replacements={("prelude", "qubit"): ("tket.measurement", "Measurement")},
        explicit_ty_replacements=[ExplicitTyReplacement(measurement_ty, readout)],
    )
    [compiled] = compiler.compile(_identity([tys.Qubit, measurement_ty])).modules
    entrypoint = compiled.entrypoint_op()
    assert isinstance(entrypoint, FuncDefn)
    assert entrypoint.inputs == entrypoint.outputs == [readout, readout]


def _wrap_func(func: GuppyFunctionDefinition[[qubit], None]) -> Hugr[Any]:
    """Wrap the given function via a proxy."""
    fn_hugr = func.compile_function().modules[0]
    func_node = fn_hugr.entrypoint
    func_op = fn_hugr.entrypoint_op()

    wrapper = Module(fn_hugr).define_function(
        f"{func_op.f_name}_wrapper", func_op.inputs
    )

    call_node = wrapper.call(func_node, *wrapper.inputs())
    wrapper.set_outputs(*call_node.outputs())
    fn_hugr.entrypoint = wrapper.parent_node

    return fn_hugr


def test_replace_with_wrapped() -> None:
    @guppy
    def _h(q: qubit) -> None:
        h(q)

    compiler = ReplacementCompiler(
        op_replacements={},
        compound_op_replacements={("tket.quantum", "H"): _wrap_func(_h)},
        extensions=_std_extensions(),
    )

    @guppy
    def main() -> None:
        q = qubit()
        h(q)
        output("q", measure(q).read())

    pkg = main.with_minimal_opt().compile()
    compiler.compile(pkg)  # Smoke test


@pytest.mark.parametrize(
    "adapt_rotation_inputs", [False, True], ids=["disabled", "enabled"]
)
def test_replace_rotation_with_angle_function(adapt_rotation_inputs: bool) -> None:
    @guppy
    def replacement(q: qubit, phase: angle) -> None:
        output("phase", phase.halfturns)
        rz(q, phase)

    @guppy
    @no_type_check
    def main() -> None:
        q = qubit()
        rz(q, angle(0.13))
        rz(q, angle(-0.31))
        q.discard()

    replacement_pkg = replacement.compile_function()
    replacement_before = replacement_pkg.to_str()
    compiler = ReplacementCompiler(
        op_replacements={},
        compound_op_replacements={("tket.quantum", "Rz"): replacement_pkg},
        extensions=_std_extensions(),
        adapt_rotation_inputs=adapt_rotation_inputs,
    )
    pkg = main.with_minimal_opt().compile()
    before = pkg.to_str()
    if not adapt_rotation_inputs:
        with pytest.raises(ValueError, match="does not have the expected signature"):
            compiler.compile(pkg)
        assert pkg.to_str() == before
        assert replacement_pkg.to_str() == replacement_before
        return
    result = compiler.compile(pkg)
    assert pkg.to_str() == before
    assert replacement_pkg.to_str() == replacement_before
    results = EmulatorBuilder().build(result, n_qubits=1).run().collated_shots()
    assert results == [{"phase": [0.13, -0.31]}]
