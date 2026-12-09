.PHONY: setup run test clean

setup:
	python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt

run:
	uvicorn app.main:app --reload --port 8000

test:
	pytest tests/ --cov=app --cov-report=term-missing

clean:
	rm -rf venv/ *.db .pytest_cache .coverage
