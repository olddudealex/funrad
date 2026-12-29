"""How close may the two halves of one branch be? Quasi-static 2D field of two parallel tracks.
python -m wilkinson.coupling    prints Z0 of one track and the coupling k = (Ze-Zo)/(Ze+Zo) against the gap."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
H, T, ER, C = .21, .035, 4.5, 299792458.


def capacitance(w, gap, sign, er, dx=.0075, wall=None, top=2.0, mask=0.):
    """Capacitance per metre of one of two tracks at +1 V and sign*1 V; symmetry plane at x = 0."""
    wall = wall or max(2.2, gap/2+w+1.3)                      # far enough beyond the track
    nx, ny = int(round(wall/dx)), int(round((H+top)/dx)); jh, jt = int(round(H/dx)), int(round((H+T)/dx))
    x = (np.arange(nx)+.5)*dx; metal = np.zeros((ny, nx), bool)
    metal[jh:jt, (x > gap/2) & (x < gap/2+w)] = True
    eps = np.where(np.arange(ny)[:, None]*dx+dx/2 < H, er, 1.)*np.ones((1, nx))
    if mask and er > 1:                                      # solder mask, Dk 3.8, over the laminate and around the track
        y = (np.arange(ny)[:, None]+.5)*dx; near = (x > gap/2-mask) & (x < gap/2+w+mask)
        eps[((y > H) & (y < H+mask)) | (near & (y > H) & (y < H+T+mask))] = 3.8
    eps[metal] = 1e6                                         # the copper surface, not the cell centre, is at 1 V
    idx = np.arange(nx*ny).reshape(ny, nx); rows, cols, vals = [], [], []; diag = np.zeros(nx*ny); rhs = np.zeros(nx*ny)
    def link(a, b, g):
        rows.extend((a, b)); cols.extend((b, a)); vals.extend((-g, -g)); np.add.at(diag, a, g); np.add.at(diag, b, g)
    link(idx[:, :-1].ravel(), idx[:, 1:].ravel(), (2*eps[:, :-1]*eps[:, 1:]/(eps[:, :-1]+eps[:, 1:])).ravel())
    link(idx[:-1].ravel(), idx[1:].ravel(), (2*eps[:-1]*eps[1:]/(eps[:-1]+eps[1:])).ravel())
    diag[idx[0]] += 2*eps[0]; diag[idx[-1]] += 2*eps[-1]; diag[idx[:, -1]] += 2*eps[:, -1]     # ground and far walls
    if sign < 0: diag[idx[:, 0]] += 2*eps[:, 0]
    A = coo_matrix((np.concatenate([*vals, diag]), (np.concatenate([*rows, idx.ravel()]), np.concatenate([*cols, idx.ravel()]))), shape=(nx*ny,)*2).tocsr()
    m = metal.ravel(); v = m.astype(float); free = ~m
    v[free] = spsolve(A[free][:, free].tocsc(), -A[free][:, m]@v[m])
    return 8.8541878e-12*(v@(A@v))


def line(w, gap, sign, er=ER, mask=0.):
    ce, c0 = capacitance(w, gap, sign, er, mask=mask), capacitance(w, gap, sign, 1.)
    return 1/(C*np.sqrt(ce*c0)), ce/c0


if __name__ == '__main__':
    for w in (.16, .18, .20):
        z, e = line(w, 2.0, 1); print(f'w {w:.2f}  single track Z0 {z:.1f} ohm  eeff {e:.2f}  quarter wave at 5.8 GHz {C/5.8e9/4/np.sqrt(e)*1e3:.2f} mm')
    for m in (.015, .0225, .03):
        a, b = line(.18, 2.0, 1), line(.18, 2.0, 1, mask=m); print(f'solder mask {m*1e3:.1f} um: Z0 {a[0]:.1f} -> {b[0]:.1f} ohm, frequency {100*(np.sqrt(a[1]/b[1])-1):.1f} %')
    for gap in (.2, .3, .42, .5, .63, .7, .84, 1.05, 1.26, 1.7, 2.5, 3.0):
        ze, zo = line(.18, gap, 1)[0], line(.18, gap, -1)[0]; k = (ze-zo)/(ze+zo)
        print(f'gap {gap:.2f} mm = {gap/H:.1f} h  Ze {ze:.1f}  Zo {zo:.1f}  coupling {20*np.log10(k):.1f} dB')
