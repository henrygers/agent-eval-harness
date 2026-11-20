"""Shared helpers for the tests. No pytest dependency: every test is a plain function that
raises AssertionError, so tests/run_all.py can run them with python3 -I and pytest can run
them too when it is installed."""
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS = os.path.join(REPO, "harness")
CORPUS = os.path.join(REPO, "corpus", "public_slice")
FIXTURES = os.path.join(REPO, "tests", "fixtures")


def run(script, *args, cwd=None, timeout=110):
    """Run a harness script with python -I, capture both streams separately."""
    cmd = [sys.executable, "-I", script] + list(args)
    p = subprocess.run(cmd, cwd=cwd or REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def anchor():
    return json.load(open(os.path.join(CORPUS, "ANCHOR.json")))
