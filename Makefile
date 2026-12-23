PYTHON ?= python3

.PHONY: romwbw
romwbw:
	$(PYTHON) -B tools/build_banked_romwbw.py
