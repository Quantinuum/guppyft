"""Explicit HUGR type replacements for logical compilation."""

from collections.abc import Sequence
from dataclasses import dataclass

from hugr.build import Module
from hugr.tys import FunctionType, PolyFuncType, Type

from guppyft._bindings import RsHugr


@dataclass(frozen=True)
class TypeReplacement:
    """Replace a concrete HUGR extension type with the destination as supplied.

    The pass does not apply further replacements inside the destination.
    """

    source: Type
    destination: Type


def encode_type_replacements(
    replacements: Sequence[TypeReplacement],
) -> RsHugr | None:
    if not replacements:
        return None

    # The declarations carry the types and their extension definitions. They
    # are never linked into the program.
    module = Module()
    for index, replacement in enumerate(replacements):
        signature = FunctionType([replacement.source], [replacement.destination])
        module.declare_function(
            f"type_replacement_{index}", PolyFuncType([], signature)
        )
    return RsHugr.from_bytes(module.hugr.to_bytes())
