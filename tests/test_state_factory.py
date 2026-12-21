from typing import no_type_check

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std.array import array
from guppylang.std.lang import owned
from guppylang.std.platform import output
from guppylang.std.quantum import measure, qubit, x

from guppyft.std.state_factory import PreBlock, StateFactory


def test_accepts_custom_block() -> None:
    @guppy.struct
    class CustomBlock:
        data: qubit

        @guppy
        @no_type_check
        def discard(self: "CustomBlock" @ owned) -> None:
            self.data.discard()

    @guppy
    @no_type_check
    def prep() -> PreBlock[CustomBlock, 1]:
        q = qubit()
        x(q)
        return PreBlock(CustomBlock(q), array(measure(qubit())))

    @guppy
    @no_type_check
    def main() -> None:
        factory: StateFactory[CustomBlock, 1, 2] = StateFactory.new(prep, 2)
        block = factory.get_state()
        output("state", measure(block.data).read())
        factory.discard()

    result = EmulatorBuilder().build(main.compile(), n_qubits=3).run().collated_shots()
    assert result == [{"state": [True]}]
