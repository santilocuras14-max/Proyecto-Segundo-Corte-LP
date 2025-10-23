import sys
import argparse
from .parser import analyze, SynError

def main():
    ap = argparse.ArgumentParser(description="Analizador sintáctico (subconjunto) para Python.")
    ap.add_argument("--in", dest="infile", default=None, help="Archivo .py de entrada. Si se omite, se lee de STDIN.")
    ap.add_argument("--out", dest="outfile", default=None, help="Archivo .txt de salida. Si se omite, se imprime a consola.")
    args = ap.parse_args()

    if args.infile:
        with open(args.infile, 'r', encoding='utf-8') as f:
            code = f.read()
    else:
        code = sys.stdin.read()

    try:
        result = analyze(code)
        output = result
    except SynError as e:
        output = e.message()

    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(output + "\n")
    else:
        print(output)
