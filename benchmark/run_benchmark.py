"""Benchmark AetherFlow on real repositories.

Run it inside the VM, from the project root:
    python benchmark/run_benchmark.py benchmark/repos.txt

For each repository: analyze, generate files, docker build, docker run, HTTP check.
Building a repository runs its dependency installation: only benchmark repositories
you are willing to build, and only inside the disposable VM.
"""

import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

WORK_DIR = Path("/tmp/aetherflow-bench")
HOST_PORT = 18000
BUILD_TIMEOUT = 900
START_TIMEOUT = 60
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass
class Result:
    name: str
    source: str
    commit: str = ""
    project_type: str = ""
    generated: bool = False
    built: bool = False
    started: bool = False
    build_seconds: float = 0.0
    failure: str = ""


def run(command, timeout=120, env=None):
    """Run a command. Returns (exit code, stdout, stderr)."""
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, env=env, check=False
        )
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout after {timeout} seconds"
    return done.returncode, done.stdout, done.stderr


def tail(text, count=4):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return " | ".join(lines[-count:])


def yes_no(flag):
    return "yes" if flag else "no"


def read_specs(path):
    specs = []
    for number, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) not in (2, 3) or not NAME_RE.match(parts[0]):
            raise SystemExit(f"{path}:{number}: expected 'name source [ref]'")
        ref = parts[2] if len(parts) == 3 else ""
        specs.append((parts[0], parts[1], ref))
    return specs


def fetch(source, ref, work):
    """Copy a local directory or shallow-clone an https repository. Returns the commit."""
    if not source.startswith("https://"):
        shutil.copytree(source, work)
        return "local"
    command = ["git", "-c", "core.hooksPath=/dev/null", "clone", "--depth", "1"]
    command += ["--no-recurse-submodules"]
    if ref:
        command += ["--branch", ref]
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    code, out, err = run([*command, source, str(work)], timeout=300, env=env)
    if code != 0:
        raise RuntimeError(tail(out + err))
    code, out, _ = run(["git", "-C", str(work), "rev-parse", "HEAD"])
    return out.strip()[:12] if code == 0 else "unknown"


def wait_until_serving(container):
    """Wait for any HTTP answer from the container. Returns (serving, problem)."""
    deadline = time.monotonic() + START_TIMEOUT
    url = f"http://127.0.0.1:{HOST_PORT}/"
    while time.monotonic() < deadline:
        code, out, _ = run(["docker", "inspect", "-f", "{{.State.Running}}", container])
        if code != 0 or out.strip() != "true":
            _, logs_out, logs_err = run(["docker", "logs", "--tail", "5", container])
            return False, "container exited: " + tail(logs_out + logs_err)
        try:
            with urllib.request.urlopen(url, timeout=3):
                return True, ""
        except urllib.error.HTTPError:
            return True, ""
        except (OSError, http.client.HTTPException):
            time.sleep(2)
    return False, f"no HTTP answer within {START_TIMEOUT} seconds"


def benchmark_one(name, source, ref):
    result = Result(name=name, source=source)
    work = WORK_DIR / name
    shutil.rmtree(work, ignore_errors=True)
    try:
        result.commit = fetch(source, ref, work)
    except (OSError, RuntimeError) as error:
        result.failure = f"fetch: {error}"
        return result

    code, out, err = run(["aetherflow", "analyze", str(work), "--json"])
    if code != 0:
        result.failure = "analyze: " + tail(out + err)
        return result
    try:
        result.project_type = json.loads(out)["project_type"]
    except (ValueError, KeyError):
        result.failure = "analyze: unreadable output"
        return result

    code, out, err = run(["aetherflow", "generate", "all", str(work), "--yes"])
    if code != 0:
        result.failure = "generate: " + tail(err or out)
        return result
    result.generated = True

    image = f"aetherflow-bench-{name}"
    began = time.monotonic()
    code, out, err = run(["docker", "build", "-t", image, str(work)], timeout=BUILD_TIMEOUT)
    result.build_seconds = round(time.monotonic() - began, 1)
    if code != 0:
        result.failure = "build: " + tail(out + err)
        return result
    result.built = True

    container = f"aetherflow-bench-{name}"
    run(["docker", "rm", "-f", container])
    command = ["docker", "run", "-d", "--name", container, "-p", f"{HOST_PORT}:8000", image]
    code, out, err = run(command)
    if code != 0:
        result.failure = "run: " + tail(out + err)
    else:
        result.started, result.failure = wait_until_serving(container)
    run(["docker", "rm", "-f", container])
    run(["docker", "rmi", "-f", image])
    return result


def render(results):
    total = len(results)
    lines = [
        "# AetherFlow benchmark results",
        "",
        f"Repositories: {total}",
        "",
        "| Step | Success | Rate |",
        "|---|---|---|",
    ]
    steps = (
        ("Files generated", "generated"),
        ("Image built", "built"),
        ("Container serving HTTP", "started"),
    )
    for label, attribute in steps:
        number = sum(1 for item in results if getattr(item, attribute))
        rate = round(100 * number / total) if total else 0
        lines.append(f"| {label} | {number}/{total} | {rate}% |")
    lines += [
        "",
        "| Repository | Commit | Type | Generated | Built | Serving | Build (s) | Failure |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for item in results:
        failure = item.failure.replace("|", "/")
        lines.append(
            f"| {item.name} | {item.commit} | {item.project_type} | {yes_no(item.generated)} "
            f"| {yes_no(item.built)} | {yes_no(item.started)} | {item.build_seconds} | {failure} |"
        )
    lines.append("")
    return "\n".join(lines)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python benchmark/run_benchmark.py benchmark/repos.txt")
    specs_path = Path(sys.argv[1])
    specs = read_specs(specs_path)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    for name, source, ref in specs:
        print(f"== {name}", flush=True)
        result = benchmark_one(name, source, ref)
        summary = f"generated={result.generated} built={result.built} serving={result.started}"
        print(f"   {summary} {result.failure}", flush=True)
        results.append(result)
    report = render(results)
    (specs_path.parent / "results.json").write_text(
        json.dumps([asdict(item) for item in results], indent=2) + "\n"
    )
    (specs_path.parent / "RESULTS.md").write_text(report)
    print()
    print(report)


if __name__ == "__main__":
    main()
