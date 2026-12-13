"""Recover observed directed lists. Preserve missing / empty lists separately."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from archive import archive_files
from build import outside_repo
from screen import PRIVATE


def parse(raw, owner):
    items = raw.replace(b',',b' ').split()
    if not all(t.isdigit() for t in items):
        raise ValueError('Non-numeric list entry')
    targets = np.asarray(items,dtype=np.int64)
    if np.any(targets<=0):
        raise ValueError('Invalid ID')
    return len(targets),np.unique(targets[targets!=owner])


def index(path,zipper,out):
    out = outside_repo(out)
    out.mkdir(parents=True,exist_ok=True)
    dest = out/'lists.npz'
    if dest.exists():
        raise FileExistsError(dest)
    owners,neighbors = [],[]
    entries = 0
    for name,raw in archive_files(zipper,path,'dataset_tweego/all',include_empty=True):
        uid = int(name.stem)
        if name.parent.name!=str(uid) or name.suffix!='.txt':
            raise ValueError('Unexpected list filename')
        n,targets = parse(raw,uid)
        entries += n
        owners.append(uid)
        neighbors.append(targets)
    if not owners or len(owners)!=len(set(owners)):
        raise ValueError('Missing or duplicated list owner')
    offsets = np.cumsum([0]+list(map(len,neighbors)),dtype=np.int64)
    print('Lists, empty, raw entries, unique non-self edges:',len(owners),
          (np.diff(offsets)==0).sum(),entries,offsets[-1],flush=True)
    np.savez(dest,owners=owners,offsets=offsets,targets=np.concatenate(neighbors))


def audit_profiles(path,zipper,out):
    with np.load(outside_repo(out)/'lists.npz') as f:
        lengths = dict(zip(f['owners'],np.diff(f['offsets'])))
    matches = []
    for _,raw in archive_files(zipper,path,'dataset_tweego/users'):
        profile = json.loads(raw)
        if profile['id'] in lengths:
            n = lengths.pop(profile['id'])
            matches.append([n,profile['friends_count'],profile['followers_count']])
    if lengths:
        raise ValueError('Missing profiles for archived lists')
    values = np.asarray(matches)
    for i,field in enumerate(('friends_count','followers_count'),1):
        difference = abs(values[:,0]-values[:,i])
        print(field,'exact, within 10%, total',sum(difference==0),
              sum(difference<=.1*values[:,i]),len(values))


if __name__=='__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('path',type=Path)
    parser.add_argument('--zipper',default='7z')
    parser.add_argument('--out',type=Path,default=PRIVATE/'following-v1')
    parser.add_argument('--audit-profiles',action='store_true')
    args = parser.parse_args()
    action = audit_profiles if args.audit_profiles else index
    action(args.path,args.zipper,args.out)
