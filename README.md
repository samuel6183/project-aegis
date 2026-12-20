# Project Aegis

## Learning notebook and production pathway

[Start here: context, theory, method selection and executed examples](notebooks/Project_Context_and_Methods.ipynb) · [Production readiness and release guide](docs/PRODUCTION_READINESS.md) · [Automated notebook checks](https://github.com/samuel6183/project-aegis/actions/workflows/learning-notebook.yml)

Open the notebook in GitHub or run it in Jupyter from the repository root. For code-only verification: `python -m pip install -r requirements-learning.txt` then `python scripts/check_learning_notebook.py`. Existing research, application code and deployment settings are preserved. The new notebook tests do not certify live production.

[![Aegis verification](https://github.com/samuel6183/project-aegis/actions/workflows/test.yml/badge.svg)](https://github.com/samuel6183/project-aegis/actions/workflows/test.yml)
## Crypto asset protection — pre-withdrawal risk lab
**Author: Samuel Ndungu | Independent data engineering & financial crime prevention project**

A local, isolated simulation of a custodial exchange withdrawal gate. Aegis screens an immutable withdrawal request against transparent risk rules, routes flagged or uncertain requests to a restrictive state, and records the disposition and review evidence. It is independent from Project Sentinel.

**No wallet credentials, private keys, blockchain signing, live transfers, or real company data.** The destination labels, risk intelligence, account telemetry and USD valuations are synthetic. This is an educational prototype, not a production security product or fraud-performance claim.

### Run on Windows or macOS/Linux

Python 3.11 or 3.12 recommended. From this directory:

```bash
python -m venv .venv
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`. macOS/Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m aegis
```

Open http://127.0.0.1:8082. The terminal displays separate tokens for operator, reviewer-a, reviewer-b and auditor. Tokens rotate on restart; the local fictional database persists. Use `python -m aegis --db data/fresh.sqlite3 --port 8083` for a fresh lab. Never use these tokens in production.

### Operator workflow
1. Sign in as operator. Ten fictional withdrawal requests are seeded at first startup.
2. Inspect the request queue and rule evidence. Use **Screen withdrawal** to submit an additional fictional request.
3. A request with no elevated policy signals can be eligible; a held request requires two distinct reviewer identities and fresh revision checks. Unknown intelligence cannot be approved. A flagged destination or missing mandatory approval is hard-blocked.
4. Sign out and sign in with reviewer-a; inspect a held case (AG-002, AG-005, AG-007 or AG-008), then record a simulated approval note. Switch to reviewer-b and approve independently to make the request eligible. Either reviewer can deny a pending request.
5. Sign in as operator and select **Simulate release** for an eligible withdrawal. This changes a SQLite state only. The same request cannot be released twice.
6. Sign in as auditor to review the application-level audit log.

### Architecture

```text
Synthetic exchange request and trusted-context fixture
  -> schema / immutable request ID / canonical payload digest
  -> deterministic pre-withdrawal risk policy
  -> blocked | held | eligible
  -> independent review (where allowed)
  -> simulated release only
  -> SQLite audit history
```

### Validation

```bash
python -m unittest discover -s tests -v
node --check aegis/static/app.js
python -m aegis.evaluate
```

8 automated local test cases cover screening, precision-safe amount parsing, replay, conflicts, review authorization and separation, stale revisions, blocking, audit access and static response security headers. The offline ML experiment uses 12,000 training scenarios, 5,000 calibration scenarios and two independent 8,000-row test sets. The threshold is selected on calibration only; logistic regression is **not** the operational gate.

See [evaluation results](docs/evaluation.json), [research notes](docs/RESEARCH.md), and [integration boundaries](docs/SECURITY.md).

### Roadmap
- Ingest approved pseudonymized exchange exports and connect PostgreSQL normalized context.
- Read-only testnet or public blockchain indexing with evidence provenance and freshness.
- Measure near-real-time ingestion, false positives and false negatives on independently labeled datasets.
- Design trusted policy gateway integration with exchange custody/signing teams, independent security assessment, and fail-closed production governance.
