"""Build a single offline account browser. Never write private files to dist."""
import argparse
import base64
import json
import os
import subprocess
from pathlib import Path

import numpy as np

from build import ROOT, outside_repo
from follow_graph import read_graph
from screen import PRIVATE


def encode(arr):
    return base64.b64encode(arr.astype('<u4').tobytes()).decode('ascii')


def build(folder):
    folder = outside_repo(folder)
    ids,a,groups,listed = read_graph(folder)
    active = np.union1d(np.arange(len(groups)),a.indices)
    payload = dict(ids=ids[active].astype(str).tolist(),ptr=encode(a.indptr),
                   dst=encode(np.searchsorted(active,a.indices)),group=groups.tolist(),total=listed.tolist())
    web = ROOT/'web'
    script = subprocess.check_output([str(ROOT/'node_modules/.bin/esbuild'),'web/local.js','--bundle',
                    '--minify','--legal-comments=none','--target=es2020'],cwd=ROOT,text=True)
    style = (web/'style.css').read_text()
    for font in ('geist','geist-mono'):
        data = base64.b64encode((ROOT/'dist'/(font+'.woff2')).read_bytes()).decode('ascii')
        style = style.replace('./'+font+'.woff2','data:font/woff2;base64,'+data)
    template = (web/'local.html').read_text()
    html = template.replace('/*STYLE*/',style).replace('/*SCRIPT*/',script.replace('</script','<\\/script'))
    html = html.replace('/*DATA*/',json.dumps(payload,separators=(',',':')))
    target = outside_repo(folder/'neighborhood.html')
    target.write_text(html)
    print('Local graph',len(active),'accounts,',a.nnz,'arrows',target)


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=PRIVATE/'following-v1')
    build(p.parse_args().folder)
