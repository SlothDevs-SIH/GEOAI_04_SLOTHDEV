# Test report

Commit `fa07eea`. Every number comes from a raw run file in `eval/test_runs/`; regenerate this report with `python scripts/build_test_summary.py`.

**432 distinct automated tests and checks, 0 failing.** The black-box API suite was also run against the Docker image and against the live site; those runs repeat the same checks on another target, so they are listed but not added to the total.

| Suite | Tool | Tests | Passed | What it covers | Rerun |
|---|---|---:|---:|---|---|
| Website: unit and component tests | Vitest + Testing Library | 128 | 128 | 18 test files: pages, map helpers, sensitivity maths, filters, report card | `cd web && npx vitest run` |
| API: black-box system test, local server | scripts/system_test.py | 287 | 287 | health, every demo scene and export, bad input and attacks, CORS, radar and optical uploads, 6 parallel jobs, 240-request load test, 6 real Sentinel-2 archive lookups and live analyses in 3 detector modes | `python scripts/system_test.py http://127.0.0.1:8010 --live` |
| API and site: read-only system test against the live deployment | scripts/system_test.py | 235 | 235 | health, every demo scene and export, bad input, CORS, run on https://geoai04.onrender.com | `python scripts/system_test.py https://geoai04.onrender.com --groups health,demos,errors,cors` |
| Deep (BIT) mode through the whole engine | scripts/deep_integration_check.py | 11 | 11 | 11 real 0.5 m image pairs analysed like an upload; F1 0.894, IoU 0.808 (an integration check, not an accuracy claim) | `python scripts/deep_integration_check.py` |
| Security and secrets | git history scan, npm audit, pip-audit | 6 | 6 | secrets in git history, tracked env files, committed weights, npm audit (production), pip-audit; npm audit also reports {'moderate': 1, 'critical': 2} in the test runner (dev only, not shipped) | `see docs/TEST_REPORT.md` |

## Real-data experiments (not unit tests)

| What | Size |
|---|---|
| Demo scenes re-fetched and re-run, published numbers reproduced exactly | 3 of 3 (3,083 to 22, 2,185 to 265, 6,830 to 475) |
| Regions checked by eye against the live archive | 2 regions (Delhi NCR, Jaipur, Chennai, Kochi, Guwahati, Bengaluru) |
| OSCD held-out test locations (learned model F1 0.54, rules 0.38, naive 0.24) | 10 cities |
| LEVIR-CD test split (BIT, F1 0.90) | 128 image pairs |
| Sen1Floods11 expert-labelled flood chips (radar) | 446 chips, 11 countries; Bolivia held out |
| Evaluation scripts re-run and compared with the committed results | ablation, learned false alarms and results assembly: identical except timings |

## Defects the testing found and that were fixed (9)

1. Accessibility: white text on the orange and gold priority chips (2.5:1 contrast) and horizontally scrolling tables that a keyboard could not reach
2. Accessibility: critical-priority chip text was below the 4.5:1 contrast ratio in the dark theme
3. Deep (BIT) mode removed every house-sized change because a size filter meant for 10 m pixels was applied at 0.5 m
4. The area-analysis request accepted a before date that was not earlier than the after date and failed later inside the job
5. The sensitivity-slider data file was a 404 for live analyses, so the slider could not load on a user's own area
6. A NUL byte in a file URL crashed the server with a 500 on Linux (found only by testing the Docker container)
7. The Assam radar demo had no audit-trail file although the page links to it
8. The PDF report crashed when an analysis found zero changes
9. A new script failed the lint check (unused and misplaced imports)

## What was NOT tested (say this plainly if asked)

- NASA OPERA live 2026 radar data (no Earthdata token), so the radar before/after claim rests on one 2024 Planetary Computer event and the 2016 Assam chips
- Real phones and real screen readers: only automated checks (axe-core, 390 px and 1280 px browser widths) were run
- Load beyond a small test: 240 requests at 24 in parallel on one server, and 6 simultaneous analyses, not hundreds of users
- GPU training: the learned model was trained once by the team; the tests check the exported ONNX model, not retraining
- Deep (BIT) mode inside the Docker image (torch is not installed there, so it correctly reports 'not available')
- Analyses of areas larger than 6 km on the free host (refused by design; tiling is not built)
- Web unit-test coverage was last measured at 74.6% of lines on the earlier 51-test suite and has not been re-measured

## Notes

- ablation re-run matched the committed file
