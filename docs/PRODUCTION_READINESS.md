# Production readiness and release guide

## Understand the environments
| Stage | Purpose | Evidence needed |
|---|---|---|
| Local learning | Run notebooks and synthetic examples | All cells execute and assertions pass |
| Automated test | CI on every change | Independent clean runner succeeds |
| Staging | Production-like isolated dependencies, controlled data | Integration, authorization, recovery, load and user acceptance |
| Production | Authorized users and real approved data | Signed release decision, verified deployment, monitoring and rollback |

A green test is necessary, not sufficient. Production requires real infrastructure, owners, permission, privacy and security checks, documented service limits and a rollback. The notebook neither deploys nor grants production access. Never put secrets or private data into source control. The application owner sets and records concrete acceptance thresholds; without measurements or authorization the gate remains open.

## Current boundary
Local crypto-risk lab only; no real signing, wallet, exchange account, or blockchain connector is implemented.

## Project-specific promotion steps
1. Run `python -m unittest discover -s tests -v`, `node --check aegis/static/app.js`, and `python -m aegis.evaluate` in a clean environment.
2. Create staging with fake requests; verify independent reviewers, immutable IDs, blocked/unknown intelligence, stale revisions, role permissions and audit history. Simulated release is only a database transition.
3. Add a read-only, authenticated public blockchain/testnet connector and a separate PostgreSQL source with provenance, freshness and replay checks. Do not collect private keys or seed phrases. Tie risk intelligence to trusted transaction context, chain and asset.
4. Validate independently labelled cases with out-of-time tests, drift, review workload, cost sensitivity and false negatives. Keep research model in shadow mode.
5. For any actual enforcement, integrate with an authorized custody/signing service whose independently reviewed policy is not bypassable. Require verified identity/MFA, trusted event producer, secure approval binding, immutable audit, emergency stop, separation of duties, security assessment and owner sign-off. No real funds until all gates are independently validated.

## Monitoring and rollback
Data confidence/freshness, latency, rejected schemas, hold backlog, hard-block overrides (must be zero), false-positive and false-negative review, role and audit events. Fail closed on unavailable trusted context; disable real signing path in incident. Restore state in isolated recovery, not via external transfers.

## Release sign-off (not yet granted by this guide)
- [ ] Data owner and use authorization
- [ ] Dependency and deployment review
- [ ] Isolated integration and failure-path acceptance
- [ ] Security and privacy assessment proportional to system risk
- [ ] Backup and restoration tested
- [ ] Monitoring, alert owner and rollback instructions tested
- [ ] Staging evidence recorded, production owner approves exact version
