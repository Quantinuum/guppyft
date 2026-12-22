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
from hugr.std import _std_extensions
from tket.extensions import measurement

from guppyft.encode import ReplacementCompiler, TyReplacement
from guppyft.extensions import self_dual_k1_types


def test_explicit_ty_replacement() -> None:
    module = Module()
    inputs = [tys.Qubit, measurement.measurement_t]
    identity = module.define_function("identity", inputs, inputs)
    identity.set_outputs(*identity.inputs())
    module.hugr.entrypoint = identity.parent_node
    pkg = module.hugr.to_package()
    block = self_dual_k1_types.block(19, 5)
    readout = tys.Tuple(measurement.measurement_t, tys.Bool)
    replacements = (
        TyReplacement(tys.Qubit, block),
        TyReplacement(measurement.measurement_t, readout),
    )

    compiler = ReplacementCompiler(
        op_replacements={}, explicit_ty_replacements=replacements
    )
    [compiled] = compiler.compile(pkg).modules
    entrypoint = compiled.entrypoint_op()
    assert isinstance(entrypoint, FuncDefn)
    assert entrypoint.inputs == entrypoint.outputs == [block, readout]

    compiler = ReplacementCompiler(
        op_replacements={},
        ty_replacements={("prelude", "qubit"): ("prelude", "qubit")},
        explicit_ty_replacements=replacements,
    )
    with pytest.raises(ValueError, match="Type replacement mismatch"):
        compiler.compile(pkg)

    compiler = ReplacementCompiler(
        op_replacements={},
        ty_replacements={("prelude", "qubit"): ("prelude", "missing")},
        explicit_ty_replacements=replacements,
    )
    with pytest.raises(ValueError, match=r"Could not resolve.*prelude\.missing"):
        compiler.compile(pkg)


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
