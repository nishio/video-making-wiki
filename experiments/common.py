import hashlib
import json
import os
import shlex
from shutil import copyfile
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path


def run(*args, data=None):
    if os.environ.get("TRACE_COMMANDS"):
        print(shlex.join(map(str, args)), file=sys.stderr)
    result = subprocess.run(args, input=data, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"{args[0]} exited {result.returncode}: {result.stderr.decode(errors='replace')}")
    return result


def ffmpeg(*args, data=None):
    return run("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
               "-y", "-filter_threads", "1", "-filter_complex_threads", "1",
               "-threads", "1", *args, data=data).stdout


def probe(*args):
    output = run("ffprobe", "-v", "error", "-of", "json", *args).stdout
    return json.loads(output)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def report(**values):
    print(json.dumps(values, ensure_ascii=False, indent=2))


@contextmanager
def workdir(script):
    for tool in ("ffmpeg", "ffprobe"):
        version = run(tool, "-version").stdout.decode().split()[2]
        if version != "8.0.1":
            raise RuntimeError(f"{tool} 8.0.1 required, found {version}")
    original = Path.cwd()
    with tempfile.TemporaryDirectory(dir=Path(script).resolve().parent) as folder:
        try:
            os.chdir(folder)
            yield
        finally:
            os.chdir(original)


def chromium(script):
    node = os.environ.get("NODE24") or str(Path.home() / ".nvm/versions/node/v24.22.1/bin/node")
    if run(node, "--version").stdout.strip() != b"v24.22.1":
        raise RuntimeError("Node.js 24.22.1 is required")
    return json.loads(run(node, Path(script).with_name("measure.mjs").resolve()).stdout)


def save_sample(script, name):
    if os.environ.get("SAVE_EXPERIMENT_INPUTS") == "1":
        copyfile(name, Path(script).resolve().with_name(name))
