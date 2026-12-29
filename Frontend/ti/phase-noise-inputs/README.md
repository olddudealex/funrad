# PLLatinum Sim phase-noise inputs

Prepared from the two user-supplied datasheet screenshots, 8 November 2026. These are datasheet characteristics, not measurements of the assembled device.

## Import

In PLLatinum Sim's Phase Noise tab, load `oscillator_100MHz_LVDS_3V3.txt` as the **OSCin noise trace**, and `vco_25C_Vtune5V_approx.txt` as the **VCO noise trace**. Do not load these as a total/comparison trace if the intention is to use them as component inputs.

The files contain no headers: offset frequency in Hz, TAB, SSB phase noise in dBc/Hz, CRLF. No scaling to 5.8 GHz has been applied to the 100 MHz oscillator trace: the PLL model must propagate reference noise through its own divider/multiplier relationship. Configure the main diagram's reference frequency as 100 MHz if that is the actual circuit frequency. TI's guide says imported traces use the frequency specified on the main diagram.

The primary files use decimal commas, matching this installation's previous `fun_rad_pll.sim.txt` export. The `decimal-point/` directory contains identical values using decimal points for applications/locales requiring them. Check the imported curve's values below; import in the GUI has not been tested here.

## Oscillator

100 MHz, 3.3 V, LVDS. Nine values transcribed directly from the screenshot's marker table, from 10 Hz to 20 MHz. Example checks: 1 kHz = -130.8810 dBc/Hz; 100 kHz = -146.8158 dBc/Hz; 1 MHz = -149.1959 dBc/Hz. The printed jitter is integrated over 12 kHz–20 MHz, not over the full phase-noise plot. Sparse marker interpolation will not preserve narrow spurs or exactly reproduce that jitter.

## VCO

Approximate digitization of the solid +25 C trace at Vtune = +5 V, from 1 kHz to 10 MHz. The dashed temperature curves are not separately digitized: they overlap heavily. Points have approximately 1–2 dB reading uncertainty; the decimal precision does not imply measurement accuracy. Example checks: 100 kHz about -102.5 dBc/Hz; 1 MHz about -124.8 dBc/Hz. The screenshot does not give the RF carrier at this tuning voltage. Verify that operating point against the VCO datasheet before treating this as a measured 5.8 GHz trace.

No points outside the plotted offset ranges are invented. Inspect PLLatinum's behavior outside the imported range; any extrapolated portion is an application/model assumption, not datasheet evidence. No attempt was made to reproduce small trace ripples or individual spurs.

`digitization.json` records all oscillator values, VCO anchor pixels and axis mapping. `sources/` preserves the screenshots. `input-curves.png` is a reconstruction of the imported data, not a new measurement.

Format reference: TI PLLatinum Sim User Guide, section 5.9.1:
https://dr-download.ti.com/design-tools-simulation/design-tool/MD-QR4esNwNCM/1.6.9/PLLatinumSimUsersGuide.pdf
