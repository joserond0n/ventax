import importlib.metadata as md
import sys

want = {}
with open(sys.argv[1], encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if not line or line.startswith("#") or "==" not in line:
            continue
        name, version = line.split("==", 1)
        want[name] = version

bad = [(n, v, md.version(n)) for n, v in want.items() if md.version(n) != v]
print("pins verificados: %d de %d" % (len(want) - len(bad), len(want)))
for name, version, got in bad:
    print("  DESAJUSTE %s: se pidio %s y hay %s" % (name, version, got))
sys.exit(1 if bad else 0)
