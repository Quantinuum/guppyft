from collections.abc import Callable, Iterator
from contextlib import contextmanager

from opentelemetry import trace


@contextmanager
def tracing(name: str) -> Iterator[None]:
    with trace.get_tracer("guppyft").start_as_current_span(name):
        yield


def trace_function[**P, R](name: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            with trace.get_tracer("guppyft").start_as_current_span(name):
                return func(*args, **kwargs)

        return wrapper

    return decorator
