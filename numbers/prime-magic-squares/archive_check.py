"""Validate the downloaded archives in squares/. No third-party packages.
Usage: python archive_check.py [one.zip ...]
The C++ programs check the mathematics. This script only checks the files.
"""
from hashlib import sha256
from pathlib import Path
import csv
from sys import argv
from zipfile import ZipFile

def digest(stream):
    h=sha256()
    while chunk:=stream.read(1024*1024):
        h.update(chunk)
    return h.hexdigest()

def need(valid,message):
    if not valid:
        raise ValueError(message)

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    with (root/'manifest.csv').open(newline='',encoding='ascii') as f:
        expected={row['file']:row for row in csv.DictReader(f)}
    paths=[Path(s) for s in argv[1:]] or [root/'squares'/k for k in expected]
    need(len(paths)>0,'No files')
    for p in paths:
        r=expected[p.name]
        with p.open('rb') as z:
            need(digest(z)==r['zip_sha256'],'Archive mismatch '+p.name)
        label=p.stem
        with ZipFile(p) as z:
            need(z.namelist()==[label+'.msq'],'Archive contents')
            with z.open(label+'.msq')as f:
                need(digest(f)==r['msq_sha256'],'Square mismatch '+label)
        print('File OK',p.name)
