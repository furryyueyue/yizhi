"""Render the continuous campus. Use --shots X01_Campus,..."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import ROOT
from campus_plates import XSHOTS
from render import render
if __name__=='__main__':
    if '--' not in sys.argv:sys.argv+=['--']
    if '--dest' not in sys.argv:sys.argv+=['--dest',str(ROOT/'campus'/'renders')]
    if '--shots' not in sys.argv:sys.argv+=['--shots',','.join(XSHOTS)]
    render()
