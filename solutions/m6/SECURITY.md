# QCare API: security concerns

One line per concern. Status is one of **handled** (a defence exists and a test checks it),
**untested** (a defence exists, no test yet), or **missing** (no defence yet).

| # | Concern | Status | How, or what is needed |
| --- | --- | --- | --- |
| 1 | Who can call it (authentication) | missing | Production puts the API behind a gateway that checks an API key or token and rate-limits each caller |
| 2 | How much one request can ask for | handled | `MAX_ROWS = 1000`: a larger batch gets 413 before any scoring (`test_oversized_batch_is_refused`) |
| 3 | What a request contains (ranges, unknown fields) | handled | Pydantic contract with ranges, allowed values and `extra="forbid"`; tests for bad values and for `is_admin` |
| 4 | The model file (pickle runs code when loaded) | untested | Only our own model is loaded; its fingerprint is in `baseline_metrics.json` and in every response, but nothing yet refuses a mismatch |
| 5 | Patient data (holdout, images) | handled | Repository and package are private; the image contains no holdout data (`.dockerignore`) |
| 6 | Secrets and tokens | handled | No secret in the repo; the build job uses the run's short-lived `GITHUB_TOKEN` with `packages: write` only; the laptop pulls with a read-only token |
| 7 | Supply chain (packages, base image, actions) | untested | Packages and runner image pinned; actions pinned to major versions only (pin to a full commit SHA in production); no vulnerability scan yet |
| 8 | The outputs (what a response reveals) | handled | A response holds only the probability, the label and the model fingerprint; no inputs or internals are echoed |
