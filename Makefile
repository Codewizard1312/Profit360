.PHONY: build test
build:
	python -m src.etl.pipeline
	python -m src.build_dashboards
	python src/validation/build_queries.py
	python src/excel_input.py
	python src/build_reports.py
test:
	python -m unittest discover -s tests -v
