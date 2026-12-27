"""Shared, explicitly named references for measurement comparison figures.

All curves refer to the short coupler core at 50 ohms. No launches, feeds or
measurement fits are changed when these simulated references are overlaid.
"""
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
ASSETS=ROOT/'Notes/FunRad/Frontend/Coupler/assets/openems_checks'


def matched_references():
    rows=[
        ('EMerge core · no lid, PEC','#009e73','--','unshielded_emerge_network50.npz'),
        ('openEMS core · PML, no lid, PEC','#aa4499','-','unshielded_openems_network50.npz')]
    if (ASSETS/'mur_openems_network50.npz').exists():
        rows.append(('openEMS · Mur boundary control','#cc6677','--','mur_openems_network50.npz'))
    for name,color,ls,file in rows:
        data=np.load(ASSETS/file)
        yield name,color,ls,data['f']/1e9,data['Smat50']


def add_matched(ax,col=None,input_port=0):
    for name,color,ls,f,s in matched_references():
        db=lambda x:20*np.log10(np.maximum(abs(x),1e-15))
        y=(db(s[:,[2,3,0,1][input_port],input_port])-db(s[:,[3,2,1,0][input_port],input_port])
           if col is None else db(s[:,col,input_port]))
        ax.plot(f,y,color=color,ls=ls,lw=1.5,label=name,marker='o' if len(f)<20 else None,ms=3)
