"""Recompute all distributable outputs or perform a separate authorised replay."""
import argparse
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'src'))
import audit_math as audit
import check_reverse
import figures
import reverse


def create(dest):
    table = audit.cells()
    fields = ['first', 'joint', *audit.MODES, 'immediate_minus_deferred']
    with (dest/'cells.csv').open('w', newline='') as out:
        w = csv.writer(out, lineterminator='\n')
        w.writerow(fields)
        for key, row in sorted(table.items()):
            w.writerow([*key, *(row[x] for x in audit.MODES), row['stop_both']-row['defer']])
    figures.render(table, dest/'gaps.svg')
    reverse.write(dest)
    check_reverse.verify(dest)
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir())}


def main():
    if not __debug__:
        raise SystemExit('Use Python without optimisation to keep the exact checks enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panel', type=Path, help='Private grouped panel outside this checkout')
    parser.add_argument('--out', type=Path, help='Fresh destination outside this checkout')
    args = parser.parse_args()
    if args.panel and not args.out:
        parser.error('--panel requires --out')
    for file in (args.panel, args.out):
        if file and file.resolve().is_relative_to(ROOT):
            parser.error('Use a separate location outside this checkout.')
    tests = unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    if tests.countTestCases() == 0 or not unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful():
        raise SystemExit('Test suite failed or missing.')
    with tempfile.TemporaryDirectory() as tmp:
        result = create(Path(tmp))
        expected = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted((ROOT/'results').iterdir())}
        if result != expected:
            raise SystemExit('Generated output differs from results/. Review individual digests. '+str(result))
        print('45 screening cells. All reference files match.')
        for name, digest in result.items():
            print(digest, name)
        if args.out:
            import shutil
            if args.out.exists():
                raise SystemExit('Choose a fresh output directory.')
            if args.panel:
                means, edits = audit.panel(audit.read_panel(args.panel))
                (Path(tmp)/'replay.json').write_text(json.dumps(
                    dict(means=means, by_size=edits), default=str, indent=2)+'\n')
            shutil.copytree(tmp, args.out)


if __name__ == '__main__':
    import os
    os.umask(0o077)
    main()
