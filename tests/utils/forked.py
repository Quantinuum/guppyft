"""A utility plugin for pytest to fork processes. Use via the @pytest.mark.forked
decorator.

Attribution: This is a copy of the (inactive) `pytest-forked` project, simplified to
fix issues with pytest 9.2.0 compatibility and raising code standards to our minimum
Python version.
"""

import marshal
import multiprocessing
import os
import signal
import sys
import tempfile
import warnings
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from _pytest import runner
from _pytest._code import getfslineno
from _pytest.nodes import Item
from _pytest.reports import TestReport

EXITSTATUS_EXCEPTION = 3
EXITSTATUS_TESTEXIT = 4


def serialize_report(item: Item, rep: TestReport) -> Any:
    d = item.ihook.pytest_report_to_serializable(config=item.config, report=rep)
    d["longrepr"] = (
        str(rep.longrepr) if hasattr(rep.longrepr, "toterminal") else rep.longrepr
    )

    for name in d:
        if isinstance(d[name], os.PathLike):
            d[name] = os.fspath(d[name])
        elif name == "result":
            d[name] = None  # for now
    return d


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("forked", "forked subprocess test execution")
    group.addoption(
        "--forked",
        action="store_true",
        dest="forked",
        default=False,
        help="box each test run in a separate process (unix)",
    )


@pytest.hookimpl(tryfirst=True)
def pytest_load_initial_conftests(
    early_config: pytest.Config, parser: pytest.Parser, args: Any
) -> None:
    early_config.addinivalue_line("markers", "forked: Always fork for this test.")


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_protocol(item: Item, nextitem: Item | None) -> bool | None:
    if item.config.getvalue("forked") or item.get_closest_marker("forked"):
        ihook = item.ihook
        ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
        reports = forked_run_report(item)
        for rep in reports:
            ihook.pytest_runtest_logreport(report=rep)
        item.session._setupstate.teardown_exact(nextitem)
        ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
        return True
    return None


class _ForkedResult:
    """Mimics py.process.ForkedFunc result object."""

    def __init__(self) -> None:
        self.retval: bytes | None = None
        self.exitstatus = 0
        self.signal = 0
        self.out = ""
        self.err = ""


def _worker(
    runforked_fn: Callable[[], bytes],
    stdout_path: Path,
    stderr_path: Path,
    retval_path: Path,
) -> None:
    """
    Child process entry point.
    Redirects OS-level fds 1 and 2 to files before running the test,
    so output is captured even if the process is killed by a signal.
    """

    # Redirect stdout/stderr at the OS fd level (survives hard crashes)
    stdout_fd = os.open(stdout_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    stderr_fd = os.open(stderr_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    os.dup2(stdout_fd, 1)
    os.dup2(stderr_fd, 2)
    os.close(stdout_fd)
    os.close(stderr_fd)

    # redirect Python-level streams so print() etc. work
    sys.stdout = stdout_path.open(mode="w", buffering=1)
    sys.stderr = stderr_path.open(mode="w", buffering=1)

    try:
        retval_path.write_bytes(runforked_fn())
    except KeyboardInterrupt:
        os._exit(EXITSTATUS_TESTEXIT)
    except SystemExit as e:
        code = e.code if e.code is not None else 0
        os._exit(int(code))
    except Exception as e:  # noqa: BLE001
        sys.stderr.write(str(e))
        os._exit(EXITSTATUS_EXCEPTION)
    finally:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        except Exception as e:  # noqa: BLE001
            sys.stderr.write(f"Error during flush of stdout and stderr: {e}")

    os._exit(0)


def forked_run_report(item: Item) -> list[TestReport]:
    def run_forked() -> bytes:
        try:
            reports = runner.runtestprotocol(item, log=False)
        except KeyboardInterrupt:
            os._exit(EXITSTATUS_TESTEXIT)
        return marshal.dumps([serialize_report(item, x) for x in reports])

    # Use temp files for stdout/stderr — captured at OS fd level, so they
    # survive a SIGKILL/SIGTERM just like the original ForkedFunc did.
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        stdout_path = tmpdir / "stdout"
        stderr_path = tmpdir / "stderr"
        retval_path = tmpdir / "return_value"

        # Pre-create files so reads don't fail if child never writes
        stdout_path.touch(exist_ok=True)
        stderr_path.touch(exist_ok=True)

        ctx = multiprocessing.get_context("fork")
        proc = ctx.Process(
            target=_worker,
            args=(run_forked, stdout_path, stderr_path, retval_path),
        )
        proc.start()
        proc.join()

        result = _ForkedResult()
        result.exitstatus = proc.exitcode if proc.exitcode is not None else 0

        # Decode signal number from exit code the same way waitpid does:
        # multiprocessing sets exitcode = -signum for signal-killed children
        if proc.exitcode is not None and proc.exitcode < 0:
            result.signal = -proc.exitcode

        # Read captured output — available even after a crash
        try:
            result.out = stdout_path.read_text()
        except OSError:
            result.out = ""

        try:
            result.err = stderr_path.read_text()
        except OSError:
            result.err = ""

        # Read return value only if child exited cleanly (no signal, no error)
        if result.signal == 0 and result.exitstatus == 0:
            try:
                if retval_data := retval_path.read_bytes():
                    result.retval = retval_data
            except OSError:
                result.retval = None

    if result.retval is not None:
        return [TestReport(**x) for x in marshal.loads(result.retval)]  # noqa: S302
    else:
        if result.exitstatus == EXITSTATUS_TESTEXIT:
            pytest.exit(f"forked test item {item} raised Exit")
        return [report_process_crash(item, result)]


def report_process_crash(item: Item, result: _ForkedResult) -> TestReport:
    try:
        path, lineno = getfslineno(item)
    except Exception:  # noqa: BLE001
        lineno = -1
    finally:
        if lineno == -1:
            # getfslineno returns -1 when called from the parent process on an item
            # whose source is only resolvable in the child. Use the item's own
            # location (nodeid path + fspath) which is always populated by pytest.
            path = getattr(item, "fspath", None) or item.nodeid.split("::")[0]
            lineno = item.location[1] if item.location[1] is not None else 0

    if result.signal:
        try:
            sig_name = signal.Signals(result.signal).name
        except ValueError:
            sig_name = "UNKNOWN"
        info_bare = (
            f"{path}:{lineno}: running the test CRASHED with signal {result.signal}"
        )
        info = f"{info_bare} ({sig_name})"
    else:
        info_bare = (
            f"{path}:{lineno}: running the test EXITED with status {result.exitstatus}"
        )
        info = info_bare

    # Manufacture a new call failure to attach (otherwise free floating) failure info to
    call = runner.CallInfo.from_call(lambda: 0 / 0, when="???")  # type: ignore[arg-type]
    call.excinfo = info  # type: ignore[assignment]
    rep = runner.pytest_runtest_makereport(item, call)  # type: ignore[arg-type]
    if result.out:
        rep.sections.append(("captured stdout", result.out))
    if result.err:
        rep.sections.append(("captured stderr", result.err))

    xfail_marker = item.get_closest_marker("xfail")
    if not xfail_marker:
        return rep

    rep.outcome = "skipped"

    xfail_reason = xfail_marker.kwargs.get(
        "reason",
        xfail_marker.args[0] if xfail_marker.args else "",
    )
    rep.wasxfail = f"reason: {xfail_reason}; pytest-forked reason: {info_bare}"
    warnings.warn(
        "pytest-forked xfail support is incomplete at the moment and may "
        "output a misleading reason message",
        RuntimeWarning,
        stacklevel=2,
    )

    return rep
