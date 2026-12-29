"""Checks against an independently reduced network and known synthetic data."""
import unittest
import numpy as np
from reports.coupler_new_session import read,observe,fit
from reports.coupler_deembed import terminate,line_model,embed,FEED
from reports.coupler_new_fixture import predict,terms,remove_fixture


class NewSession(unittest.TestCase):
    def setUp(self):
        self.configs=read('H')[1]
        rng=np.random.default_rng(16)
        s=rng.normal(size=(4,4))+1j*rng.normal(size=(4,4))
        s=(s+s.T)/2
        self.s=.8*s/np.linalg.svd(s,compute_uv=False)[0]

    def test_per_file_terminations(self):
        gr=.14-.06j;ga=.015j;gb=.07-.04j
        expected=[]
        for src,rx,a,b in self.configs:
            two=terminate(self.s,[src,rx],{a:ga,b:gb})
            expected.append([two[0,0]+two[0,1]*gr*two[1,0]/(1-two[1,1]*gr),
                             two[1,0]/(1-two[1,1]*gr)])
        np.testing.assert_allclose(observe(self.s,gr,self.configs,ga,gb),expected,atol=1e-14)

    def test_recover_known_asymmetric_reciprocal_network_and_receiver(self):
        gr=.14-.06j;ga=.015j;gb=.07-.04j
        y=observe(self.s,gr,self.configs,ga,gb)[None]
        result=fit(np.array([5.8]),self.configs,y,np.array([ga]),np.array([gb]))
        np.testing.assert_allclose(result['S'][0],self.s,atol=1e-7)
        np.testing.assert_allclose(result['gr'][0],gr,atol=1e-7)
        self.assertEqual(result['rank'][0],22)

    def test_fresh_line_model_against_previous_wave_equations(self):
        p=np.array([.03,.04,.08,-.03,.8,-.2,.4,1.1,.12,-.08])
        e00,e11,t,gamma,gr=terms(p)
        lengths=np.array([.0148,.0448,.0948])
        for ga in [0,.02-.03j]:
            actual=predict(p,lengths,ga)
            for i,length in enumerate(lengths):
                rx,matched,tx=line_model(e00,e11,t,gamma,gr,length)
                _,_,tx0=line_model(e00,e11,t,gamma,0,length)
                expected=matched+tx0**2*ga/(1-matched*ga)
                np.testing.assert_allclose(actual[i],[rx,tx,expected],atol=1e-14)

    def test_remove_shared_fixture_from_asymmetric_core(self):
        p=np.array([.03,.04,.08,-.03,.8,-.2,.4,1.1,.12,-.08])
        e00,e11,t,gamma,_=terms(p)
        network=embed(self.s,e00,e11*np.exp(-2*gamma*FEED),t*np.exp(-2*gamma*FEED))
        np.testing.assert_allclose(remove_fixture(network,p),self.s,atol=1e-13)


if __name__=='__main__':unittest.main()
