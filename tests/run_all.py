#!/usr/bin/env python3
"""Run every tests/test_*.py function named test_* with no third-party dependency.
Equivalent to `python -m pytest tests -q` when pytest is installed; this runner exists because
the machine the tree was staged on has no pytest. Exit 1 if any test fails.

Run: python3 -I tests/run_all.py
"""
import importlib.util
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True  # keep __pycache__ out of the tree (python -I ignores PYTHONDONTWRITEBYTECODE)


def main():
    passed = failed = 0
    failures = []
    for name in sorted(os.listdir(HERE)):
        if not (name.startswith("test_") and name.endswith(".py")):
            continue
        spec = importlib.util.spec_from_file_location(name[:-3], os.path.join(HERE, name))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for fn_name in sorted(dir(mod)):
            if not fn_name.startswith("test_"):
                continue
            fn = getattr(mod, fn_name)
            if not callable(fn):
                continue
            try:
                fn()
                passed += 1
                print("PASS %s::%s" % (name, fn_name))
            except Exception:
                failed += 1
                failures.append((name, fn_name, traceback.format_exc()))
                print("FAIL %s::%s" % (name, fn_name))
    for name, fn_name, tb in failures:
        print("\n--- %s::%s\n%s" % (name, fn_name, tb))
    print("\n%d passed, %d failed" % (passed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
