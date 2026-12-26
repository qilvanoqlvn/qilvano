#!/usr/bin/env python3
"""Blank the program names and times that a browser writes into a PDF: clean_pdf.py in.pdf out.pdf"""
import re, sys
b = open(sys.argv[1], "rb").read()
n = len(b)
# Same length, so the positions stored in the file stay right.
b = re.sub(rb"/(Creator|Producer) ?\(((?:\\.|[^\\)])*)\)", lambda m: m.group(0)[:m.start(2) - m.start()] + b" " * len(m.group(2)) + b")", b)
b = re.sub(rb"\(D:(\d{8})\d{6}[^)]*\)", lambda m: b"(D:" + m.group(1) + b"000000+00'00')", b)
assert len(b) == n
open(sys.argv[2], "wb").write(b)
