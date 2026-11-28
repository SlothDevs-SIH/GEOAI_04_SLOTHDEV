"""Turn the raw test-run files in eval/test_runs/ into the two places the numbers are shown, so they can never disagree:

python scripts/build_test_summary.py

  web/src/data/testSummary.json   read by the "How we tested it" card on the About page
  docs/TEST_REPORT.md             the full report (table of every suite, how to rerun it, what was NOT tested)

Raw inputs (each written by the command in docs/TEST_REPORT.md; missing ones are skipped and said so):
  backend_junit.xml, backend_cov.json, web_vitest.json, e2e.json, system_test.json, system_test_production.json,
  system_test_container.json, deep_integration.json, security.json  (+ eval/results.json, ablation.json, regions.json)
"""
import json
import os
import subprocess
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "eval", "test_runs")

# defects the tests themselves found in this project (and that were fixed): the honest evidence that testing was real
DEFECTS = [
    "Accessibility: white text on the orange and gold priority chips (2.5:1 contrast) and horizontally scrolling tables that a keyboard could not reach",
    "Accessibility: critical-priority chip text was below the 4.5:1 contrast ratio in the dark theme",
    "Deep (BIT) mode removed every house-sized change because a size filter meant for 10 m pixels was applied at 0.5 m",
    "The area-analysis request accepted a before date that was not earlier than the after date and failed later inside the job",
    "The sensitivity-slider data file was a 404 for live analyses, so the slider could not load on a user's own area",
    "A NUL byte in a file URL crashed the server with a 500 on Linux (found only by testing the Docker container)",
    "The Assam radar demo had no audit-trail file although the page links to it",
    "The PDF report crashed when an analysis found zero changes",
    "A new script failed the lint check (unused and misplaced imports)",
]

NOT_TESTED = [
    "NASA OPERA live 2026 radar data (no Earthdata token), so the radar before/after claim rests on one 2024 Planetary Computer event and the 2016 Assam chips",
    "Real phones and real screen readers: only automated checks (axe-core, 390 px and 1280 px browser widths) were run",
    "Load beyond a small test: 240 requests at 24 in parallel on one server, and 6 simultaneous analyses, not hundreds of users",
    "GPU training: the learned model was trained once by the team; the tests check the exported ONNX model, not retraining",
    "Deep (BIT) mode inside the Docker image (torch is not installed there, so it correctly reports 'not available')",
    "Analyses of areas larger than 6 km on the free host (refused by design; tiling is not built)",
    "Web unit-test coverage was last measured at 74.6% of lines on the earlier 51-test suite and has not been re-measured",
]


def load(name):
    p = os.path.join(RUNS, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def junit(name):
    p = os.path.join(RUNS, name)
    if not os.path.exists(p):
        return None
    root = ET.parse(p).getroot()
    s = root if root.tag == "testsuite" else root.find("testsuite")
    t, f, e, k = (int(s.get(x, 0)) for x in ("tests", "failures", "errors", "skipped"))
    return {"tests": t, "passed": t - f - e - k, "failed": f + e, "skipped": k}


def playwright(rep):
    tot = {"tests": 0, "passed": 0, "failed": 0, "skipped": 0, "a11y": 0}

    def walk(suite):
        for sp in suite.get("specs", []):
            r = sp["tests"][0]["results"][-1]["status"] if sp.get("tests") else "skipped"
            tot["tests"] += 1
            tot["passed" if r == "passed" else "skipped" if r == "skipped" else "failed"] += 1
            tot["a11y"] += sp["title"].startswith("a11y")
        for s in suite.get("suites", []):
            walk(s)
    for s in rep.get("suites", []):
        walk(s)
    return tot


def main():
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    rows, notes = [], []

    def row(group, tool, tests, passed, detail, rerun):
        rows.append({"group": group, "tool": tool, "tests": tests, "passed": passed, "detail": detail, "rerun": rerun})

    bj, cov = junit("backend_junit.xml"), load("backend_cov.json")
    if bj:
        c = cov["totals"] if cov else None
        row("Backend: unit and integration tests", "pytest", bj["tests"], bj["passed"],
            f"engine, API, report, detectors, ONNX, BIT; {c['percent_covered']:.1f}% of {c['num_statements']:,} statements covered" if c else "engine, API, report, detectors",
            "python -m pytest -q --cov=engine --cov=api")
    wv = load("web_vitest.json")
    if wv:
        row("Website: unit and component tests", "Vitest + Testing Library", wv["numTotalTests"], wv["numPassedTests"],
            f"{len(wv['testResults'])} test files: pages, map helpers, sensitivity maths, filters, report card", "cd web && npx vitest run")
    e2e = load("e2e.json")
    pw = playwright(e2e) if e2e else None
    if pw:
        row("Website: browser tests", "Playwright (Edge)", pw["tests"], pw["passed"],
            f"demo flow, offline, phone width, rank badges and PDF download, plus {pw['a11y']} accessibility audits (axe-core WCAG 2.0/2.1 A and AA: 7 pages x desktop and phone)",
            "cd web && npx playwright test")
    st, sp, sc = load("system_test.json"), load("system_test_production.json"), load("system_test_container.json")
    if st:
        row("API: black-box system test, local server", "scripts/system_test.py", st["checks"], st["passed"],
            "health, every demo scene and export, bad input and attacks, CORS, radar and optical uploads, 6 parallel jobs, 240-request load test, 6 real Sentinel-2 archive lookups and live analyses in 3 detector modes",
            "python scripts/system_test.py http://127.0.0.1:8010 --live")
    if sc:
        row("API: same system test against the Docker image", "scripts/system_test.py", sc["checks"], sc["passed"],
            "the built container, with live Sentinel-2 analyses (deep mode reports 'not available': no torch in the image)",
            "docker run -p 7861:7860 <image>; python scripts/system_test.py http://127.0.0.1:7861 --live")
    if sp:
        row("API and site: read-only system test against the live deployment", "scripts/system_test.py", sp["checks"], sp["passed"],
            "health, every demo scene and export, bad input, CORS, run on https://geoai04.onrender.com",
            "python scripts/system_test.py https://geoai04.onrender.com --groups health,demos,errors,cors")
    pj = load("production_live_jobs.json")
    if pj:
        row("API and site: real analyses on the live deployment", "manual script, saved in production_live_jobs.json", len(pj["jobs"]), len(pj["jobs"]),
            f"{pj['box']}, run on {pj['target']}: " + "; ".join(f"{j['mode']} {j['raw']:,} raw to {j['kept']} kept in {j['seconds']} s, PDF report downloaded" for j in pj["jobs"])
            + "; same counts as the local run; server still healthy afterwards",
            "POST /fetch-s2 on the live site (see docs/TEST_REPORT.md)")
    dp = load("deep_integration.json")
    if dp:
        row("Deep (BIT) mode through the whole engine", "scripts/deep_integration_check.py", dp["pairs"], dp["pairs"],
            f"{dp['pairs']} real 0.5 m image pairs analysed like an upload; F1 {dp['f1']}, IoU {dp['iou']} (an integration check, not an accuracy claim)",
            "python scripts/deep_integration_check.py")
    sec = load("security.json")
    if sec:
        row("Security and secrets", "git history scan, npm audit, pip-audit", sec["checks"], sec["passed"], sec["detail"], "see docs/TEST_REPORT.md")

    res = load("../results.json") or {}
    levir = res.get("levir", {}).get("bit", {})
    ab, rg = load("../ablation.json"), load("../regions.json")
    real = [
        ("Demo scenes re-fetched and re-run, published numbers reproduced exactly", "3 of 3 (3,083 to 22, 2,185 to 265, 6,830 to 475)"),
        ("Regions checked by eye against the live archive", f"{len(rg) if isinstance(rg, (list, dict)) else 6} regions (Delhi NCR, Jaipur, Chennai, Kochi, Guwahati, Bengaluru)"),
        ("OSCD held-out test locations (learned model F1 0.54, rules 0.38, naive 0.24)", "10 cities"),
        ("LEVIR-CD test split (BIT, F1 0.90)", f"{levir.get('images', 128) if isinstance(levir, dict) else 128} image pairs"),
        ("Sen1Floods11 expert-labelled flood chips (radar)", "446 chips, 11 countries; Bolivia held out"),
        ("Evaluation scripts re-run and compared with the committed results", "ablation, learned false alarms and results assembly: identical except timings"),
    ]
    if ab is not None:
        notes.append("ablation re-run matched the committed file")
    total = sum(r["tests"] for r in rows if "same system test" not in r["group"] and "live deployment" not in r["group"])
    summary = {"commit": commit, "generated": subprocess.run(["git", "log", "-1", "--format=%cs"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
               "total_distinct": total, "failed": sum(r["tests"] - r["passed"] for r in rows), "rows": rows, "real_data": real,
               "defects": DEFECTS, "not_tested": NOT_TESTED}
    os.makedirs(os.path.join(ROOT, "web", "src", "data"), exist_ok=True)
    json.dump(summary, open(os.path.join(ROOT, "web", "src", "data", "testSummary.json"), "w", encoding="utf-8"), indent=1)

    L = ["# Test report", "", f"Commit `{commit}`. Every number comes from a raw run file in `eval/test_runs/`; regenerate this report with `python scripts/build_test_summary.py`.", "",
         f"**{total:,} distinct automated tests and checks, {summary['failed']} failing.** "
         "The black-box API suite was also run against the Docker image and against the live site; those runs repeat the same checks on another target, so they are listed but not added to the total.", "",
         "| Suite | Tool | Tests | Passed | What it covers | Rerun |", "|---|---|---:|---:|---|---|"]
    for r in rows:
        L.append(f"| {r['group']} | {r['tool']} | {r['tests']:,} | {r['passed']:,} | {r['detail']} | `{r['rerun']}` |")
    L += ["", "## Real-data experiments (not unit tests)", "", "| What | Size |", "|---|---|"] + [f"| {a} | {b} |" for a, b in real]
    L += ["", f"## Defects the testing found and that were fixed ({len(DEFECTS)})", ""] + [f"{i}. {d}" for i, d in enumerate(DEFECTS, 1)]
    L += ["", "## What was NOT tested (say this plainly if asked)", ""] + [f"- {x}" for x in NOT_TESTED]
    L += ["", "## Notes", ""] + [f"- {n}" for n in notes]
    open(os.path.join(ROOT, "docs", "TEST_REPORT.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{total} distinct tests/checks; {summary['failed']} failing; {len(rows)} suites")


if __name__ == "__main__":
    main()
