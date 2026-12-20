"""Score the brief simplifier on briefs written after it was tuned (never used to change the code).

Run once and report the raw result; do not tune the simplifier on these briefs.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys

FILE = sys.argv[1] if len(sys.argv) > 1 else "eval/holdout_briefs.json"
# Score an exact earlier version instead of today's code, e.g. the frozen copy a round ran against:
#   BRIEF_JS=./eval/frozen/brief-round6.js python eval/run_holdout_briefs.py eval/holdout_briefs_round6.json
cases = json.loads((ROOT / FILE).read_text())
script = (
    "const {simplifyBrief}=require(process.env.BRIEF_JS || './docs/brief.js');"
    "const c=JSON.parse(require('fs').readFileSync(0,'utf8'));"
    "console.log(JSON.stringify(c.map(x=>simplifyBrief(x.text))));"
)
out = json.loads(subprocess.run(["node", "-e", script], cwd=ROOT, input=json.dumps(cases),
                                capture_output=True, text=True, check=True).stdout)
checked = passed = 0
for case, r in zip(cases, out):
    for key, want in case.get("expect", {}).items():
        got = r["facts"][key]
        ok = got == want
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: {key} want={want!r} got={got!r}")
    # Content checks (round 5 on): each listed piece must appear in the fact, whatever its wording;
    # an empty list means the fact must be "not found".
    for key, pieces in case.get("expect_contains", {}).items():
        got = r["facts"][key]
        ok = (got is None) if not pieces else (got is not None and all(p.lower() in got.lower() for p in pieces))
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: {key} contains {pieces!r} got={got!r}")
    if "expect_due_date" in case:
        ok = r["dueDate"] == case["expect_due_date"]
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: plan date want={case['expect_due_date']!r} got={r['dueDate']!r}")
    if case.get("expect_easier"):
        ok = r["after"]["ease"] > r["before"]["ease"]
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: reading ease {r['before']['ease']} -> {r['after']['ease']}, want easier")
    if "expect_min_steps" in case:
        ok = len(r["steps"]) >= case["expect_min_steps"]
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: checklist has {len(r['steps'])} steps, want >= {case['expect_min_steps']}")
    if "expect_warning" in case:
        want = case["expect_warning"]
        ok = (not r["warnings"]) if want is None else any(want in w.lower() for w in r["warnings"])
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: watch out {'empty' if want is None else 'mentions ' + repr(want)} -> {r['warnings']}")
    print(f"      steps={len(r['steps'])} warnings={len(r['warnings'])} ease {r['before']['ease']}->{r['after']['ease']}")
print(f"\n{passed} of {checked} checks passed on {len(cases)} unseen briefs ({FILE})")
