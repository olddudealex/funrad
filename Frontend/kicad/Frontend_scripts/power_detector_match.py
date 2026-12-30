"""Input match of the AD8318 power detectors at 5.8 GHz with a capacitor and a grounded track, and other options (numpy only).
These versions were compared and NOT chosen. The chosen match is made of lines only: Frontend/emerge/detector_match.
A calculation with circuit formulas, not an EM simulation. The assumed part parasitics are listed below."""
import numpy as np
F0 = 5.8e9; Z0 = 50.; G_CHIP = -.326-.286j             # AD8318 datasheet Rev. E, table 4, 5800 MHz, without the 52.3 ohm resistor
WAVE = 28.3                                            # mm, wavelength at 5.8 GHz on our 50 ohm track (measured on the coupon)
L_CAP = .25e-9                                         # own inductance of an 0402 capacitor (Johanson S-series: 1 pF resonates at 10 GHz)
L_PIN = (0., .15e-9, .30e-9)                           # track from capacitor to pin 14: smallest, expected, largest (0.3 nH per mm)
L_RES, C_RES, L_VIA = .3e-9, .03e-12, .1e-9            # assumed: 0402 resistor, one via to ground
STUB, C, PAD = 2.9, 1.0e-12, (75, 100)                 # mm, F, attenuator (series, shunt) ohm

par = lambda *z: 1/sum(1/x for x in z)
gam = lambda z: (z-Z0)/(z+Z0)
rl = lambda z: -20*np.log10(np.abs(gam(z)))

class Model:
    """n = 1: nominal values. n > 1: random tolerances."""
    def __init__(s, n=1, f=F0, seed=1, ideal=False):
        s.n, s.f, s.w, s.r, s.t, s.k = n, f, 2*np.pi*f, np.random.default_rng(seed), n > 1, 0. if ideal else 1.
        zc = Z0*(1+G_CHIP)/(1-G_CHIP)
        s.pin = s.r.uniform(L_PIN[0], L_PIN[2], n) if s.t else np.full(n, L_PIN[1])
        s.chip = zc.real*(1+s.u(.2))+1j*(zc.imag+s.u(6)); s.phase = s.r.uniform(0, WAVE/2, n) if s.t else np.zeros(n)
    def u(s, a): return s.r.uniform(-a, a, s.n) if s.t else np.zeros(s.n)
    def cap(s, c): return .3*s.k+1j*s.w*L_CAP*s.k*(1+s.u(.2))+1/(1j*s.w*(c+s.u(.25e-12)*(c < 9e-12)))
    def after_cap(s, c): return s.chip+1j*s.w*s.pin*s.k+s.cap(c)
    def stub(s, mm): return .5*s.k+1j*Z0*np.tan(2*np.pi*mm*(1+s.u(.03))*s.f/F0/WAVE)+1j*s.w*L_VIA*s.k*(1+s.u(.5))
    def coil(s, l, tol): return .5*s.k+1j*s.w*(l+s.u(tol)+L_VIA*s.k)
    def res(s, r): return par(r*(1+s.u(.01))+1j*s.w*L_RES*s.k, 1/(1j*s.w*C_RES*max(s.k, 1e-9)))
    def track(s, z):                                   # unknown track length between match and attenuator
        t = np.tan(2*np.pi*s.phase/WAVE); return Z0*(z+1j*Z0*t)/(Z0+1j*z*t)
    def pad(s, z, series, shunt):
        v = 1j*s.w*L_VIA*s.k; return par(s.res(shunt)+v, s.res(series)+par(s.res(shunt)+v, s.track(z)))

M = lambda m, c=C, mm=STUB: par(m.stub(mm), m.after_cap(c))
OPTIONS = {
 'Chip with 1 nF only': lambda m: m.after_cap(1e-9),
 'Datasheet circuit, 52.3 ohm': lambda m: par(m.res(52.3), m.after_cap(1e-9)),
 '6 dB attenuator only': lambda m: m.pad(m.after_cap(1e-9), 33, 150),
 '10 dB attenuator only': lambda m: m.pad(m.after_cap(1e-9), *PAD),
 'Match with 1.2 nH coil': lambda m: par(m.coil(1.1e-9, .1e-9), m.after_cap(C)),
 'Match with 3.9 nH coil': lambda m: par(m.coil(3.9e-9, .2e-9), m.after_cap(C)),
 'Stub match': M,
 'Stub match + 3 dB': lambda m: m.pad(M(m), 18, 300),
 'Stub match + 6 dB': lambda m: m.pad(M(m), 33, 150),
 'Stub match + 10 dB': lambda m: m.pad(M(m), *PAD),
 'Same with 2.7 pF (first version)': lambda m: m.pad(M(m, 2.7e-12), *PAD),
 'perfect 50 ohm behind 10 dB': lambda m: m.pad(np.full(m.n, 50+0j), *PAD)}
q = lambda v: ' '.join(f'{x:5.0f}' for x in np.percentile(v, [5, 50, 95]))

if __name__ == '__main__':
    n = 40000; z = lambda x: f'{x.real:.0f}{x.imag:+.0f}j'
    m = Model(); print('chip', z(m.chip[0]), 'RL %.1f' % rl(m.chip)[0], '| after capacitor', z(m.after_cap(C)[0]), '| after stub', z(M(m)[0]), 'RL %.1f' % rl(M(m))[0], '| stub', z(m.stub(STUB)[0]))
    print('\nreturn loss, dB: nominal | with tolerances: worst 5 %, middle, best 5 %')
    for k, f in OPTIONS.items(): print(f'{k:34s}{rl(f(Model()))[0]:5.0f} | {q(rl(f(Model(n))))}')
    print('\ncapacitor, match only, nominal for 0 / 0.15 / 0.3 nH at the pin | match only with tolerances | with 10 dB attenuator')
    for c in (1e-12, 1.2e-12, 1.5e-12, 1.8e-12, 2.2e-12, 2.7e-12):
        o = []
        for l in L_PIN: m = Model(); m.pin = np.array([l]); o.append(f'{rl(M(m, c))[0]:4.0f}')
        print(f'{c*1e12:.1f} pF', *o, '|', q(rl(M(Model(n), c))), '|', q(rl(Model(n).pad(M(Model(n), c), *PAD))))
    print('\nstub length mm, match only, nominal |tolerances'); [print(mm, f'{rl(M(Model(), C, mm))[0]:.0f} |', q(rl(M(Model(n), C, mm)))) for mm in (2.3, 2.6, 2.9, 3.2, 3.5)]
    print('\nfrequency', [(f, round(float(rl(M(Model(f=f*1e9)))[0]))) for f in (5.65, 5.725, 5.8, 5.875, 5.95)])
