# Shared KiCad libraries

Symbols and footprints shared by the KiCad projects in `Frontend/kicad/`
(`Frontend/`, `FrontendPCBCoupon/`, `FrontendPCBCouponRevC_Couplers/`, `FrontendPCBCouponRevC_Lines/`). Kept here, outside any one project, so a
part drawn once is usable from all of them.

| Path | Contents |
|---|---|
| `FunRad.kicad_sym` | Component symbols (AD8318, ADL5380, LMX2491, SMA_132289, Wilkinson splitters, ...) |
| `FunRad.pretty/` | Footprints for those parts, the Samtec and SMA connectors, and the EM-derived coupler |

Both are registered under the single nickname **`Frontend`**, so a part is
referenced as `Frontend:<name>` everywhere.

`FunRad_Coupler_5GHz8_Symmetric_15dB` in `FunRad.pretty/` is not an ordinary
footprint — it is etched copper exported from the EM model, with net ties and
stack-up requirements. Read the [coupler workflow and integration notes](../../emerge/README.md) before placing it.

## BWSMA launch for coupon revision B

Use **`Frontend:SMA_BWSMA-KE-P001_EdgeMount_L2Cutout_2.8x4.8mm`**
([footprint](FunRad.pretty/SMA_BWSMA-KE-P001_EdgeMount_L2Cutout_2.8x4.8mm.kicad_mod)).
It copies the original BWSMA pads, six ground stitching holes, fabrication
outline and 3D model, and adds one **In1.Cu (L2) rule area** under signal pad 1.

| Parameter | Footprint coordinates |
|---|---|
| Clearance along the pad | x = −2.4…+2.4 mm (4.8 mm) |
| Clearance across the pad | y = −1.4…+1.4 mm (2.8 mm) |
| Centre | Signal pad 1 / footprint origin |
| Restricted layer | In1.Cu only; L3 and Bottom retained |
| Inside the L2 window | Copper pours, tracks, vias and pads prohibited |

Select this variant for the revision B BWSMA connectors, then **refill zones
with `B`**. The rule area rotates with the footprint. Keep the board's tested
pad-to-0.37 mm trace taper and surrounding ground arrangement; the taper is
board routing, not part of this footprint. The original
`SMA_BWSMA-KE-P001_EdgeMount` remains available for revision A.

The geometry follows the [coupon studies](../../emerge/coupon_10mm/README.md),
including [mesh refinement](../../../Notes/FunRad/Frontend/Coupon/08_MESH_REFINEMENT.md),
the [L3 trial](../../../Notes/FunRad/Frontend/Coupon/09_L3_CUTOUT_RESULTS.md) and
[dielectric sensitivity](../../../Notes/FunRad/Frontend/Coupon/10_DIELECTRIC_SENSITIVITY.md).

KiCad 10.0.5 loaded the footprint and filled a four-layer validation board at
0°, 90°, 180° and 270°. Checks confirm that all 11 pads match the original,
the L2 windows are empty, L2 copper remains 50 µm beyond each edge midpoint,
and L3 / Bottom remain filled beneath the windows. From this library directory:

```powershell
& 'C:\Program Files\KiCad\10.0\bin\python.exe' .\tests\sma_l2_cutout.py
```

The script writes its temporary board and check results under
`Frontend/kicad/validation/sma_l2_cutout/` (ignored by Git).

## BWSMA launch for coupon revision C

**`Frontend:SMA_BWSMA-KE-P001_EdgeMount_Launch2026-12`** has the same pads as the
revision B footprint, plus the top ground 0.5 mm from the signal pad and seven more
ground vias per side. Results are in the
[launch report](../../../Notes/FunRad/Frontend/Coupon/13_LAUNCH_S_PARAMETERS.md).

Two parts of this launch are **not in the footprint** and must be drawn on the board:

- **In1.Cu (L2) opening:** 2.0 mm wide, from the board edge to 5.93 mm behind it
  (5.65 mm counted from the start of the pad). L3 and Bottom stay closed.
- **F.Cu taper:** from the 1.2 mm pad to the 0.37 mm track, 5.08 to 6.27 mm from the board edge.

## Half-wave coupler, 5.8 GHz

Symbol **`Frontend:DirCoupler_HalfWave`**, two footprints:

| Footprint | Coupled length | Size of the copper |
|---|---:|---:|
| `FunRad_Coupler_5GHz8_HalfWave_L13.6` | 13.6 mm (simulated) | 19.2 x 6.3 mm |
| `FunRad_Coupler_5GHz8_HalfWave_L14.0` | 14.0 mm (same outline, 0.4 mm longer) | 19.6 x 6.3 mm |

- Track 0.37 mm, gap 0.43 mm. The copper is the simulated outline without the horizontal feeds:
  it ends on the 45 degree legs, and the track continues straight from there. See the
  [design note](../../../Notes/FunRad/Frontend/Coupler/Half-wave%20Coupler%20Design.md).
- **The pins differ from the comb coupler `DirCoupler`:** 1 in, 2 through,
  3 isolated (beside the input), 4 coupled (far end).
- The footprint opens the solder mask over the coupler. L2 below it must be closed ground.
  Keep ground copper and vias on the top layer at least 2 mm away.
- **Set by hand in Footprint Properties:** pad groups allowed to short, `1,2` and `3,4`, and
  "Allow bridged solder mask apertures between pads". Without them DRC reports the coupler copper as a short.

## Parts for the RX channel, 5.8 GHz

Written by `Frontend_scripts/library_rx.py`.

| Symbol | Footprint | What it is |
|---|---|---|
| `LineMatch_QPL9504_In_5GHz8` | `LineMatch_QPL9504_In_5GHz8_1.6x0.8mm` | Input match of the LNA, copper only |
| `LineMatch_QPL9504_Out_5GHz8` | `LineMatch_QPL9504_Out_5GHz8_1.8x3.4mm` | Output match of the LNA, copper only |
| `Balun_HHM1907B1` | `Balun_TDK_HHM1907B1_1.0x0.5mm` | TDK balun, 4.9 to 5.95 GHz, LCSC C531388 |

- Put the origin of a line piece on the centre of its LNA pad: pin 2 for the input, pin 7 for the output.
- The capacitors and the choke go where they are drawn on F.Fab.
- The wide pieces are 0.15 mm away from the neighbouring LNA pads. Both footprints carry this clearance themselves.
- Simulation and sizes: [LNA Matching](../../../Notes/FunRad/Frontend/LNA%20Matching.md).

## How projects reach these

Each project carries its own `sym-lib-table` and `fp-lib-table`, checked into
git, pointing here with a path relative to the project:

```
(lib (name "Frontend")(type "KiCad")(uri "${KIPRJMOD}/../library/FunRad.kicad_sym")(options "")(descr "FunRad shared symbols"))
```

`${KIPRJMOD}` is the project directory, so nothing has to be configured per
machine and a fresh clone works as-is. This does mean the tables assume the
project sits one level below `library/`; a project at a different depth needs
its own relative path.

Caveats:

- KiCad's **Manage Symbol/Footprint Libraries** dialog writes *absolute* paths.
  After adding a library through the GUI, edit the table back to a
  `${KIPRJMOD}/../library/...` form, or the path breaks on another machine.
- The nickname is `Frontend`, not `FunRad`. It is historical: it is what the
  ~100 `Frontend:` references in the existing schematics, `FunRad.kicad_sym`
  and `Frontend.kicad_pcb` already use, so keeping it avoided touching them.
  Renaming it later is a search/replace across those files plus these tables.
- Do not also register these libraries in KiCad's **global** tables. A global
  entry with the same nickname collides with the project one, its absolute path
  is not in git, and a global entry using `${KIPRJMOD}` resolves against
  whatever project happens to be open — which is how the symbol library was
  wired before and why only one project could see it.

## Adding a part

Draw the symbol into `FunRad.kicad_sym` and its footprint into `FunRad.pretty/`,
set the symbol's Footprint field to `Frontend:<footprint name>`, and both
projects see it with no further changes.

3D models are referenced as `${KICAD10_3DMODEL_DIR}/...` or embedded in the
`.kicad_mod` via `kicad-embed://`. Keep it that way: neither form breaks when a
library or project folder moves.
