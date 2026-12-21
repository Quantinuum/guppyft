"""Guppy structs and definitions for state factories."""

from typing import Self, no_type_check

from guppylang import guppy
from guppylang.std.builtins import array, exit, panic
from guppylang.std.collections import Queue, empty_queue
from guppylang.std.lang import Function, owned
from guppylang.std.num import nat
from guppylang.std.option import Option, nothing, some
from guppylang.std.quantum import Measurement, collect_measurements

__all__ = [
    "PreBlock",
    "StateFactory",
]


@guppy
@no_type_check
def _array_any[n: nat](arr: array[bool, n]) -> bool:
    for i in range(n):  # type: ignore[name-defined]  # noqa: SIM110
        if arr[i]:
            return True
    return False


@guppy.protocol
@no_type_check
class Discardable:
    """Something that can be discarded."""

    @guppy.require
    @no_type_check
    def discard(self: Self @ owned) -> None:
        """Discard the value."""


@guppy.struct
@no_type_check
class PreBlock[BLOCK_TYPE, N_FLAGS: nat]:
    """Logical block that went through state preparation, but may not have succeeded.

    The measurement outcomes specifying if it succeeded have not been read. Hence,
    the runtime is not blocked by measurements, allowing multiple state preparation to
    occur in parallel.

    Args:
        BLOCK_TYPE: Candidate block type. Must support `discard` to call `force_check`.
        N_FLAGS: Size of the results array

    Attributes:
        logical_block (BLOCK_TYPE): The candidate logical block
        flag_outcomes (array[Measurement, N_FLAGS]): Array of measurement outcomes.
    """

    logical_block: BLOCK_TYPE
    flag_outcomes: array[Measurement, N_FLAGS]

    @guppy
    @no_type_check
    def force_check[BLOCK_TYPE: Discardable, N_FLAGS: nat](
        self: "PreBlock[BLOCK_TYPE, N_FLAGS]" @ owned,
    ) -> Option[BLOCK_TYPE]:
        """If preparation was successful, return the block, otherwise return `nothing`.

        Calling this forces the measurement of the flags to take place (if they had
        not already).
        """
        failed = _array_any(collect_measurements(self.flag_outcomes))

        if failed:
            self.logical_block.discard()
            return nothing()
        else:
            return some(self.logical_block)


@guppy.struct
class StateFactory[BLOCK_TYPE, N_FLAGS: nat, MAX_BATCH_SIZE: nat]:
    """State factory, making preparation attempts in parallel.

    Args:
        BLOCK_TYPE: The type of block prepared by the prep routine. Must support
          `discard` to get a state or empty the factory.
        N_FLAGS: Number of flag outcomes each `PreBlock` tracks.
        MAX_BATCH_SIZE: Maximum number of states produced in the same batch.

    Attributes:
        prep_routine: Function to prepare a state.
        max_attempts: Maximum number of repeat-until-success attempts.
        batch: The Queue of elements in the batch. Provide an empty
          queue with `guppylang.std.collections.queue.empty_queue`.
    """

    prep_routine: Function[[], PreBlock[BLOCK_TYPE, N_FLAGS]]  # type: ignore[type-arg,valid-type]
    max_attempts: int
    batch: Queue[PreBlock[BLOCK_TYPE, N_FLAGS], MAX_BATCH_SIZE]

    @guppy
    @no_type_check
    @staticmethod
    def new[BLOCK_TYPE, N_FLAGS: nat, MAX_BATCH_SIZE: nat](
        prep_routine: Function[[], PreBlock[BLOCK_TYPE, N_FLAGS]], max_attempts: int
    ) -> "StateFactory[BLOCK_TYPE, N_FLAGS, MAX_BATCH_SIZE]":
        """Create a new empty state factory."""
        return StateFactory(prep_routine, max_attempts, empty_queue())

    @guppy
    @no_type_check
    def get_state[BLOCK_TYPE: Discardable, N_FLAGS: nat, MAX_BATCH_SIZE: nat](
        self: "StateFactory[BLOCK_TYPE, N_FLAGS, MAX_BATCH_SIZE]",
    ) -> BLOCK_TYPE:
        """Supply a state using the configured maximum batch size."""
        return self.get_state_with_batch_size_limit(int(MAX_BATCH_SIZE))  # type: ignore[misc]

    @guppy
    @no_type_check
    def get_state_with_batch_size_limit[
        BLOCK_TYPE: Discardable,
        N_FLAGS: nat,
        MAX_BATCH_SIZE: nat,
    ](
        self: "StateFactory[BLOCK_TYPE, N_FLAGS, MAX_BATCH_SIZE]", batch_size_limit: int
    ) -> BLOCK_TYPE:
        """Supply a state with at most `batch_size_limit` candidates prepared per batch.
        Batch size is bounded by `MAX_BATCH_SIZE` and remaining attempts. Cached
        candidates are checked first, even when `batch_size_limit` is zero.
        """
        if MAX_BATCH_SIZE <= 0:  # type: ignore[misc]
            panic("StateFactory: MAX_BATCH_SIZE must be greater than zero")
        if batch_size_limit < 0:
            exit("StateFactory: batch_size_limit must be non-negative")
        if batch_size_limit > MAX_BATCH_SIZE:  # type: ignore[misc]
            batch_size_limit = int(MAX_BATCH_SIZE)  # type: ignore[misc]

        for attempt in range(self.max_attempts):
            # If empty, request a new batch
            if len(self.batch) == 0:
                # If `batch_size_limit == 0`, any cached blocks in the
                # queue will be checked first. If none were successful,
                # no further attempts will be made and the program will
                # exit.
                if batch_size_limit == 0:
                    exit("StateFactory: batch_size_limit set to zero")
                # Prevent preparing more blocks than remaining attempts
                remaining_attempts = self.max_attempts - attempt
                count = (
                    remaining_attempts
                    if remaining_attempts < batch_size_limit
                    else batch_size_limit
                )

                for _ in range(count):
                    self.batch.push(self.prep_routine())

            # Pop an element from batch and check if it successfully prepared a state
            pre_block_prep = self.batch.pop()
            state = pre_block_prep.force_check()

            # If successful, early exit
            if state.is_some():
                return state.unwrap()
            else:
                state.unwrap_nothing()

        return exit("StateFactory ran out of attempts!")

    @guppy
    @no_type_check
    def discard[BLOCK_TYPE: Discardable, N_FLAGS: nat, MAX_BATCH_SIZE: nat](
        self: "StateFactory[BLOCK_TYPE, N_FLAGS, MAX_BATCH_SIZE]" @ owned,
    ) -> None:
        """Discard all state-preparation candidates in the batch."""
        for blk in self.batch:
            blk.logical_block.discard()
