import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import CORPUS, HARNESS, run, anchor  # noqa: E402

SCRIPT = os.path.join(HARNESS, "verify_chain.py")


def test_bundled_slice_verifies():
    rc, out, err = run(SCRIPT, "--data", CORPUS)
    assert rc == 0, (rc, out, err)
    assert "90 of 90 links verify" in out, out
    assert anchor()["head_sha256"] in out, out


def test_default_resolution_falls_back_to_bundled_corpus():
    rc, out, err = run(SCRIPT, cwd=tempfile.gettempdir())  # no --data, no ./data in cwd, no env
    assert rc == 0, (rc, out, err)
    assert "90 of 90 links verify" in out


def test_tampered_row_is_rejected():
    tmp = tempfile.mkdtemp(prefix="verify-tamper-")
    try:
        for name in os.listdir(CORPUS):
            shutil.copyfile(os.path.join(CORPUS, name), os.path.join(tmp, name))
        path = os.path.join(tmp, anchor()["file"])
        data = open(path, "rb").read()
        i = data.index(b'"event":"') + len(b'"event":"')
        data = data[:i] + b"X" + data[i:]
        open(path, "wb").write(data)
        rc, out, err = run(SCRIPT, "--data", tmp)
        assert rc == 1, (rc, out, err)
        assert out.startswith("FAIL: slice: link into seq"), out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_missing_final_newline_is_rejected():
    tmp = tempfile.mkdtemp(prefix="verify-nl-")
    try:
        for name in os.listdir(CORPUS):
            shutil.copyfile(os.path.join(CORPUS, name), os.path.join(tmp, name))
        path = os.path.join(tmp, "showpieces.jsonl")
        open(path, "wb").write(open(path, "rb").read()[:-1])
        rc, out, err = run(SCRIPT, "--data", tmp)
        assert rc == 1 and "must end with a newline" in out, (rc, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
