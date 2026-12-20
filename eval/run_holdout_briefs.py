"""Score the brief simplifier on briefs written after it was tuned (never used to change the code).

Run once and report the raw result; do not tune the simplifier on these briefs.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys

FILE = sys.argv[1] if len(sys.argv) > 1 else "eval/holdout_briefs.json"
cases = json.loads((ROOT / FILE).read_text())
script = (
    "const {simplifyBrief}=require('./docs/brief.js');"
    "const c=JSON.parse(require('fs').readFileSync(0,'utf8'));"
    "console.log(JSON.stringify(c.map(x=>simplifyBrief(x.text))));"
)
out = json.loads(subprocess.run(["node", "-e", script], cwd=ROOT, input=json.dumps(cases),
                                capture_output=True, text=True, check=True).stdout)
checked = passed = 0
for case, r in zip(cases, out):
    for key, want in case["expect"].items():
        got = r["facts"][key]
        ok = got == want
        checked += 1
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: {key} want={want!r} got={got!r}")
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
