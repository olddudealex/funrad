"""Independent wave-equation checks, not fits to the measured coupon."""
import unittest
import numpy as np
from reports.coupler_deembed import embed, line_model, terminate, core_matrix, observe, H_FILES


class WaveEquations(unittest.TestCase):
    def test_line_against_direct_wave_solve(self):
        h=.82*np.exp(-.4j);t=h*h;e00=.08+.03j;e11=.12-.05j
        gamma=4+220j;length=.0448;x=np.exp(-gamma*length)
        for gr in [0,.15+.11j]:
            # Unknowns [u, v, b2, a2]; solve the four connection equations.
            matrix=np.array([[1,-e11,0,0],[-e11*x*x,1,0,-h*x],
                             [-h*x,0,1,-e00],[0,0,-gr,1]],complex)
            u,v,b2,a2=np.linalg.solve(matrix,[h,0,0,0])
            s11rx,s11term,s21rx=line_model(e00,e11,t,gamma,gr,length)
            np.testing.assert_allclose([s11rx,s21rx],[e00+h*v,b2],atol=1e-13)
            if gr==0:np.testing.assert_allclose(s11rx,s11term,atol=1e-13)

    def test_four_port_against_internal_wave_solve_and_inverse(self):
        rng=np.random.default_rng(42)
        for _ in range(12):
            core=rng.normal(size=(4,4))+1j*rng.normal(size=(4,4))
            core=(core+core.T)/2;core*=.7/np.linalg.svd(core,compute_uv=False)[0]
            f11=.04*np.exp(1j*rng.uniform(-3,3,4))
            f22=.09*np.exp(1j*rng.uniform(-3,3,4))
            h=.85*np.exp(1j*rng.uniform(-1,1,4));H=np.diag(h);F=np.diag(f22)
            total=embed(core,f11,f22,h*h)
            # [c - F*d = H*a; -core*c + d = 0], for four source vectors.
            waves=np.linalg.solve(np.block([[np.eye(4),-F],[-core,np.eye(4)]]),
                                  np.vstack([H,np.zeros((4,4))]))
            np.testing.assert_allclose(total,np.diag(f11)+H@waves[4:],atol=1e-13)
            X=np.diag(1/h)@(total-np.diag(f11))@np.diag(1/h)
            recovered=np.linalg.solve(np.eye(4)+X@F,X)
            np.testing.assert_allclose(recovered,core,atol=1e-13)

    def test_load_elimination_against_full_wave_solve(self):
        s=np.array([[.1,.7,.1,.01],[.7,.1,.01,.1],[.1,.01,.1,.7],[.01,.1,.7,.1]],complex)
        g={1:.2+.1j,2:-.1j}
        reduced=terminate(s,[0,3],g)
        G=np.diag([0,g[1],g[2],0])
        for j,port in enumerate([0,3]):
            source=np.eye(4)[:,port]
            a=np.linalg.solve(np.eye(4)-G@s,source)
            np.testing.assert_allclose(reduced[:,j],(s@a)[[0,3]],atol=1e-13)
        np.testing.assert_allclose(terminate(s,[0,3],{1:0,2:0}),s[np.ix_([0,3],[0,3])])

    def test_common_fixture_change_can_preserve_all_observations(self):
        core=core_matrix(.08+.02j,.8-.1j,.12j,.008)
        outer=embed(core,.04+.01j,.09-.03j,.7-.2j)
        loads={name:np.array([value]) for name,value in
               zip('abc',[.01j,.1+.03j,.005-.01j])}
        expected=observe(outer,H_FILES,loads,0,.1j)
        eye=np.eye(4)
        for f11,f22,t in [(0,0,.7-.2j),(.06+.01j,.13-.05j,.65-.23j),
                          (.04+.01j,(.09-.03j)*np.exp(1j*np.pi/3),.7-.2j)]:
            X=(outer-f11*eye)/t
            changed_core=np.linalg.solve(eye+X*f22,X)
            changed_outer=embed(changed_core,f11,f22,t)
            np.testing.assert_allclose(changed_outer,outer,atol=1e-13)
            np.testing.assert_allclose(observe(changed_outer,H_FILES,loads,0,.1j),expected,atol=1e-13)
            # The transformed core still has the model's mirror-symmetric form.
            np.testing.assert_allclose(changed_core,core_matrix(*changed_core[0]),atol=1e-13)


if __name__=='__main__':unittest.main()
