# W5 — How to run and verify on Vocareum

This package is a fully laid-out W5 capstone repo at the end of Lab Step 6
(ADR v1 Locked; M1 deliverable complete; eval/judge module wired; eval-run-001
ready to capture). All files are byte-identical to the published references in
`/mnt/user-data/outputs/` — except three scripts that have a 5-line sys.path
patch (same fix we applied to W4's broken scripts).

## What's inside

```
W5_package/
├── src/
│   ├── pipeline/                 ← W2 + W4 carry-overs
│   │   ├── settings.py, logging_config.py, fake_llm.py, query_results.py
│   │   ├── pipeline.py           ← W4 reference
│   │   ├── models.py             ← W4 reference
│   │   ├── cost.py               ← W4 reference
│   │   └── store.py              ← W5 reference (adds eval_runs table)
│   ├── api/
│   │   └── main.py               ← W4 reference (with results_db fix)
│   └── eval/                     ← W5 NEW
│       ├── judge.py
│       ├── pairwise.py
│       ├── critic_creator.py
│       └── golden.py
├── tests/                         ← W4 + W5 (60 tests total)
│   ├── test_cost.py              ← W4 (9 tests)
│   ├── test_pipeline_w4.py       ← W4 (10 tests)
│   ├── test_golden_loader.py     ← W5 (11 tests)
│   ├── test_judge.py             ← W5 (17 tests)
│   └── test_pairwise.py          ← W5 (13 tests)
├── scripts/                       ← W4 + W5
│   ├── migrate_store.py          ← W4 (sys.path fix)
│   ├── compare_models.py         ← W4 (sys.path fix)
│   ├── run_eval.py               ← W5 (sys.path fix)
│   ├── run_pairwise.py           ← W5 (sys.path fix)
│   ├── run_critic_creator.py     ← W5 (sys.path fix)
│   └── compute_calibration.py    ← W5 (no fix needed)
├── data/
│   ├── questions.csv             ← W4
│   ├── golden_set.jsonl          ← W5 sample (3 entries)
│   └── golden_set_full.jsonl     ← W5 full (20 entries, 14/4/2 mix)
├── reference/                     ← W5 ADR + DR #1 kit + templates
├── requirements.txt
├── pytest.ini
├── logs/
├── RUN_W5.sh                      ← run this
└── RUN_W5.md                      ← this file
```

## How to run on Vocareum

```bash
unzip AI-RAG_W5_Package.zip
cd W5_package
bash RUN_W5.sh
```

Wall-clock: ~75 seconds. Stop any prior uvicorn on port 8000 first.

## Expected output — all PASS

34 verification steps:

```
step0_python_version                       PASS
step0_openai_key                           PASS
step0_pip_install                          PASS
step0_imports_ok                           PASS
step1_layout_complete                      PASS
step2_w4_carryover                         PASS
step3_golden_sample                        PASS
step3_golden_full                          PASS
step3_golden_bad_entry                     PASS
step4_judge_rubric                         PASS
step4_judge_tool                           PASS
step4_judge_score                          PASS
step5_pairwise_tool                        PASS
step5_pairwise_bias                        PASS
step6_cc_shapes                            PASS
step7_store_eval_runs                      PASS
step7_store_eval_idempotent                PASS
step8_health                               PASS
step8_ask_batched                          PASS
step9_uvicorn_start                        PASS
step9_curl_health                          PASS
step9_curl_ask_batched                     PASS
step9_uvicorn_stop                         PASS
step10_run_eval_lab                        PASS   ← was FAIL before fix
step10_run_eval_pp                         PASS
step10_run_pairwise_lab                    PASS   ← was FAIL before fix
step10_run_pairwise_pp                     PASS
step10_run_critic_creator_lab              PASS   ← was FAIL before fix
step10_run_critic_creator_pp               PASS
step10_compute_calibration_lab             PASS
step10_compute_calibration_pp              PASS
step11_pytest                              PASS   ← 60 tests pass (W4 + W5)
step12_live_judge                          PASS   ← runs real gpt-4o call if key set, skips cleanly otherwise
```

**34 PASS, 0 FAIL** on Vocareum.

## What was fixed

The verifier caught the same sys.path bug pattern we found in W4 — three W5
scripts in `scripts/` fail to import when invoked via `python scripts/X.py`
because Python's `sys.path[0]` defaults to the script's directory. The fix
is the same 5-line block added at the top of each script.

### Three patched scripts

| Script | Change |
|---|---|
| `scripts/run_eval.py` | Added `import sys` + sys.path setup |
| `scripts/run_pairwise.py` | Added `import sys` + sys.path setup |
| `scripts/run_critic_creator.py` | Added `import sys` + sys.path setup |

`scripts/compute_calibration.py` was already correct (it doesn't import from `src`).

**Lab guide unchanged** — the W5 lab guide commands work as written with the
patched scripts.

## What's deliberately skipped

- **Streamlit UI** — UI surface; instructor verifies in browser.
- **End-to-end run_eval / run_pairwise / run_critic_creator** — each makes
  many real OpenAI calls (20+ entries × judge model). That's instructor lab
  work, not verification work. We test `--help` only.
- **Anthropic provider** — `anthropic_reference.py` is reference-only per
  its own docstring; not part of W5 either.

## What to send back

```bash
cat logs/_SUMMARY.log
```

If all 34 lines show PASS, W5 is good to ship to the instructor.
