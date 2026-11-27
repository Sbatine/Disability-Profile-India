#!/usr/bin/env python3
"""Run the reproducible analysis and generate report figures."""
from pathlib import Path
import subprocess, sys
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUT = ROOT / 'outputs'
C21 = DATA / 'DDW-0000C-21(1).xlsx'
C29 = DATA / 'PC01_C29_09_converted.xlsx'
C23 = DATA / 'PC01_C23_09_converted.xlsx'
for f in (C21, C29, C23):
    if not f.exists():
        raise FileNotFoundError(f'Missing input workbook: {f}')
subprocess.run([sys.executable, str(ROOT/'reproduce_analysis.py'), '--c21',str(C21),'--c29',str(C29),'--c23',str(C23),'--out',str(OUT)],check=True)
subprocess.run([sys.executable, str(ROOT/'generate_charts.py'), '--c21',str(C21),'--outputs',str(OUT),'--charts',str(OUT/'charts')],check=True)
print('Project completed. Tables and figures are in outputs/.')
