#!/usr/bin/env python3
"""jpzip.py OUT.zip BASEDIR TOPFOLDER : zip BASEDIR/TOPFOLDER with UTF-8 file names (the UTF-8 flag set), so Japanese
names stay readable on Windows / Android / macOS."""
import os, sys, zipfile
out, base, top = sys.argv[1:4]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    root = os.path.join(base, top)
    z.writestr(zipfile.ZipInfo(top + '/'), b'')
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for d in dn:
            z.writestr(zipfile.ZipInfo(os.path.relpath(os.path.join(dp, d), base) + '/'), b'')
        for f in sorted(fn):
            p = os.path.join(dp, f)
            z.write(p, os.path.relpath(p, base))
for i in zipfile.ZipFile(out).infolist():
    assert i.flag_bits & 0x800 or i.filename.isascii(), i.filename
print(out)
