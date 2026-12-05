PYTHON ?= python3

.PHONY: run demo test dashboard-build
run: demo
	PYTHONPATH=. uvicorn src.api.main:app --host 0.0.0.0 --port 8000

demo:
	PYTHONPATH=. $(PYTHON) -m src.generation.generate
	PYTHONPATH=. $(PYTHON) -m src.pipeline.run_demo

test:
	PYTHONPATH=. pytest -q

dashboard-build:
	npm ci
	npm run build
