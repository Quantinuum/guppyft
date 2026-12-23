from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar, Protocol

from guppylang.defs import GuppyFunctionDefinition
from hugr import Hugr
from hugr.ext import ExtensionRegistry
from hugr.ops import ExtOp
from hugr.package import Package

from guppyft._bindings import _run_replacement_compiler
from guppyft._util import extension_registry_to_json
from guppyft.encode._util import to_rs_hugr

from ._ty_replacement import ExplicitTyReplacement, encode_ty_replacements


class UncompilableError(Exception):
    pass


class LogicalCompiler(Protocol):
    def __call__(self, pkg: Package) -> Package:
        return self.compile(pkg)

    def compile(self, pkg: Package) -> Package: ...

    def may_compile(self, pkg: Package) -> bool:
        """Refer to `self.check_may_compile` for details."""
        return self.check_may_compile(pkg) is None

    def check_may_compile(self, pkg: Package) -> UncompilableError | None:
        """Check whether any issues can be detected that would arise when trying to
        compile the given package, e.g. the package containing unsupported gates.

        Note that this function returning without error is not a guarantee that a
        subsequent call to `encode` will succeed."""


@dataclass(frozen=True)
class ReplacementCompiler(LogicalCompiler):
    """A composable pass that replaces extension ops in a `Hugr` according to the given
    mappings.

    See `guppyft._bindings._run_replacement_compiler` for semantic details.
    """

    unsupported_extensions: ClassVar[frozenset[str]] = frozenset(["tket.debug"])

    op_replacements: dict[tuple[str, str], tuple[str, str, list[int | str]]]
    """Maps each source `(extension_name, op_name)` pair (taking no type args)
    to a target `(extension_name, op_name, args)` triple, where `args` is the
    list of type args (integers or strings) used to instantiate the target
    op."""
    compound_op_replacements: dict[
        tuple[str, str], Hugr[Any] | GuppyFunctionDefinition[[Any], Any] | Package
    ] = field(default_factory=dict)
    """Replaces each source `(extension_name, op_name)` pair (taking no type args)
    with the given HUGR. When a Guppy function is given as a replacement, it is
    compiled to HUGR first."""
    ty_replacements: dict[tuple[str, str], tuple[str, str]] = field(
        default_factory=dict
    )
    """Optional mapping between src and tgt types to be replaced globally during
    encoding where types are provided in the form `(extension_name, ty_name)`.
    """
    extensions: ExtensionRegistry | None = None
    """Optional JSON-encoded list of additional extension definitions, used to
    resolve target ops/types that are not already registered on the input Hugr."""
    adapt_rotation_inputs: bool = False
    """Expect Guppy `angle` tuples for top-level HUGR rotation inputs in compound
    replacements. Call sites insert `to_halfturns` and wrap the resulting floats in
    tuples. Other input and output types are unchanged."""
    explicit_ty_replacements: Sequence[ExplicitTyReplacement] = field(
        default=(), kw_only=True
    )
    """Replace concrete extension types, including instances of parametrized types, with
    arbitrary HUGR types. Each source type may appear only once across
    `ty_replacements` and `explicit_ty_replacements`."""

    def __post_init__(self) -> None:
        duplicates = self.op_replacements.keys() & self.compound_op_replacements.keys()
        if duplicates:
            raise ValueError(
                "Duplicate op replacement(s) found in both `op_replacements` and "
                f"`compound_op_replacements`: {sorted(duplicates)}"
            )
        for op, repl in self.compound_op_replacements.items():
            if isinstance(repl, Package) and len(repl.modules) != 1:
                raise ValueError(
                    f"Package replacement for op {op} must contain exactly one "
                    f"module, got {len(repl.modules)}"
                )

    def check_may_compile(self, pkg: Package) -> UncompilableError | None:
        assert len(pkg.modules) == 1

        used_unsupported_extensions = self.unsupported_extensions & frozenset(
            pkg.used_extensions().ids()
        )
        if used_unsupported_extensions:
            raise UncompilableError(
                f"Unsupported extensions found: {used_unsupported_extensions}."
            )

        for node, data in pkg.modules[0].nodes():
            if not isinstance(data.op, ExtOp):
                continue

            op_def = data.op.op_def()
            if (
                op_def.get_extension().name == "tket.quantum"
                and ("tket.quantum", op_def.name) not in self.op_replacements
                and ("tket.quantum", op_def.name) not in self.compound_op_replacements
            ):
                return UncompilableError(
                    f"Error encoding `{op_def.qualified_name()}` at node {node}. "
                    "Operation not yet supported during encoding."
                )
        return None

    def compile(self, pkg: Package) -> Package:
        rs_hugr = to_rs_hugr(pkg)
        rs_compound_op_replacements = {
            op: to_rs_hugr(repl) for op, repl in self.compound_op_replacements.items()
        }
        _run_replacement_compiler(
            rs_hugr,
            self.op_replacements,
            rs_compound_op_replacements,
            self.ty_replacements,
            extension_registry_to_json(self.extensions) if self.extensions else None,
            adapt_rotation_inputs=self.adapt_rotation_inputs,
            explicit_ty_replacements=encode_ty_replacements(
                self.explicit_ty_replacements
            ),
        )
        return Package.from_bytes(rs_hugr.to_bytes())
