"""Explicit HUGR type replacements for logical compilation."""

from collections.abc import Sequence
from dataclasses import dataclass

from hugr.build import Module
from hugr.tys import FunctionType, PolyFuncType, Type

from guppyft._bindings import RsHugr


@dataclass(frozen=True)
class ExplicitTyReplacement:
    """Replace a concrete HUGR extension type with the destination as supplied.

    Explicit replacements also apply to the results of named type replacements.
    The pass does not apply further replacements inside the destination.
    """

    source: Type
    destination: Type


def encode_ty_replacements(
    replacements: Sequence[ExplicitTyReplacement],
) -> RsHugr | None:
    if not replacements:
        return None

    # One-off HUGR declarations to serialise types and their extension dependencies
    module = Module()
    for index, replacement in enumerate(replacements):
        signature = FunctionType([replacement.source], [replacement.destination])
        module.declare_function(f"ty_replacement_{index}", PolyFuncType([], signature))
    return RsHugr.from_bytes(module.hugr.to_bytes())
