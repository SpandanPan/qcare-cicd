# QCare CI/CD (ML-204 · Session 10)

> *Correct code and a worse model still ships a worse model.*

The QCare readmission API, with tests, a formatter, a linter, a pre-commit hook, and a
GitHub Actions pipeline of four jobs in a line: **lint → test → gate → build**. The gate
refuses a model that is worse on a fixed holdout, even when every code test passes.

This repository is meant to be pushed to **your own private GitHub repository** (Milestone 3).

## What is here

| Path | What it is |
| --- | --- |
| `app/` | The API: `schema.py` (the contract), `model.py` (loading + fingerprint), `main.py` (routes) |
| `artifacts/` | The production model (`model.joblib`), threshold 0.5, the 600 holdout patients, `baseline_metrics.json` (recall 0.822) |
| `candidates/retrained_model.joblib` | A worse retrained model (dropped `length_of_stay`): recall 0.761 |
| `conftest.py` | Fixtures shared by `tests/` and `gate/`: `model`, `threshold`, `holdout`, `baseline`, `client`, `patient` |
| `tests/` | Code tests (TODOs 1–3 in Milestone 1, TODOs 4–5 in Milestone 6) |
| `gate/test_gate.py` | The model validation gate (TODO in Milestone 4) |
| `pyproject.toml`, `.flake8`, `.githooks/pre-commit` | Formatter, linter and hook settings (TODOs in Milestone 2) |
| `.github/workflows/ci.yml` | The pipeline (TODOs in Milestones 3–5) |
| `Dockerfile` | The release image: non-root, model + app only |
| `SECURITY.md` | Eight security concerns (Milestone 6) |
| `tools/` | `baseline.py` (records the baseline), `export_model.py` (how `artifacts/` came from MLflow) |
| `solutions/m1` … `m6`, `solutions/starter` | Finished files per milestone; the starters for `make reset` |

## Setup (once)

```bash
cd ~/CRIO/repos/qcare-cicd
make setup        # .venv with packages, prints the baseline (recall 0.8222), first git commit
```
Uses `uv` if installed (Python 3.12), otherwise `python3`. Run `make help` for every target.

## Milestone 1: tests that say what correct means

```bash
make test         # starter: 2 failed (TODO 1, TODO 3), 2 passed, 1 skipped (TODO 2: empty list)
```
- **TODO 1** `tests/test_model.py`: score all 600 holdout patients; one score each, all in [0, 1].
- **TODO 2** `tests/test_api.py`: four `(field, value)` rows the contract refuses, from `app/schema.py`.
- **TODO 3** `tests/test_api.py`: `/health` is 200 and `model_loaded` is true.

`make test` → **8 passed** (five functions; the parametrized one gives four tests).
Break a row on purpose (`("age", 120)` → `("age", 60)`): `[age-60] - assert 200 == 422`, the other
seven still pass. Put it back. Stuck: `make solve-m1`.

## Milestone 2: format and lint before every commit

```bash
.venv/bin/black --check .     # defaults (88): 3 files would be reformatted
.venv/bin/flake8              # defaults (79): 34 long lines (E501)
```
Set `line-length = 100` in `pyproject.toml` and `max-line-length = 100` in `.flake8`, then
`make lint` → `lint clean`. Write the hook's one line in `.githooks/pre-commit`:
```sh
.venv/bin/black --check . && .venv/bin/flake8
```
`make hooks-on` (runs `git config core.hooksPath .githooks`). Break the format (e.g. `MAX_ROWS=1000`
in `app/main.py`), `git commit` is refused and nothing enters `git log`; `make format`, commit again.
Stuck: `make solve-m2`.

## Milestone 3: a pipeline on every push

1. In `.github/workflows/ci.yml` write TODO 1 (trigger `push` and `pull_request`), TODO 2 (the two
   lint steps), TODO 3 (the `test` job with `needs: lint`). `make actionlint` → `ci.yml OK`.
   Stuck: `make solve-m3`.
2. On github.com create a **private**, empty repository named `qcare-cicd` (no README).
3. Push:
   ```bash
   git add -A && git commit -m "CI: lint and test"
   git remote add github https://github.com/<you>/qcare-cicd.git
   git push -u github main
   ```
   If git asks for a password, use a **classic token** with the `repo` and `workflow` scopes.
4. GitHub → **Actions**: `lint`, then `test` (log ends `8 passed`); the commit gets a green tick.

## Milestone 4: the model gate

1. TODO 1 in `gate/test_gate.py`: recall on the holdout at the threshold (`sklearn.metrics.recall_score`).
   `make gate` → `1 passed`. Stuck: `make solve-m4` (also adds the `gate` job to `ci.yml`).
2. Locally, the worse model: `make try-worse` → tests **8 passed**, gate **failed**:
   `recall 0.761 is below the baseline 0.822 minus tolerance 0.01 (= 0.812)`. Good model restored.
3. Add TODO 4 (`gate` job, `needs: test`) to `ci.yml`, commit, push: lint, test, gate all green.
4. Ship the worse model on purpose:
   ```bash
   make use-worse && git commit -am "Retrained model" && git push
   ```
   Actions: lint ✔, test ✔, **gate ✘**. Undo without rewriting history:
   ```bash
   git revert --no-edit HEAD && git push
   ```

## Milestone 5: build and publish

TODO 5 in `ci.yml`: the `build` job (`needs: gate`, push only, `permissions: packages: write`,
login with `GITHUB_TOKEN`, image `ghcr.io/<owner>/qcare-cicd:<short sha>`). `make actionlint`, commit,
push: four jobs in a line. Stuck: `make solve-m5`.
The image appears under your GitHub profile → **Packages**. Pull and run it with a **read-only**
token (`read:packages`):
```bash
echo <read-only-token> | docker login ghcr.io -u <you> --password-stdin
docker run --rm -p 8100:8000 --platform linux/amd64 ghcr.io/<you-lowercase>/qcare-cicd:<sha>
curl localhost:8100/health
```

## Milestone 6: security tests, then take stock

Add TODO 4 and 5 in `tests/test_api.py`: an unknown field (`is_admin`) gets 422; a batch of 1,001
patients gets 413. `make test` → **10 passed**. Fill `SECURITY.md` (handled / untested / missing).
Commit and push: all four jobs green, a new image. Stuck: `make solve-m6`.

## Commands

| Command | Does |
| --- | --- |
| `make test` / `make gate` | `pytest -q` (tests/ only) / `pytest -q gate` |
| `make lint` / `make format` | `black --check . && flake8` / `black .` |
| `make hooks-on` | Use `.githooks/` for this clone |
| `make actionlint` | Check `ci.yml` before pushing |
| `make run` | The API on http://localhost:8100/docs |
| `make try-worse` | Tests + gate with the worse model, then restore |
| `make use-worse` / `make use-good` | Put the worse model in / restore the committed one |
| `make check` | lint + test + gate, like the pipeline |
| `make solve-m1` … `solve-m6` / `make reset` | Load a milestone's solution / back to the starters |

The repository and its package must stay **private**. Never commit a token: if one is pushed,
revoke it at once.
