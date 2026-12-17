# One-command reproduction. Real data needs network access to zenodo.org.
# Outputs go to results/repro by default so that the committed results/real stay untouched.
PY ?= python -m
DATA ?= data
OUT ?= results/repro

.PHONY: test data gonogo analyze exploratory s5 supplement all synthetic clean check

test:
	pytest -q

data:
	$(PY) wsa.cli download --dest $(DATA)

gonogo:
	$(PY) wsa.cli gonogo --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT)

analyze:
	$(PY) wsa.cli run --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT)

# exploratory analyses of deviation D5 (not pre-specified)
exploratory:
	$(PY) wsa.cli s2-exploratory --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT)

# S5 (deviation D7), approved by the owner in deviation D11
s5:
	$(PY) wsa.cli s5 --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT) --approved

# D13 correctness patch: supplementary analyses
supplement:
	$(PY) wsa.cli supplement --raw $(DATA)/raw --archive $(DATA)/subjective.zip --out $(OUT)

all: test data gonogo analyze exploratory s5 supplement

synthetic:
	$(PY) wsa.cli synth --out $(DATA)/synthetic
	$(PY) wsa.cli run --raw $(DATA)/synthetic --out results/synthetic --synthetic

clean:
	rm -rf results/synthetic results/repro $(DATA)/synthetic

check:
	python scripts/prepublish_check.py
