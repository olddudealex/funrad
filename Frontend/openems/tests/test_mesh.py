"""Check actual copper coverage, symmetry, grading, and port reference planes."""
import json
from pathlib import Path
import unittest
import numpy as np
from coupler.mesh import make_grid,FINE_LEFT,FINE_RIGHT


class OptimizedMesh(unittest.TestCase):
    def setUp(self):
        self.outline=json.loads((Path(__file__).parents[1]/'coupler/copper_outline.json').read_text())
        self.length=self.outline['info']['total_x']
        self.mesh=make_grid(self.length,.2104,.035,.02,'optimized')

    def test_symmetry_grading_and_no_roundoff_cells(self):
        for a in self.mesh.values():
            d=np.diff(a)
            self.assertGreater(d.min(),.01)
            self.assertLess(np.maximum(d[1:]/d[:-1],d[:-1]/d[1:]).max(),1.4)
        np.testing.assert_allclose(self.mesh['x'],self.length-self.mesh['x'][::-1],atol=1e-12)
        np.testing.assert_allclose(self.mesh['y'],-self.mesh['y'][::-1],atol=1e-12)
        for plane in [0.,self.length]:self.assertLess(abs(self.mesh['x']-plane).min(),1e-12)

    def test_every_comb_and_diagonal_has_20um_longitudinal_cells(self):
        def covered(lo,hi):
            return (lo>=FINE_LEFT-1e-9 and hi<=FINE_RIGHT+1e-9) or (
                lo>=self.length-FINE_RIGHT-1e-9 and hi<=self.length-FINE_LEFT+1e-9)
        for poly in self.outline['polygons'][2:]:
            p=np.array(poly);self.assertTrue(covered(p[:,0].min(),p[:,0].max()))
        for poly in self.outline['polygons'][:2]:
            p=np.array(poly)
            for a,b in zip(p,np.roll(p,-1,axis=0)):
                if abs(a[0]-b[0])>1e-7 and abs(a[1]-b[1])>1e-7:
                    self.assertTrue(covered(min(a[0],b[0]),max(a[0],b[0])))
        x=self.mesh['x']
        for lo,hi in [(FINE_LEFT,FINE_RIGHT),(self.length-FINE_RIGHT,self.length-FINE_LEFT)]:
            intersect=(x[:-1]<hi-1e-9)&(x[1:]>lo+1e-9)
            self.assertLessEqual(np.diff(x)[intersect].max(),.02000000001)
        reference=make_grid(self.length,.2104,.035,.02)
        np.testing.assert_array_equal(self.mesh['y'],reference['y'])
        np.testing.assert_array_equal(self.mesh['z'],reference['z'])


if __name__=='__main__':unittest.main()
