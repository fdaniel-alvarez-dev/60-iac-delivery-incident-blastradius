.PHONY: setup demo test lint clean

PY ?= python3
VENV := artifacts/.venv
PYV := $(VENV)/bin/python

setup:
	@mkdir -p artifacts
	@test -x "$(PYV)" || $(PY) -m venv "$(VENV)"
	@$(PYV) -c "import sys; assert sys.version_info >= (3,11), sys.version"

demo: setup
	@PYTHONPATH=src $(PYV) -m portfolio_proof validate --inputs examples --scope baseline
	@PYTHONPATH=src $(PYV) -m portfolio_proof report --inputs examples --out artifacts/report.md
	@echo "Generated artifacts/report.md"

test: setup
	@PYTHONPATH=src $(PYV) -m unittest discover -s tests -p "test_*.py"

lint: setup
	@PYTHONPATH=src $(PYV) -m compileall src tests
	@PYTHONPATH=src $(PYV) -m portfolio_proof validate --inputs examples --scope baseline --strict

clean:
	@rm -rf artifacts

