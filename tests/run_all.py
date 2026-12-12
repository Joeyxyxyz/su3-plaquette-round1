"""run_all.py -- runs every tests/test_*.py of the package as its own process (same interpreter, -I -B)
and reports.  Exit code 0 only if every file passes.  Offline: no test contacts any network service.
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/run_all.py
"""
import glob
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    files = sorted(glob.glob(os.path.join(HERE, 'test_*.py')))
    bad = []
    for f in files:
        t0 = time.time()
        r = subprocess.run([sys.executable, '-I', '-B', f], cwd=os.path.dirname(HERE),
                           capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        if r.stderr.strip():
            sys.stdout.write(r.stderr)
        status = 'ok' if r.returncode == 0 else 'FAILED'
        print('== %s: %s (%.1f s)' % (os.path.basename(f), status, time.time() - t0))
        if r.returncode:
            bad.append(os.path.basename(f))
    print('run_all: %d files, %d failed%s' % (len(files), len(bad), (': ' + ', '.join(bad)) if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
