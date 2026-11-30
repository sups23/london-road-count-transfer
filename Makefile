PYTHON ?= python3
VENV = .venv/bin/python

.PHONY: setup test reproduce
setup: .venv/.requirements-installed

.venv/.requirements-installed: requirements.txt
	$(PYTHON) -m venv .venv
	$(VENV) -m pip install -r requirements.txt
	touch $@

test:
	$(PYTHON) -m unittest -v

reproduce: setup test
	$(VENV) fetch_pilot.py 2017 2018 2019
	$(VENV) evaluate.py
	$(VENV) figures.py
