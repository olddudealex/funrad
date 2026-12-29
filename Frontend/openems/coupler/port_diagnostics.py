"""Audit the completed first run without launching FDTD.

The voltage-only check fits propagation from three nonuniformly spaced
voltage probes, and uses the same line-wave basis at all four ports.
It does NOT establish an absolute 50-ohm characteristic impedance.
"""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import root


def fit_gamma(v,dl,dr,initial):
    def residual(q):
        g=q[0]+1j*q[1]
        z=(v[0]-v[1]*np.cosh(g*dl))/np.sinh(g*dl)+(v[2]-v[1]*np.cosh(g*dr))/np.sinh(g*dr)
        return [z.real/abs(v[1]),z.imag/abs(v[1])]
    sol=root(residual,[initial.real,initial.imag])
    if np.linalg.norm(sol.fun)>1e-8:raise ValueError('Voltage propagation fit failed')
    return complex(*sol.x)


def separate(v,dl,dr,g):
    # U(s)=a*exp(-g*s)+b*exp(g*s), s points INTO the coupler.
    difference=.5*((v[0]-v[1]*np.cosh(g*dl))/np.sinh(g*dl)
                   +(v[1]*np.cosh(g*dr)-v[2])/np.sinh(g*dr))
    return .5*(v[1]+difference),.5*(v[1]-difference)


def diagnose(folder):
    from .model import build
    meta=json.loads((folder/'model.json').read_text())
    # Keep both owners alive: destroying FDTD can invalidate the native grid
    # even while Python port objects still hold their CSX wrapper.
    fdtd,csx,ports,rebuilt_meta=build(meta['requested_core_step_mm'],1,meta['max_steps'],
                       meta.get('mesh_profile','uniform'),meta.get('excitation_bandwidth_parameter_GHz',1.),meta.get('geometry_kind','comb'))
    voltages=[];native_z=[];spacing=[]
    for p in ports:
        p.ReadUIData(str(folder.resolve()),np.array([5.8e9]))
        native_z.append([float(p.Z_ref[0].real),float(p.Z_ref[0].imag)])
        voltages.append(np.array(p.u_data.ui_f_val)[:,0]);spacing.append(np.abs(p.U_delta)*1e-3)
    # Through signal at P2 is the strongest passive signal, so use it to
    # estimate one common feed propagation constant. Account for unequal
    # left/right probe spacing; the optimized grid does not make them equal.
    g=fit_gamma(voltages[1],*spacing[1],initial=2+230j)
    a,b=np.array([separate(v,*d,g) for v,d in zip(voltages,spacing)]).T
    b=b/a[0];a=a/a[0]
    report=dict(native_inferred_Z_5p8_ohm=native_z,
        native_current_probe_requested_z_mm=[0.,0.],metal_z_mm=[0.,meta['copper_thickness_mm']],
        voltage_only_reference='Common feed line-wave reference, absolute Zc not independently established; not a 50-ohm renormalization',
        voltage_only_gamma_per_m=[g.real,g.imag],
        voltage_only_S1_5p8_dB=(20*np.log10(abs(b))).tolist(),
        voltage_only_apparent_D_5p8_dB=float(20*np.log10(abs(b[2]/b[3]))),
        voltage_only_incident_ratio_5p8_dB=(20*np.log10(abs(a))).tolist(),
        conclusion='Current probes do not enclose the full copper thickness. Native V/I wave ratios are provisional. Voltage-only separation also reveals unwanted incident waves; a pure P1 excitation is not established at all reference planes.')
    (folder/'port_diagnostics.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
