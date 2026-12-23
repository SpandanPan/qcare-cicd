# ML-204 Session 10: testing, CI/CD and security for the QCare API.  `make help` lists targets.
SHELL := /bin/bash
VENV  := .venv
BIN   := $(VENV)/bin
PYVER ?= 3.12

.PHONY: help setup test gate lint format hooks-on actionlint run try-worse use-worse use-good \
        solve-m1 solve-m2 solve-m3 solve-m4 solve-m5 solve-m6 reset check

help:
	@echo "Setup"
	@echo "  make setup        venv + packages, baseline, git repo with one first commit. Run once."
	@echo "Everyday"
	@echo "  make test         pytest -q (tests/ only)          make gate     pytest -q gate"
	@echo "  make lint         black --check . && flake8          make format   black ."
	@echo "  make hooks-on     git uses .githooks/ (the pre-commit hook)"
	@echo "  make actionlint   check .github/workflows/ci.yml before pushing"
	@echo "  make run          the API on http://localhost:8100/docs"
	@echo "Model gate demo"
	@echo "  make try-worse    run tests + gate with the worse retrained model, then put the good one back"
	@echo "  make use-worse    copy the worse model in (to commit it on purpose);  make use-good  undo"
	@echo "Fallbacks"
	@echo "  make solve-m1 ... solve-m6    copy a milestone's solution in;  make reset  starters back"
	@echo "  make check        lint + test + gate, like the pipeline"

setup:
	@if [ ! -x $(BIN)/python ]; then \
	  if command -v uv >/dev/null 2>&1; then uv venv -q -p $(PYVER) $(VENV); else python3 -m venv $(VENV); fi; fi
	@if command -v uv >/dev/null 2>&1; then uv pip install -q -p $(BIN)/python -r requirements.txt -r requirements-dev.txt; \
	 else $(BIN)/pip install -q -r requirements.txt -r requirements-dev.txt; fi
	@mkdir -p .github/workflows; [ -f .github/workflows/ci.yml ] || cp solutions/starter/ci.yml .github/workflows/ci.yml
	@$(BIN)/python tools/baseline.py
	@if [ ! -d .git ]; then git init -q -b main && git add -A && \
	  git -c user.name="$${GIT_NAME:-qcare}" -c user.email="$${GIT_EMAIL:-qcare@example.com}" commit -q -m "Setup: QCare model, holdout and baseline" && \
	  echo "git: first commit made"; else echo "git repo already exists"; fi

test:       ; @$(BIN)/pytest -q
gate:       ; @$(BIN)/pytest -q gate
lint:       ; @$(BIN)/black --check . && $(BIN)/flake8 && echo "lint clean"
format:     ; @$(BIN)/black .
hooks-on:   ; @git config core.hooksPath .githooks && chmod +x .githooks/pre-commit && echo "hooks on: .githooks/pre-commit runs before every commit"
actionlint: ; @$(BIN)/actionlint .github/workflows/ci.yml && echo "ci.yml OK"
run:        ; @$(BIN)/uvicorn app.main:app --port 8100
check: lint test gate

try-worse:
	@cp artifacts/model.joblib /tmp/qcare-good-model.joblib
	@cp candidates/retrained_model.joblib artifacts/model.joblib
	@echo "== tests with the worse model"; $(BIN)/pytest -q || true
	@echo "== gate with the worse model"; $(BIN)/pytest -q gate || true
	@cp /tmp/qcare-good-model.joblib artifacts/model.joblib && echo "== good model restored"

use-worse: ; @cp candidates/retrained_model.joblib artifacts/model.joblib && echo "worse model in artifacts/ (commit it to watch the gate refuse it)"
use-good:  ; @git checkout -- artifacts/model.joblib && echo "committed model restored"

solve-m1: ; cp solutions/m1/test_model.py solutions/m1/test_api.py tests/
solve-m2:
	cp solutions/m2/pyproject.toml pyproject.toml
	cp solutions/m2/flake8 .flake8
	cp solutions/m2/pre-commit .githooks/pre-commit && chmod +x .githooks/pre-commit
solve-m3: ; cp solutions/m3/ci.yml .github/workflows/ci.yml
solve-m4: ; cp solutions/m4/test_gate.py gate/test_gate.py && cp solutions/m4/ci.yml .github/workflows/ci.yml
solve-m5: ; cp solutions/m5/ci.yml .github/workflows/ci.yml
solve-m6: ; cp solutions/m6/test_api.py tests/test_api.py && cp solutions/m6/SECURITY.md SECURITY.md
reset:
	cp solutions/starter/test_model.py solutions/starter/test_api.py tests/
	cp solutions/starter/test_gate.py gate/test_gate.py
	cp solutions/starter/pyproject.toml pyproject.toml
	cp solutions/starter/flake8 .flake8
	cp solutions/starter/pre-commit .githooks/pre-commit && chmod +x .githooks/pre-commit
	cp solutions/starter/ci.yml .github/workflows/ci.yml
	cp solutions/starter/SECURITY.md SECURITY.md
