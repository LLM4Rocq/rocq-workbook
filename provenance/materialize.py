#!/usr/bin/env python3
"""Materialize the 10,000 Rocq .v files from rocq_workbook_10k.jsonl.

Each .v = rocq_imports + rocq_preamble + rocq_statement + (rocq_proof or `Proof. Admitted.`),
which reproduces a file that compiles with `coqc` (verified: 10,000/10,000 type-check).

Usage:
    python materialize.py                 # reads ./rocq_workbook_10k.jsonl, writes ./v/<name>.v
    python materialize.py DATASET OUTDIR  # custom paths

Run from the dataset root (the directory containing rocq_workbook_10k.jsonl), or pass paths.
"""
import json, os, sys

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)  # provenance/ -> dataset root
    dataset = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "rocq_workbook_10k.jsonl")
    outdir  = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "v")
    os.makedirs(outdir, exist_ok=True)

    n = 0
    for line in open(dataset, encoding="utf-8"):
        r = json.loads(line)
        imports  = r.get("rocq_imports", "") or ""
        preamble = r.get("rocq_preamble", "") or ""
        stmt     = r.get("rocq_statement", "") or ""
        proof    = r.get("rocq_proof", "") if (r.get("rocq_proved") and (r.get("rocq_proof") or "").strip()) else "Proof. Admitted."
        # header carries no free text (avoids `*)` in notes closing the comment early)
        header = (f"(* {r['name']} | domain={r.get('domain')}/{r.get('difficulty')} "
                  f"| rocq_proved={bool(r.get('rocq_proved'))} | from rocq_workbook_10k.jsonl *)\n")
        body = header + imports + "\n"
        if preamble.strip():
            body += preamble + "\n"
        body += "\n" + stmt + "\n" + proof + "\n"
        with open(os.path.join(outdir, r["name"] + ".v"), "w", encoding="utf-8") as f:
            f.write(body)
        n += 1
    print(f"materialized {n} .v files -> {outdir}")

if __name__ == "__main__":
    main()
