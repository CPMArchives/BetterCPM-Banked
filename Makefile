PYTHON ?= python3

.PHONY: romwbw
romwbw:
	$(PYTHON) -B tools/build_banked_romwbw.py

CPMSIM ?= $(shell command -v cpmsim)
.PHONY: test test-banked-commands
test: test-banked-commands

test-banked-commands:
	@test -x "$(CPMSIM)" || { echo "Set CPMSIM to a Banked-capable cpmsim executable"; exit 1; }
	$(PYTHON) -B tools/qualify_banked_commands.py --simulator "$(CPMSIM)"
