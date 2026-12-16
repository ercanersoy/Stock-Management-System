# Makefile - Stock Management System
# Copyright (c) 2026 Ercan Ersoy
# This file licensed by MIT License.
#
# This file written with Claude Opus 5.5 model.
#
# Builds STOCK.COM with the flat assembler (https://flatassembler.net)
# and the plain text documentation with tools/md2txt.py (Python 3)
FASM ?= fasm
PYTHON ?= python3
MD2TXT = tools/md2txt.py

all: bin/STOCK.COM bin/READMEUS.TXT bin/READMEUK.TXT bin/READMETR.TXT

bin/STOCK.COM: src/*.ASM src/*.INC
	mkdir -p bin
	$(FASM) src/STOCK.ASM $@

bin/READMEUS.TXT: README_US.md $(MD2TXT)
	mkdir -p bin
	$(PYTHON) $(MD2TXT) -e cp437 $< $@

bin/READMEUK.TXT: README_UK.md $(MD2TXT)
	mkdir -p bin
	$(PYTHON) $(MD2TXT) -e cp437 $< $@

bin/READMETR.TXT: README_TR.md $(MD2TXT)
	mkdir -p bin
	$(PYTHON) $(MD2TXT) -e cp857 $< $@

clean:
	rm -rf bin/

.PHONY: all clean
