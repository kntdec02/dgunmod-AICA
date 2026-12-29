#!/usr/bin/env python3
"""One offline entry point. No model/network or target inputs; replay uses temporary synthetic rooms."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(*args):
    p = subprocess.run([sys.executable, "-B", *args], cwd=ROOT, text=True,
                       capture_output=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE":"1"})
    if p.returncode:
        raise RuntimeError(" ".join(args) + "\n" + p.stdout + p.stderr)
    return p.stdout, p.stderr


def local_links():
    links = 0
    for doc in sorted(ROOT.rglob("*.md")):
        if ".git" in doc.relative_to(ROOT).parts:
            continue
        for url in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)",doc.read_text(encoding="utf-8")):
            if "://" in url or url.startswith("#"):
                continue
            name, _, anchor = url.partition("#")
            target=(doc.parent/name).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                raise RuntimeError(f"{doc.relative_to(ROOT)}: missing local file {url}")
            if anchor.startswith("L"):
                m=re.fullmatch(r"L(\d+)(?:-L(\d+))?",anchor)
                if not m or not 1<=int(m[1])<=int(m[2] or m[1])<=len(target.read_text(encoding="utf-8").splitlines()):
                    raise RuntimeError("invalid line anchor: "+url)
            links+=1
    return links


def main():
    try:
        print("Local Markdown file/line links:", local_links())
        for args in (["aica.py","validate"],["aica.py","browse","--check"],["aica.py","browse-pages","--check"]):
            print(" ".join(args)+":", json.loads(run(*args)[0]))
        for fixture,reference in (("public-cases-v2.json","calibration-reference-v2.json"),
                                  ("public-cases-historic-labels-v2.json","historic-labels-replay-v2.json")):
            measured=json.loads(run("aica.py","bench","--cases",str(ROOT/"eval"/fixture))[0])
            if measured!=json.loads((ROOT/"eval"/reference).read_text()):
                raise RuntimeError("Calibration report differs; inspect before replacing the reference.")
        print("Two pinned qrels reports reproduce (new labels and historic-label comparison).")
        for path in ("tests","experiments/retrieval"):
            out,err=run("-m","unittest","discover","-s",path,"-v")
            print(path+":",next((line for line in err.splitlines() if line.startswith("Ran ")), "completed"),
                  err.splitlines()[-1])
        judgments = json.loads(run("eval/judgment/replay.py")[0])
        print("Judgment controls (exact, total):",
              {policy: {k: row["correct"] for k, row in groups.items()}
               for policy, groups in judgments.items()})
        for base in ("workflow_governance","workflow_challenge"):
            p=ROOT/"experiments"/"governance"
            out,_=run(str(p/(base+".py")))
            if out!=(p/(base+"_result.json")).read_text():
                raise RuntimeError(base+" replay does not match its saved result")
        print("Two governance result files reproduce byte-for-byte.")
        trial=json.loads(run("experiments/knowledge_storage.py")[0])
        if trial["cases_per_candidate"]!={k:30 for k in ("Text","IndexedText","Relational","QualGraph")}:
            raise RuntimeError("Storage coverage changed; inspect the new cases.")
        print("Storage controls:",trial["cases_per_candidate"],
              f"(same controls), {trial['scale']['observations']} synthetic observations")
        packing=json.loads(run("experiments/packet_packing.py")[0])
        print("Packing control at three cards:",packing["3"]["complete_topics"],"topics; omitted-facet counterexample replayed.")
        out,err=run("eval/rainframe/replay.py")
        print(out.strip())
        print("Rainframe coordinator controls:", next((line for line in err.splitlines() if line.startswith("Ran ")), "completed"),err.splitlines()[-1])
        return 0
    except (OSError,RuntimeError,ValueError,KeyError) as e:
        print("Verification failed:",e,file=sys.stderr)
        return 1


if __name__=="__main__":
    raise SystemExit(main())
