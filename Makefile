# One-command reproduction. Real data needs network access to zenodo.org.
PY ?= python -m
DATA ?= data
OUT ?= results/real

.PHONY: test data gonogo analyze all synthetic clean check s5

test:
	pytest -q

data:
	$(PY) wsa.cli download --dest $(DATA)

gonogo:
	$(PY) wsa.cli gonogo --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT)

analyze:
	$(PY) wsa.cli run --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT)

all: test data gonogo analyze

synthetic:
	$(PY) wsa.cli synth --out $(DATA)/synthetic
	$(PY) wsa.cli run --raw $(DATA)/synthetic --out results/synthetic --synthetic

clean:
	rm -rf results/synthetic $(DATA)/synthetic

check:
	python scripts/prepublish_check.py

# S5 on real data: only after the owner approves analysis_plan.md D7
s5:
	$(PY) wsa.cli s5 --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT) --approved
