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

# Raw outputs of build_banked_13.py, with stock RCZ80_std and private emulators.
.PHONY: test-banked-replacement
test-banked-replacement: test-banked-commands
	@test -x "$(RC2014)" && test -f "$(ROM)" && test -d "$(IMAGES)" || { echo "Set IMAGES, CPMSIM, RC2014 and ROM"; exit 1; }
	$(PYTHON) -B tools/test_banked_ccp_media.py "$(IMAGES)"
	$(PYTHON) -B tools/qualify_banked_replacement.py "$(IMAGES)/plain/disks/drivea.dsk" "$(CPMSIM)"
	$(PYTHON) -B tools/qualify_banked_replacement.py "$(IMAGES)/enabled/disks/drivea.dsk" "$(CPMSIM)" --mms
	$(PYTHON) -B tools/qualify_banked_replacement.py "$(IMAGES)/enabled/62/disks/drivea.dsk" "$(CPMSIM)" --tpa 62
	$(PYTHON) -B tools/qualify_banked_replacement.py "$(IMAGES)/plain/Banked-Boot.img" "$(RC2014)" --rom "$(ROM)"
	$(PYTHON) -B tools/qualify_banked_replacement.py "$(IMAGES)/enabled/Banked-Boot.img" "$(RC2014)" --rom "$(ROM)" --mms
	$(PYTHON) -B tools/qualify_banked_replacement.py "$(IMAGES)/enabled/Banked-Boot.img" "$(RC2014)" --rom "$(ROM)" --tpa 62
