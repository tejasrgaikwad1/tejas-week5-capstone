#!/usr/bin/env bash
# ============================================================================
# RUN_W5.sh — Verifies W5 reference code on Vocareum.
#
# Verifies:
#   - golden.py (sample + full set validate; bad entry raises)
#   - judge.py (rubric prompt, JudgeScore, RATE_ANSWER_TOOL)
#   - pairwise.py (PAIRWISE_TOOL, PairwiseResult position-bias)
#   - critic_creator.py (Round + Trace shapes)
#   - W5 store extension (eval_runs table + save/query roundtrip)
#   - FastAPI carry-over from W4 (TestClient + real uvicorn)
#   - All four W5 scripts: dual-check (lab guide command + with PYTHONPATH=.)
#   - Pytest tests/ (62 W5 tests + W4 carry-overs)
#   - Optional: live gpt-4o judge call (if OPENAI_API_KEY set)
#
# Skipped:
#   - Streamlit UI (UI surface).
#   - End-to-end run of run_eval/run_pairwise/run_critic_creator (real API
#     calls × 20+ entries; that's the instructor's lab work).
# ============================================================================

set -u
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT" || exit 2

LOG_DIR="$ROOT/logs"
SUMMARY="$LOG_DIR/_SUMMARY.log"
UVICORN_PORT=8000
UVICORN_LOG="$LOG_DIR/_uvicorn_real.log"
UVICORN_PID_FILE="$LOG_DIR/_uvicorn.pid"

mkdir -p "$LOG_DIR"
rm -f "$LOG_DIR"/*.log "$UVICORN_PID_FILE"
rm -f "$ROOT/results.json" "$ROOT/results.db" "$ROOT/data/answers.db"
find "$ROOT" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null
find "$ROOT" -name '.pytest_cache' -type d -exec rm -rf {} + 2>/dev/null

cleanup() {
    if [ -f "$UVICORN_PID_FILE" ]; then
        local pid; pid=$(cat "$UVICORN_PID_FILE")
        kill "$pid" 2>/dev/null
        wait "$pid" 2>/dev/null
        rm -f "$UVICORN_PID_FILE"
    fi
}
trap cleanup EXIT INT TERM

{
    echo "W5 Verification Run"
    echo "==================="
    echo "Timestamp:    $(date -Iseconds)"
    echo "PWD:          $ROOT"
    echo "Python:       $(python --version 2>&1)"
    echo "Has API key:  $(python -c "import os; print(bool(os.getenv('OPENAI_API_KEY')))" 2>&1)"
    echo "Uvicorn port: $UVICORN_PORT"
    echo
    printf "%-48s  %-30s  %s\n" "STEP" "VERDICT" "DESCRIPTION"
    printf "%-48s  %-30s  %s\n" "----" "-------" "-----------"
} > "$SUMMARY"

run_step () {
    local step_id="$1"; local description="$2"; local expected_rc="$3"; local cmd="$4"
    local log_file="$LOG_DIR/${step_id}.log"
    {
        echo "STEP:        $step_id"
        echo "DESCRIPTION: $description"
        echo "EXPECTED RC: $expected_rc"
        echo "TIMESTAMP:   $(date -Iseconds)"
        echo "COMMAND:"; echo "$cmd" | sed 's/^/    /'
        echo "--- OUTPUT ---"
    } > "$log_file"
    bash -c "$cmd" >> "$log_file" 2>&1
    local rc=$?
    local verdict
    if [ "$expected_rc" = "any" ]; then verdict="DONE  (rc=$rc)"
    elif [ "$rc" = "$expected_rc" ]; then verdict="PASS"
    else verdict="FAIL  (rc=$rc, expected $expected_rc)"; fi
    echo "  [$verdict]  $step_id  —  $description"
    printf "%-48s  %-30s  %s\n" "$step_id" "$verdict" "$description" >> "$SUMMARY"
    { echo "--- END ---"; echo "EXIT_CODE: $rc"; echo "VERDICT:   $verdict"; } >> "$log_file"
}

# ===========================================================================
# Step 0 — Environment
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 0 — Environment"; echo "=========================================="

run_step "step0_python_version"   "Python version"                       0 \
    "python --version"

run_step "step0_openai_key"       "OPENAI_API_KEY present"               0 \
    "python -c \"import os; ok=bool(os.getenv('OPENAI_API_KEY')); print('OPENAI_API_KEY present:', ok); raise SystemExit(0 if ok else 1)\""

run_step "step0_pip_install"      "pip install -r requirements.txt"      0 \
    "pip install --break-system-packages -q -r requirements.txt"

run_step "step0_imports_ok"       "All required packages importable"     0 \
    "python -c \"import openai, pydantic, dotenv, httpx, fastapi, uvicorn, pytest, tiktoken; print('OK · fastapi', fastapi.__version__, '· tiktoken', tiktoken.__version__)\""

# ===========================================================================
# Step 1 — File layout
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 1 — Layout"; echo "=========================================="

run_step "step1_layout_complete"  "Every canonical W5 file at expected path"  0 \
    "for f in src/api/main.py src/pipeline/pipeline.py src/pipeline/models.py src/pipeline/cost.py src/pipeline/store.py src/eval/judge.py src/eval/pairwise.py src/eval/critic_creator.py src/eval/golden.py tests/test_judge.py tests/test_pairwise.py tests/test_golden_loader.py tests/test_cost.py tests/test_pipeline_w4.py scripts/run_eval.py scripts/run_pairwise.py scripts/run_critic_creator.py scripts/compute_calibration.py scripts/migrate_store.py scripts/compare_models.py data/golden_set.jsonl data/golden_set_full.jsonl; do
        if [ -f \"\$f\" ]; then echo \"  ✓  \$f\"; else echo \"  ✗  MISSING: \$f\" && exit 1; fi
    done"

# ===========================================================================
# Step 2 — W4 carry-over still works
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 2 — W4 carry-over"; echo "=========================================="

run_step "step2_w4_carryover"     "W4 modules (models, cost, pipeline) still import + work"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.pipeline.models import Answer, Question
from src.pipeline.cost import compute_cost_usd
from src.pipeline.pipeline import ask_llm, ANSWER_TOOL
a = Answer(content='x', cost_usd=0.0, retries=0)
assert a.schema_version == 'v1'
cost = compute_cost_usd('gpt-4o-mini', 100, 50)
assert cost > 0
print('W4 carry-over OK: Answer.schema_version=v1, cost compute works, ANSWER_TOOL present')
\""

# ===========================================================================
# Step 3 — eval/golden.py
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 3 — eval/golden.py"; echo "=========================================="

run_step "step3_golden_sample"    "golden_set.jsonl (3-entry sample) validates"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.golden import validate_golden_set
r = validate_golden_set('data/golden_set.jsonl')
print(f'sample n={r[\\\"n\\\"]}, coverage={r[\\\"coverage\\\"]}')
assert r['n'] == 3
\""

run_step "step3_golden_full"      "golden_set_full.jsonl (20 entries, 14/4/2 coverage)"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.golden import validate_golden_set
r = validate_golden_set('data/golden_set_full.jsonl')
print(f'full n={r[\\\"n\\\"]}, coverage={r[\\\"coverage\\\"]}')
assert r['n'] == 20, f'expected 20, got {r[\\\"n\\\"]}'
assert r['coverage'] == {'happy': 14, 'harder': 4, 'edge': 2}, f'unexpected coverage: {r[\\\"coverage\\\"]}'
\""

run_step "step3_golden_bad_entry" "Invalid id format raises (negative test)"  0 \
    "python -c \"
import sys, tempfile, os; sys.path.insert(0, '.')
from src.eval.golden import validate_golden_set
# Write a temp jsonl with an invalid id
bad = '{\\\"id\\\": \\\"BAD-ID\\\", \\\"question\\\": \\\"x\\\", \\\"ideal_answer\\\": \\\"x\\\", \\\"notes\\\": \\\"happy-path. ...\\\"}'
with tempfile.NamedTemporaryFile(suffix='.jsonl', delete=False, mode='w') as f:
    f.write(bad + '\\\n')
    path = f.name
try:
    validate_golden_set(path)
    print('FAIL — expected exception')
    raise SystemExit(1)
except (ValueError, Exception) as e:
    print(f'PASS — got expected error: {type(e).__name__}')
finally:
    os.unlink(path)
\""

# ===========================================================================
# Step 4 — eval/judge.py
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 4 — eval/judge.py"; echo "=========================================="

run_step "step4_judge_rubric"     "RUBRIC_PROMPT is substantive + names 3 dimensions"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.judge import RUBRIC_PROMPT
words = len(RUBRIC_PROMPT.split())
print(f'RUBRIC_PROMPT word count: {words}')
assert words > 100, 'rubric too short'
lower = RUBRIC_PROMPT.lower()
for dim in ('accuracy', 'groundedness', 'format'):
    assert dim in lower, f'rubric missing dimension: {dim}'
print('all 3 dimensions named in rubric')
\""

run_step "step4_judge_tool"       "RATE_ANSWER_TOOL well-formed"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.judge import RATE_ANSWER_TOOL
assert RATE_ANSWER_TOOL['type'] == 'function'
assert RATE_ANSWER_TOOL['function']['name'] == 'rate_answer'
print('RATE_ANSWER_TOOL OK')
\""

run_step "step4_judge_score"      "JudgeScore shape + mean property"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.judge import JudgeScore
s = JudgeScore(accuracy=4, groundedness=3, format=4, reasoning='solid')
print(f'JudgeScore mean: {s.mean}')
assert abs(s.mean - 11/3) < 0.01
\""

# ===========================================================================
# Step 5 — eval/pairwise.py
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 5 — eval/pairwise.py"; echo "=========================================="

run_step "step5_pairwise_tool"    "PAIRWISE_TOOL well-formed"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.pairwise import PAIRWISE_TOOL
assert PAIRWISE_TOOL['type'] == 'function'
assert PAIRWISE_TOOL['function']['name'] == 'pairwise_verdict'
print('PAIRWISE_TOOL OK')
\""

run_step "step5_pairwise_bias"    "PairwiseResult flags position bias (forward/reverse disagree)"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.pairwise import PairwiseResult
r = PairwiseResult(question='q', forward_winner='A', reverse_winner='B', overall='ambiguous', forward_reasoning='f', reverse_reasoning='r')
print(f'position_bias_detected: {r.position_bias_detected}')
assert r.position_bias_detected is True
\""

# ===========================================================================
# Step 6 — eval/critic_creator.py
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 6 — eval/critic_creator.py"; echo "=========================================="

run_step "step6_cc_shapes"        "Round + CriticCreatorTrace construct"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from src.eval.critic_creator import Round, CriticCreatorTrace
from src.eval.judge import JudgeScore
score = JudgeScore(accuracy=4, groundedness=4, format=4, reasoning='converged')
r = Round(round_n=1, draft='answer', critique=score, converged=True)
trace = CriticCreatorTrace(question='q', ideal_answer='i', rounds=[r], final_answer='answer', converged_at=1, total_calls=2)
print(f'trace converged_at={trace.converged_at}, total_calls={trace.total_calls}')
\""

# ===========================================================================
# Step 7 — W5 store extension (eval_runs table)
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 7 — W5 store extension"; echo "=========================================="

run_step "step7_store_eval_runs"  "ensure_schema creates eval_runs table (alongside answers)"  0 \
    "python -c \"
import sys, tempfile, os, sqlite3; sys.path.insert(0, '.')
from src.pipeline.store import ensure_schema
with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f: path = f.name
ensure_schema(path)
conn = sqlite3.connect(path)
tables = [r[0] for r in conn.execute(\\\"SELECT name FROM sqlite_master WHERE type='table'\\\")]
eval_cols = [r[1] for r in conn.execute('PRAGMA table_info(eval_runs)').fetchall()]
conn.close(); os.unlink(path)
print(f'tables: {tables}')
print(f'eval_runs columns: {eval_cols}')
assert 'answers' in tables and 'eval_runs' in tables
for c in ('golden_id', 'accuracy', 'groundedness', 'format', 'reasoning'):
    assert c in eval_cols, f'missing: {c}'
\""

run_step "step7_store_eval_idempotent"  "ensure_schema idempotent (W5)"  0 \
    "python -c \"
import sys, tempfile, os; sys.path.insert(0, '.')
from src.pipeline.store import ensure_schema
with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f: path = f.name
ensure_schema(path); ensure_schema(path); ensure_schema(path)
os.unlink(path)
print('3x ensure_schema OK')
\""

# ===========================================================================
# Step 8 — FastAPI carry-over (TestClient)
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 8 — FastAPI carry-over (TestClient)"; echo "=========================================="

run_step "step8_health"           "/health still 200"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from fastapi.testclient import TestClient
from src.api.main import app
client = TestClient(app)
r = client.get('/health')
print('status:', r.status_code, 'body:', r.json())
assert r.status_code == 200
\""

run_step "step8_ask_batched"      "/ask_batched still returns 6-field W4 contract"  0 \
    "python -c \"
import sys; sys.path.insert(0, '.')
from fastapi.testclient import TestClient
from src.api.main import app
client = TestClient(app)
r = client.post('/ask_batched', json={'question': 'What is RAG?'})
print('status:', r.status_code)
body = r.json()
for f in ('content', 'cost_usd', 'retries', 'confidence', 'sources', 'schema_version'):
    assert f in body, f'missing: {f}'
print('schema_version:', body['schema_version'])
\""

# ===========================================================================
# Step 9 — Real uvicorn
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 9 — Real uvicorn"; echo "=========================================="

run_step "step9_uvicorn_start"    "Start uvicorn src.api.main:app"  0 \
    "uvicorn src.api.main:app --port $UVICORN_PORT --log-level warning > '$UVICORN_LOG' 2>&1 &
    UV_PID=\$!
    echo \$UV_PID > '$UVICORN_PID_FILE'
    echo \"uvicorn started, pid=\$UV_PID\"
    for i in 1 2 3 4 5 6 7 8 9 10; do
        sleep 1
        if curl -s -f -o /dev/null http://localhost:$UVICORN_PORT/health 2>/dev/null; then
            echo \"server ready after \${i}s\"
            exit 0
        fi
    done
    echo 'SERVER NEVER BECAME READY'
    cat '$UVICORN_LOG'
    exit 1"

run_step "step9_curl_health"      "curl /health"  0 \
    "out=\$(curl -s -i http://localhost:$UVICORN_PORT/health)
    echo \"\$out\"
    echo \"\$out\" | head -1 | grep -q '200' || { echo 'EXPECTED 200'; exit 1; }"

run_step "step9_curl_ask_batched" "curl /ask_batched"  0 \
    "out=\$(curl -s -i -X POST http://localhost:$UVICORN_PORT/ask_batched \\
                   -H 'Content-Type: application/json' \\
                   -d '{\"question\": \"What is RAG?\"}')
    echo \"\$out\"
    echo \"\$out\" | head -1 | grep -q '200' || { echo 'EXPECTED 200'; exit 1; }"

run_step "step9_uvicorn_stop"     "Stop uvicorn cleanly"  0 \
    "if [ -f '$UVICORN_PID_FILE' ]; then
        pid=\$(cat '$UVICORN_PID_FILE')
        kill \$pid 2>/dev/null; sleep 1
        kill -0 \$pid 2>/dev/null && kill -9 \$pid 2>/dev/null
        rm -f '$UVICORN_PID_FILE'
        echo 'uvicorn stopped'
    else echo 'no pid'; exit 1; fi"

# ===========================================================================
# Step 10 — W5 scripts: dual-check (lab command + with PYTHONPATH)
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 10 — W5 scripts (dual-check)"; echo "=========================================="

run_step "step10_run_eval_lab"             "scripts/run_eval.py --help (lab command)"  0 \
    "python scripts/run_eval.py --help"
run_step "step10_run_eval_pp"              "scripts/run_eval.py --help (with PYTHONPATH=.)"  0 \
    "PYTHONPATH=. python scripts/run_eval.py --help"

run_step "step10_run_pairwise_lab"         "scripts/run_pairwise.py --help (lab command)"  0 \
    "python scripts/run_pairwise.py --help"
run_step "step10_run_pairwise_pp"          "scripts/run_pairwise.py --help (with PYTHONPATH=.)"  0 \
    "PYTHONPATH=. python scripts/run_pairwise.py --help"

run_step "step10_run_critic_creator_lab"   "scripts/run_critic_creator.py --help (lab command)"  0 \
    "python scripts/run_critic_creator.py --help"
run_step "step10_run_critic_creator_pp"    "scripts/run_critic_creator.py --help (with PYTHONPATH=.)"  0 \
    "PYTHONPATH=. python scripts/run_critic_creator.py --help"

run_step "step10_compute_calibration_lab"  "scripts/compute_calibration.py --help (lab command)"  0 \
    "python scripts/compute_calibration.py --help"
run_step "step10_compute_calibration_pp"   "scripts/compute_calibration.py --help (with PYTHONPATH=.)"  0 \
    "PYTHONPATH=. python scripts/compute_calibration.py --help"

# ===========================================================================
# Step 11 — Pytest
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 11 — Pytest"; echo "=========================================="

run_step "step11_pytest"          "pytest tests/ -q (W4 + W5 tests)"  0 \
    "python -m pytest tests/ -q --tb=short"

# ===========================================================================
# Step 12 — Optional live judge call
# ===========================================================================
echo ""; echo "=========================================="; echo " Step 12 — Live judge (optional)"; echo "=========================================="

run_step "step12_live_judge"      "LIVE gpt-4o judge_one (if API key)"  0 \
    "python -c \"
import sys, os, asyncio; sys.path.insert(0, '.')
key = os.environ.get('OPENAI_API_KEY', '').strip()
if not key or key.startswith('sk-fake'):
    print('SKIP — no real OPENAI_API_KEY in environment')
    sys.exit(0)
from src.eval.judge import judge_one
result = asyncio.run(judge_one(
    'What is the company leave policy?',
    'Employees get 20 days of paid leave per year.',
    'Employees get 20 days of paid leave per year, accrued monthly.',
    judge_model='gpt-4o',
))
print(f'live judge — accuracy={result.accuracy}, groundedness={result.groundedness}, format={result.format}')
print(f'reasoning: {result.reasoning[:120]}')
\""

# ===========================================================================
# Done
# ===========================================================================
echo ""; echo "=========================================="; echo " Summary"; echo "=========================================="
cat "$SUMMARY"
echo ""
echo "All step logs are in: $LOG_DIR/"
echo "Top-line summary is in: $SUMMARY"
echo ""
echo "To share, paste contents of:  $SUMMARY"
echo "plus any individual log file where you see FAIL."
