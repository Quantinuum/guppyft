"""Run tests in fresh interpreters via @pytest.mark.forked or --forked.

Uses fresh interpreters to avoid inheriting native thread pools without their worker
threads.

Attribution: This is a copy of the (inactive) `pytest-forked` project, simplified to
fix issues with pytest 9.2.0 compatibility and native thread pools as well as raising
code standards to our minimum Python version. The original project was provided under
the MIT license, so this file is provided under the MIT license as well:

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.

  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
  IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
  FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
  AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
  LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
  OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
  SOFTWARE.
"""

import argparse
import marshal
import os
import signal
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path
from typing import Any

import pytest
from _pytest import runner
from _pytest.nodes import Item
from _pytest.reports import TestReport
from coverage import Coverage, CoverageData


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("forked", "forked subprocess test execution")
    group.addoption(
        "--forked",
        action="store_true",
        dest="forked",
        default=False,
        help="run each test in a fresh Python interpreter",
    )
    # Options required to run individual tests with the plugin
    group.addoption(
        "--forked-nodeid",
        help=argparse.SUPPRESS,
    )
    group.addoption(
        "--forked-report",
        type=Path,
        help=argparse.SUPPRESS,
    )


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "forked: Run in a fresh Python interpreter.")
    if config.getoption("forked_nodeid") is not None:
        # Disable XML generation even if --junitxml was provided, otherwise children
        # race to overwrite the file. Their reports are dumped by the parent anyway.
        config.option.xmlpath = None


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config: pytest.Config, items: list[Item]) -> None:
    if (nodeid := config.getoption("forked_nodeid")) is not None:
        # Entrypoint when pytest is invoked by this plugin / inner invocation
        selected = [item for item in items if item.nodeid == nodeid]
        if not selected:
            raise pytest.UsageError(f"Isolated test was not collected: {nodeid}")
        config.hook.pytest_deselected(
            items=[item for item in items if item.nodeid != nodeid]
        )
        items[:] = selected


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_protocol(item: Item, nextitem: Item | None) -> bool | None:
    if (report_path := item.config.getoption("forked_report")) is not None:
        # Entrypoint when pytest is invoked by this plugin / inner invocation
        reports = runner.runtestprotocol(item, nextitem=nextitem)
        report_path.write_bytes(
            marshal.dumps([_serialize_report(item, x) for x in reports])
        )
        return True

    if item.config.getvalue("forked") or item.get_closest_marker("forked"):
        # Entrypoint when pytest is not invoked by this plugin / outer invocation
        ihook = item.ihook
        ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
        reports = _forked_run_report(item)
        for rep in reports:
            ihook.pytest_runtest_logreport(report=rep)
        item.session._setupstate.teardown_exact(nextitem)
        ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
        return True
    return None


def _serialize_report(item: Item, rep: TestReport) -> Any:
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


class _ForkedResult:
    """Outcome and output from an isolated test process."""

    def __init__(self) -> None:
        self.exitstatus = 0
        self.signal = 0
        self.out = ""
        self.err = ""


def _forked_run_report(item: Item) -> list[TestReport]:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        stdout_path = tmpdir / "stdout"
        stderr_path = tmpdir / "stderr"
        retval_path = tmpdir / "return_value"
        args = [
            sys.executable,
            "-m",
            "pytest",
            *item.config.invocation_params.args,
            "-p",
            __name__,
            "-n",
            "0",
            "--dist=no",
            "--basetemp",
            str(tmpdir / "pytest"),
            "--forked-nodeid",
            item.nodeid,
            "--forked-report",
            str(retval_path),
        ]
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(str(Path(p).resolve()) for p in sys.path)
        cov = Coverage.current()  # For compatibility with pytest-cov
        if cov is not None and item.config.pluginmanager.hasplugin("_cov"):
            env["COVERAGE_FILE"] = str(tmpdir / ".coverage")
            args.extend(["--cov-append", "--cov-report=", "--cov-fail-under=0"])

        # Preserve collection-time imports, but run only this item in the child.
        with stdout_path.open("w") as stdout, stderr_path.open("w") as stderr:
            proc = subprocess.run(  # noqa: S603
                args,
                cwd=item.config.invocation_params.dir,
                env=env,
                stdout=stdout,
                stderr=stderr,
                check=False,
            )

        result = _ForkedResult()
        result.exitstatus = proc.returncode
        if proc.returncode < 0:
            result.signal = -proc.returncode
        result.out = stdout_path.read_text()
        result.err = stderr_path.read_text()

        if cov is not None and (tmpdir / ".coverage").exists():
            data = CoverageData(basename=str(tmpdir / ".coverage"))
            data.read()
            cov.get_data().update(data)

        if (
            proc.returncode in (pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED)
            and retval_path.exists()
        ):
            return [
                item.ihook.pytest_report_from_serializable(config=item.config, data=x)
                for x in marshal.loads(retval_path.read_bytes())  # noqa: S302
            ]

    if result.exitstatus == pytest.ExitCode.INTERRUPTED:
        pytest.exit(f"isolated test item {item} was interrupted")
    return [_report_process_crash(item, result)]


def _report_process_crash(item: Item, result: _ForkedResult) -> TestReport:
    path, lineno, _ = item.location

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

    rep = TestReport(
        nodeid=item.nodeid,
        location=item.location,
        keywords=dict.fromkeys(item.keywords, 1),
        outcome="failed",
        longrepr=info,
        when="call",
    )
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
