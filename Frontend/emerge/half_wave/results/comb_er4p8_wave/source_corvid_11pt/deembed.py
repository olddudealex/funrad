"""Remove an explicitly simulated uniform line from every four-port feed.

All matrices use real 50-ohm power-wave references. The line's mismatch and
loss are retained; removing phase alone would be incorrect for a ~48-ohm line.
"""
import numpy as np


def remove_identical_lines(total,line):
    out=[]
    for s,e in zip(total,line):
        # outer b = r_outer a + t_reverse b_D
        # a_D = t_forward a + r_inner b_D, b_D = S_D a_D.
        # X=(S_total-r_outer I)/(t_reverse*t_forward)
        # S_D=(I+X*r_inner)^-1 X.
        eye=np.eye(s.shape[0],dtype=complex)
        x=(s-e[0,0]*eye)/(e[0,1]*e[1,0])
        out.append(np.linalg.solve(eye+x*e[1,1],x))
    return np.asarray(out)


def add_identical_lines(device,line):
    out=[]
    for s,e in zip(device,line):
        eye=np.eye(s.shape[0],dtype=complex)
        out.append(e[0,0]*eye+e[0,1]*np.linalg.solve(eye-s*e[1,1],s)*e[1,0])
    return np.asarray(out)
