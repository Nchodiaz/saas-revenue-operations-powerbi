.PHONY: setup data test preview

setup:
	python -m pip install -r requirements.txt

data:
	python -m src.generate_data

test:
	pytest -q

preview:
	python -m src.portfolio_assets

