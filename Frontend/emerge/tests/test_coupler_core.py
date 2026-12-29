"""Known-answer checks of the extraction used by the current notes."""
import unittest
import numpy as np
from coupon_10mm.launch_extraction import C0, coupon, extract
from coupon_10mm.report_launch import one_port_calibration, plane_candidates
from reports.coupler_core import add_fixture, fit_board, s21_reference, split_leakage
from reports.coupler_new_fixture import remove_fixture, terms
from reports.coupler_new_session import matrix, observe, read, disc


class CouplerCore(unittest.TestCase):
    def test_board_fit_recovers_network_receiver_and_load_b(self):
        configs = read('H')[1]
        rng = np.random.default_rng(3)
        s = rng.normal(size=(4, 4))+1j*rng.normal(size=(4, 4))
        s = (s+s.T)/2
        s *= .8/np.linalg.svd(s, compute_uv=False)[0]
        ga, gb, gr = .015j, .10+.04j, .14-.06j
        p = fit_board(configs, observe(s, gr, configs, ga, gb), ga, .06+.07j).x
        np.testing.assert_allclose(matrix(p), s, atol=1e-6)
        np.testing.assert_allclose([disc(p[20]+1j*p[21]), disc(p[22]+1j*p[23])], [gr, gb], atol=1e-6)

    def test_leakage_split_recovers_constant_and_echo(self):
        f = np.linspace(5.3, 6.3, 401)
        through = .7*np.exp(-2j*np.pi*f*.6)
        echo = (.2-.15j)*through*np.exp(-2j*np.pi*(f-5.8)*.2)
        out = split_leakage(f, -.18+.02j+echo, through)
        self.assertAlmostEqual(abs(out['constant']-(-.18+.02j)), 0, places=10)
        np.testing.assert_allclose(out['echo'], echo, atol=1e-10)

    def test_add_fixture_is_inverse_of_remove_fixture(self):
        rng = np.random.default_rng(5)
        core = .2*(rng.normal(size=(4, 4))+1j*rng.normal(size=(4, 4)))
        p = np.array([.1, -.05, -.08, .17, -.3, -.85, .5, .6, .1, .05])
        np.testing.assert_allclose(remove_fixture(add_fixture(core, *terms(p)[:4]), p), core, atol=1e-12)

    def test_launch_from_two_symmetric_coupons(self):
        f = np.array([5.3e9, 5.8e9, 6.3e9])
        e00, e11, t = .1-.08j, -.05+.17j, .9*np.exp(-1.9j)
        gamma = 4.6+2j*np.pi*f*np.sqrt(3.5)/C0
        s = [np.column_stack(coupon(e00, e11, t, gamma, l)) for l in (.0148, .0218)]
        out = extract(f, *s, .0148, .0218)
        for name, value in (('S11', e00), ('S22', e11), ('gamma', gamma)):
            np.testing.assert_allclose(out[name], np.broadcast_to(value, 3), rtol=1e-6)
        np.testing.assert_allclose(out['S21']**2, np.full(3, t), rtol=1e-6)

    def test_s21_delay_is_recovered_from_a_lossless_launch(self):
        f = np.linspace(5.3, 6.3, 41)
        a, b, r = np.radians(130-40*(f-5.8)), np.radians(25+5*(f-5.8)), .2
        t = -(1-r*r)*np.exp(1j*(a+b))                      # lossless and reciprocal
        c = np.exp(-2j*np.pi*f*.0235)                      # 23.5 ps too much delay in every S21 file
        e11, t = r*np.exp(1j*b)/c, t*c                     # what the launch fit then returns
        params = np.column_stack([r*np.cos(a), r*np.sin(a), e11.real, e11.imag, t.real, t.imag]+[np.zeros(len(f))]*4)
        out = s21_reference(f, params)
        self.assertAlmostEqual(out['estimate_ps'], 23.5, places=6)

    def test_plane_finder_chooses_the_right_repeat(self):
        f, fs = np.linspace(5.3, 6.3, 117), np.linspace(5.3, 6.3, 11)
        sim = lambda x: .2*np.exp(1j*np.radians(-90-45*(x-5.8)))
        found = plane_candidates(f, sim(f)*np.exp(-4j*np.pi*f*-.047), fs, sim(fs))
        self.assertGreater(len(found), 1)
        self.assertAlmostEqual(max(found, key=lambda c: c['agreement'])['ps'], -47, delta=.2)


    def test_calibration_part_lengths_and_the_planes(self):
        f = np.linspace(5.3, 6.3, 11)
        true, turn = .2*np.exp(-1j*f), np.exp(-4j*np.pi*f*.054)
        np.testing.assert_allclose(one_port_calibration(true, 1, -1, 0), true, atol=1e-12)
        # 54 ps long open and short: the plane moves 54 ps into the board
        np.testing.assert_allclose(one_port_calibration(true, turn, -turn, 0), true/turn, atol=1e-12)
        # a slightly reflecting load adds an error of about its own size, however long it is
        error = one_port_calibration(true, 1, -1, .01*np.exp(-4j*np.pi*f*.3))-true
        self.assertLess(abs(error).max(), .0105)


if __name__ == '__main__':
    unittest.main()
