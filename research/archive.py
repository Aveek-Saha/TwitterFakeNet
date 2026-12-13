"""Stream members from 7-Zip 26 archives with English listings."""
import subprocess
from pathlib import Path


def archive_files(z, path, folder, include_empty=False):
    # Read the two streams in archive order, without extracting a directory tree.
    with subprocess.Popen([z, 'l', str(path)], stdout=subprocess.PIPE, text=True) as listing, \
         subprocess.Popen([z, 'x', '-so', str(path), folder], stdout=subprocess.PIPE) as data:
        for line in listing.stdout:
            if len(line) < 54 or line[20] != '.' or not line[53:].startswith(folder+'/'):
                continue
            size = int(line[26:38])
            raw = data.stdout.read(size)
            if len(raw) != size:
                raise ValueError('Archive stream ended prematurely')
            if size or include_empty:
                yield Path(line[53:].strip()), raw
        if data.stdout.read(1) or data.wait() or listing.wait():
            raise RuntimeError('Archive listing or extraction did not match')
