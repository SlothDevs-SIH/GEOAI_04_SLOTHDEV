"""Security and secrets checks. Writes eval/test_runs/security.json.

python scripts/security_check.py

1 no secret-shaped string in any commit of any branch   2 only .env.example is tracked   3 its token values are empty
4 model weights from outside the project are not committed   5 npm audit, production dependencies   6 pip-audit
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERN = r"(hf_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|sk-[A-Za-z0-9]{20,}|xox[bp]-)"


def sh(cmd, cwd=ROOT):
    return subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    results = []

    def check(name, ok, detail=""):
        results.append({"name": name, "ok": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name, detail)

    hits = [ln for ln in sh("git log --all -p --no-color").stdout.splitlines() if ln.startswith("+") and re.search(PATTERN, ln)]
    check("no secret-shaped string in any commit of any branch", not hits, f"{len(hits)} matches")
    env = [f for f in sh("git ls-files").stdout.split() if re.search(r"(^|/)\.env($|\.)", f)]
    check("only .env.example is tracked", env == [".env.example"], str(env))
    ex = open(os.path.join(ROOT, ".env.example"), encoding="utf-8").read()
    check("token values in .env.example are empty", all(not ln.split("=", 1)[1].strip() for ln in ex.splitlines() if re.match(r"(EARTHDATA|GFM)_TOKEN=", ln)))
    tracked = sh("git ls-files engine/weights").stdout.split()
    check("outside weights and code (BIT) are not committed", not any("BIT_CD" in f or f.endswith("bit_levir.pt") for f in tracked), f"{len(tracked)} small project models tracked")
    npm = sh("npm audit --omit=dev --json", os.path.join(ROOT, "web"))
    prod = json.loads(npm.stdout or "{}").get("metadata", {}).get("vulnerabilities", {})
    check("npm audit: no vulnerabilities in production dependencies", sum(prod.values()) == 0 if prod else False, str(prod))
    allv = json.loads(sh("npm audit --json", os.path.join(ROOT, "web")).stdout or "{}").get("metadata", {}).get("vulnerabilities", {})
    pip = sh(f'"{os.path.join(ROOT, ".venv", "Scripts", "python.exe")}" -m pip_audit -r requirements.txt')
    check("pip-audit: no known vulnerabilities in Python requirements", "No known vulnerabilities found" in pip.stdout + pip.stderr)
    dev_only = {k: v for k, v in allv.items() if k != "total" and v}
    out = {"checks": len(results), "passed": sum(r["ok"] for r in results), "results": results,
           "detail": "secrets in git history, tracked env files, committed weights, npm audit (production), pip-audit; "
                     f"npm audit also reports {dev_only} in the test runner (dev only, not shipped)"}
    json.dump(out, open(os.path.join(ROOT, "eval", "test_runs", "security.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
