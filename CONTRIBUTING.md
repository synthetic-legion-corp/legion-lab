# Contributing to Legion Lab

1. **Fork** the repository (your own copy; no write access to ours).
2. Build on a branch **in your fork**.
3. Open a **pull request**: what algorithm, what seeded scenario/test proves
   it, any safety impact, and license confirmation for your contribution.
4. **CI must be green** (tests + secret/scope path guard). Red CI = no merge.
5. Maintainer review for correctness, safety, scope, and IP boundary.
6. **Owner (Alexander) approves or rejects** every merge to `main`.

## Rules

- Simulation only: no real-hardware drivers, no field-deployment
  instructions, no chemical-application logic or rates.
- No secrets, credentials, personal data, or third-party proprietary
  code/data. Only submit code you have the right to submit.
- Every algorithm change ships with tests and a seeded scenario; safety
  behavior must not regress. Safety tests are merge-blocking.
- Deterministic code: no unseeded randomness, no wall-clock dependence in
  algorithm logic.
- Respect the IP boundary: public issues/PRs are not a channel for private
  Synthetic Legion core discussion; do not request private material.
- Respectful, on-topic conduct. Maintainers may close issues/PRs that
  violate scope or conduct rules, and may reject any contribution without
  obligation.
- Sign off commits with a Developer Certificate of Origin (DCO)
  `Signed-off-by:` line as a lightweight provenance record.
