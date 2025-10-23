import os, subprocess, sys, tempfile, textwrap, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

def run(code: str):
    from syncheck.parser import analyze, SynError
    try:
        return analyze(code)
    except SynError as e:
        return e.message()

def main():
    samples = [
        ("""def f():\n    if True:\n        return 1\n    else:\n        return 0\n""", "ok"),
        ("""def f()\n    pass\n""", "error"),
        ("""if (1+2:\n    pass\n""", "error"),
        ("""def f():\nprint('x')\n""", "indent"),
    ]
    for code, kind in samples:
        out = run(code)
        print(kind, "->", out)

if __name__ == "__main__":
    main()
