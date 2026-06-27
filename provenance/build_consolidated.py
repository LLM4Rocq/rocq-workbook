import json,glob,re,os,collections
ROOT="/Users/gbaudart/Project/llm4rocq/rocq-workbook"
name_re=re.compile(r"(lean_workbook[A-Za-z0-9_]*)")
orig=json.load(open(f"{ROOT}/lean_workbook.json"))
obn={}
for d in orig:
    m=name_re.search(d.get("formal_statement","") or "")
    if m: obn.setdefault(m.group(1),d)
gp=json.load(open(f"{ROOT}/rocq/full/goedel_proofs.json"))

TAG2DOM={"inequality":"inequality","cauchy-schwarz":"inequality","am-gm":"inequality","number_theory":"number_theory","modular_arithmetic":"number_theory","divisibility":"number_theory","prime":"number_theory","factorization":"number_theory","trigonometry":"trigonometry","calculus":"calculus_analysis","limit":"calculus_analysis","series":"calculus_analysis","real_analysis":"calculus_analysis","continuous_function":"calculus_analysis","derivative":"calculus_analysis","integral":"calculus_analysis","exponential":"calculus_analysis","logarithm":"calculus_analysis","combinatorics":"combinatorics_prob","combination":"combinatorics_prob","probability":"combinatorics_prob","binomial_theorem":"combinatorics_prob","function":"functional_eq","functional_equation":"functional_eq","sequence":"sequences","recurrence":"sequences","sequence_and_series":"sequences","equation":"equation_solving","geometry":"geometry","linear_algebra":"linalg","matrix":"linalg","set_theory":"logic_other","logic":"logic_other","polynomial":"algebra","algebra":"algebra","identity":"algebra"}
def kw_domain(f,nl):
    t=(f+" "+nl).lower()
    if "sin" in t or "cos" in t or "tan" in t: return "trigonometry"
    if re.search(r"\b(prime|nat\.gcd|dvd|%|mod|coprime|factorial)\b",t) or "∣" in f: return "number_theory"
    if "deriv" in t or "∫" in t or "tendsto" in t or "filter" in t or "∑" in t or "∏" in t: return "calculus_analysis"
    if "choose" in t or "factorial" in t or "card" in t: return "combinatorics_prob"
    if "≤" in f or "≥" in f or "<" in f or ">" in f: return "inequality"
    if "↔" in f or ("∀" in f and "f " in f): return "functional_eq"
    return "algebra"
def domain_of(d):
    for t in (d.get("tags") or []):
        if t in TAG2DOM: return TAG2DOM[t]
        if str(t).lower() in TAG2DOM: return TAG2DOM[str(t).lower()]
    return kw_domain(d.get("formal_statement","") or "",d.get("natural_language_statement","") or "")
def cx(f):
    f=f or ""; return len(f)+6*len(re.findall(r"[∀∃∑∏∫→↔≤≥<>+\-*/^]",f))

records=[]
for l in open(f"{ROOT}/rocq/full/bulk_statements.jsonl"):
    o=json.loads(l); o["_track"]="bulk"; records.append(o)
for f in sorted(glob.glob(f"{ROOT}/rocq/workbook/batch_*.jsonl")):
    for l in open(f):
        o=json.loads(l); o["_track"]="workbook"; records.append(o)
assert len(records)==10000, len(records)

scores=sorted(cx(obn.get(r["name"],{}).get("formal_statement","")) for r in records)
e_thr=scores[int(0.1782*len(scores))]; h_thr=scores[int((1-0.1722)*len(scores))]
def difficulty_of(name):
    c=cx(obn.get(name,{}).get("formal_statement",""))
    return "easy" if c<=e_thr else ("hard" if c>=h_thr else "medium")

def lean_proof_fields(name):
    d=obn.get(name,{}); p=d.get("proof")
    orig_list=[str(x) for x in p if str(x).strip()] if isinstance(p,list) and p else []
    if orig_list: return orig_list[0], orig_list, "orig", ""
    if name in gp:
        full=gp[name]; idx=full.find(":= by")
        body=full[idx+5:].strip() if idx>=0 else full
        return body, [body], "goedel", full
    return "", [], "", ""

# authoritative rocq proof from the verified .v: the MAIN theorem's proof block.
# (.v files may contain helper/counterexample lemmas with their own Qed BEFORE the
#  main `Theorem <name>`, so anchor on the name, not the first Proof. in the file.)
def rocq_proof_from_vfile(vf, name):
    p=os.path.join(ROOT,vf)
    if not os.path.exists(p): return "", False
    txt=open(p).read()
    m=re.search(r"(?:Theorem|Lemma|Definition|Example)\s+"+re.escape(name)+r"\b", txt)
    if not m: return "", False
    pm=re.search(r"Proof\.(.*?)(Qed|Defined|Admitted)\.", txt[m.end():], re.DOTALL)
    if pm and pm.group(2) in ("Qed","Defined"):
        return ("Proof."+pm.group(1)+pm.group(2)+".").strip(), True
    return "", False

out=[]
for r in records:
    n=r["name"]; d=obn.get(n,{})
    lp, lp_all, lp_src, lp_full = lean_proof_fields(n)
    rocq_proof, rocq_is_proved = rocq_proof_from_vfile(r.get("vfile",""), n)
    rec={
        "name":n,
        "natural_language_statement":d.get("natural_language_statement",""),
        "lean_statement":d.get("formal_statement",""),
        "lean_proof":lp,"lean_proof_source":lp_src,"lean_proofs":lp_all,
        "lean_proof_full_file":lp_full,"lean_has_proof":bool(lp),
        "tags":d.get("tags"),"answer":d.get("answer",""),"split":d.get("split",""),
        "domain":domain_of(d) if d else r.get("domain"),"difficulty":difficulty_of(n),
        "rocq_imports":r.get("imports",""),"rocq_preamble":r.get("preamble",""),
        "rocq_statement":r.get("statement",""),
        "rocq_proof":rocq_proof,"rocq_proved":rocq_is_proved,
        "rocq_library":r.get("library",""),"rocq_faithful":r.get("faithful",""),
        "rocq_faithfulness_note":r.get("faithfulness_note",""),"rocq_vfile":r.get("vfile",""),
        "rocq_track":r["_track"],"is_replacement":bool(r.get("replacement")),"audit_fixed":bool(r.get("audit_fixed")),
    }
    out.append(rec)

with open(f"{ROOT}/rocq/rocq_workbook_10k.jsonl","w") as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+"\n")
print("wrote",len(out),"-> rocq/rocq_workbook_10k.jsonl")
print("rocq statements:",sum(1 for r in out if r["rocq_statement"]),"| rocq proofs:",sum(1 for r in out if r["rocq_proved"]))
print("lean statements:",sum(1 for r in out if r["lean_statement"]),"| lean proofs:",sum(1 for r in out if r["lean_has_proof"]))
# QC: every rocq_proved proof ends in Qed/Defined
bad=[r["name"] for r in out if r["rocq_proved"] and not r["rocq_proof"].rstrip().endswith(("Qed.","Defined."))]
print("rocq_proved with malformed proof:",len(bad))
# cross-check vs status=proved in source
src_proved=set()
for l in open(f"{ROOT}/rocq/full/bulk_statements.jsonl"):
    o=json.loads(l);  src_proved.add(o["name"]) if o.get("status")=="proved" else None
for f in sorted(glob.glob(f"{ROOT}/rocq/workbook/batch_*.jsonl")):
    for l in open(f):
        o=json.loads(l); src_proved.add(o["name"]) if o.get("status")=="proved" else None
now_proved=set(r["name"] for r in out if r["rocq_proved"])
print("status=proved in source:",len(src_proved),"| rocq_proved in output:",len(now_proved),"| diff:",len(src_proved^now_proved))
