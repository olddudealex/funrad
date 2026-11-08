# Interactive radar reports

Maintained sources live here. Published offline assets live in `Notes/FunRad/Reports/` and are copied into `docs/` by Quartz. Never maintain only the generated site copy.

Build from the repository root:

```powershell
npm ci --prefix Reports
python Reports/leakage/build.py
python Reports/pll-phase-noise/build.py
```

The build runs offline jsdom integration checks with embedded Plotly 2.27.0 and MathJax 3.2.2, and embeds static SVG previews. Dependencies are needed for building only. The two vendor JS bundles in `leakage/` retain their upstream license notices (Plotly MIT; MathJax Apache-2.0).

The leakage simulator snapshot is historical (25 October 2026), intentionally not regenerated from a changing simulator. Its source hashes and assumptions are retained. PLL input files are `Frontend/ti/fun_rad_pll.sim` and `.sim.txt`; only the text curve is parsed. No PLL project settings are inferred from the binary.

Publish via `Notes/generate_static_site.bat` after reviewing unrelated pending vault changes; that script rebuilds the complete site and replaces docs. The `.interactive.htm` extension preserves assets through Quartz. Reports link to each other by relative URLs.
