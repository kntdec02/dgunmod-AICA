#!/usr/bin/env python3
"""Verify and replay frozen synthetic receipts; only runs known local fixture code."""
import argparse,base64,hashlib,io,json,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath

ROOT=Path(__file__).resolve().parent


def sha(raw):return hashlib.sha256(raw).hexdigest()


def unpack(destination):
    meta=json.loads((ROOT/"bundle-manifest.json").read_text())
    raw=base64.b64decode(b"".join(b"".join((ROOT/n).read_bytes() for n in meta["parts"]).split()),validate=True)
    if sha(raw)!=meta["zip_sha256"]:raise ValueError("archive digest differs")
    expected=meta["files"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or set(names)!=set(expected):
            raise ValueError("archive membership differs")
        for entry in z.infolist():
            n=entry.filename;p=PurePosixPath(n)
            if (p.is_absolute() or ".." in p.parts or str(p)!=n or "\\" in n or
                p.parts[0] not in {"trial","base","repaired"} or entry.is_dir() or
                entry.file_size>1000000):
                raise ValueError("invalid fixture path or size")
            value=z.read(entry)
            if sha(value)!=expected[n]:raise ValueError("fixture digest differs: "+n)
            out=destination.joinpath(*p.parts)
            out.parent.mkdir(parents=True,exist_ok=True)
            with out.open("xb") as f:f.write(value)
    for name in ("FOLIO_PRIOR.md","PROTOCOL.md","PAIRS.json","FROZEN.json","RESULTS.json","RESULTS.md"):
        if (ROOT/name).read_bytes()!=(destination/"trial"/name).read_bytes():
            raise ValueError("readable trial record disagrees: "+name)
    return meta


def replay(d):
    meta=unpack(d);t=d/"trial";b=d/"base";f=d/"repaired"
    for name,args in (("lock.py",["check","--base",str(b),"--fixed",str(f)]),
                      ("test_controls.py",[str(b),str(f),"-v"]),
                      ("replay_results.py",["--base",str(b),"--fixed",str(f),"--check"])):
        subprocess.run([sys.executable,"-B",name,*args],cwd=t,check=True)
    print("Verified archive members:",len(meta["files"]))
    print("Historical reader runs are not rerun; P3D blocked execution remains not run.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--extract",type=Path)
    a=p.parse_args()
    if a.extract:
        a.extract.mkdir(parents=True,exist_ok=False);m=unpack(a.extract);print("Extracted",len(m["files"]),"verified files")
    else:
        with tempfile.TemporaryDirectory(prefix="aica-rainframe-") as d:replay(Path(d))
