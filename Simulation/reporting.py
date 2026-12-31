from __future__ import annotations

import copy
import json
import math
from dataclasses import asdict
from pathlib import Path
from typing import Any

from config import ENGINE_VERSION, configuration_hash
from graph.node_graph import NodeGraph
from graph.registry import _BLOCK_REGISTRY
from scenario import apply_overrides
from uncertainty import evaluate, corner_envelope


def calculate_document(document: dict[str, Any], load_warnings: list[str] | None = None) -> dict:
    scenarios = document.get("scenarios") or [
        {"id": "base", "label": "Base configuration", "overrides": {}}
    ]
    snr_min_db = None
    results = []
    for scenario in scenarios:
        scenario_document = copy.deepcopy(document)
        apply_overrides(scenario_document, scenario.get("overrides", {}))
        nominal = evaluate(scenario_document, snr_min_db)
        metrics = nominal["metrics"]
        scenario_warnings: list[str] = []
        envelope = corner_envelope(scenario_document, nominal, snr_min_db)
        for check in nominal["level_checks"]:
            if check["status"] != "pass":
                scenario_warnings.append(f"{check['block']} {check['port']}: {check['status']} ({check['origin']}).")
        for row in nominal["budget"]:
            margin = envelope["budget"][row["block_id"]].get("headroom_db")
            if margin is not None and margin["min"] < 0:
                scenario_warnings.append(f"{row['label']}: ADC overload at a tolerance corner ({margin['min']:.2f} dB headroom); linear results are invalid there.")
        results.append({
            "id": scenario["id"],
            "label": scenario.get("label", scenario["id"]),
            "overrides": copy.deepcopy(scenario.get("overrides", {})),
            "metrics": metrics,
            "fft_metrics": nominal.get("fft_metrics", {}),
            "budget": nominal["budget"],
            "lo_outputs": nominal["lo_outputs"],
            "level_checks": nominal["level_checks"],
            "tolerance_envelope": envelope,
            "warnings": scenario_warnings,
        })

    return _finite_values({
        "report_schema_version": 3,
        "source_configuration": copy.deepcopy(document),
        "engine_version": ENGINE_VERSION,
        "source_configuration_sha256": configuration_hash(document),
        "design": copy.deepcopy(document.get("design", {})),
        "environment": copy.deepcopy(document.get("environment", {})),
        "analysis_settings": copy.deepcopy(document.get("analyses", {})),
        "configuration_warnings": list(load_warnings or []),
        "open_definitions": _open_definitions(document),
        "scenarios": results,
    })


def write_results_json(results: dict, path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")


def write_markdown_report(document: dict, results: dict, path: str | Path, html_path: str | Path | None = None) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    design = results.get("design", {})
    lines = [
        f"# {design.get('name', 'ToyRadar')} {design.get('revision', '')} — Generated Results".strip(),
        "",
        "> [!warning] Generated file",
        "> Do not edit this page manually. Regenerate it from the executable `.toyradar` configuration.",
        "",
        f"- Engine version: `{results['engine_version']}`",
        f"- Configuration SHA-256: `{results['source_configuration_sha256']}`",
        "- Detection threshold is configured on each Range FFT block.",
        "",
        "## Configuration",
        "",
        "| Block | Part | Parameter | Value |",
        "| --- | --- | --- | ---: |",
    ]
    for block_data in document.get("blocks", []):
        cls = _BLOCK_REGISTRY[block_data["type"]]
        template = cls()
        metadata = block_data.get("parameter_metadata", {})
        first = True
        for key, value in block_data["params"].items():
            spec = template.param_specs[key]
            unit = f" {spec.unit}" if spec.unit else ""
            lines.append(
                "| "
                + " | ".join([
                    _md(block_data["name"] if first else ""),
                    _md(block_data.get("part_number", "") if first else ""),
                    _md(spec.label),
                    _md(f"{_format_value(value)}{unit}"),
                ])
                + " |"
            )
            first = False

    lines.extend(["", "## Scenario summary", ""])
    lines.extend([
        "| Scenario | Range (m) | RCS (dBsm) | TX attenuation (dB) | SNR (dB) | Maximum range (m) | Range resolution (m) | Beat frequency (kHz) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for scenario in results["scenarios"]:
        overrides = scenario["overrides"]
        target = overrides.get("target", {})
        tx_att = overrides.get("tx_attenuator", {})
        metrics = scenario["metrics"]
        lines.append(
            "| "
            + " | ".join([
                _md(scenario["label"]),
                _format_number(target.get("distance_m")),
                _format_number(target.get("rcs_dbsm")),
                _format_number(tx_att.get("attenuation_db")),
                _format_number(metrics.get("snr_db")),
                _format_number(metrics.get("max_range_m")),
                _format_number(metrics.get("range_resolution_m")),
                _format_number(_divide(metrics.get("beat_freq_hz"), 1000.0)),
            ])
            + " |"
        )

    scenario_warnings = [
        (scenario["label"], warning)
        for scenario in results["scenarios"]
        for warning in scenario.get("warnings", [])
    ]
    if scenario_warnings:
        lines.extend(["", "### Scenario warnings", ""])
        for label, warning in scenario_warnings:
            lines.append(f"- **{_md(label)}:** {_md(warning)}")

    if results["open_definitions"]:
        lines.extend(["", "## Open definitions", ""])
        for item in results["open_definitions"]:
            note = f" — {item['note']}" if item.get("note") else ""
            lines.append(f"- **{_md(item['location'])}**{note}")

    for scenario in results["scenarios"]:
        lines.extend([
            "",
            f"## Link budget — {_md(scenario['label'])}",
            "",
            "| Stage | Part | Domain | Target signal | Target + leakage | Noise | Target SNR (dB) |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: |",
        ])
        for row in scenario["budget"]:
            unit = row["unit"]
            lines.append(
                "| "
                + " | ".join([
                    _md(row["label"]),
                    _md(row.get("part_number", "")),
                    row["domain"],
                    f"{_format_nominal_level(row['signal_level'], unit)} {unit}",
                    "" if row.get('total_level') is None else f"{_format_nominal_level(row['total_level'], unit)} {unit}",
                    f"{_format_number(row['noise_level'])} {unit}",
                    _format_number(row["snr_db"]),
                ])
                + " |"
            )

    lines.extend(["", "## Tolerance corridors", "", "Model endpoint envelopes, not statistical confidence intervals. Provisional inputs do not qualify hardware.", "", "| Scenario | Nominal SNR (dB) | Minimum (dB) | Maximum (dB) | Corners |", "| --- | ---: | ---: | ---: | ---: |"])
    for case in results["scenarios"]:
        env = case["tolerance_envelope"]
        band = env["metrics"]["snr_db"]
        lines.append(f"| {_md(case['label'])} | {case['metrics']['snr_db']:.3f} | {band['min']:.3f} | {band['max']:.3f} | {env['corner_count']} |")
    lines.extend(["", "## Detection and operating limits", "", "ADC threshold is in per-channel RMS LSBs (0 disables). SNR remains analytical even below the threshold. Range is bounded by ADC and SNR, conditional on stage validity; configured stage limits are checked at each scenario, not extrapolated to range.", "", "| Scenario | Nominal detectable | Passing corners | ADC/SNR range corridor (m) |", "| --- | --- | ---: | --- |"])
    for case in results["scenarios"]:
        env = case["tolerance_envelope"]
        band = env["metrics"]["max_range_m"]
        count = env["detection"]
        lines.append(f"| {_md(case['label'])} | {case['metrics']['detectable']} | {count['passed']}/{count['evaluated']} | {band['min']:.2f} – {band['max']:.2f} |")
    for case in results["scenarios"]:
        lines.extend(["", f"### Stage limits — {_md(case['label'])}", ""])
        for check in case.get("level_checks", []):
            bounds = case['tolerance_envelope']['level_checks'][check['id']]
            lines.append(f"- {check['block']} / {check['port']}: {_format_nominal_level(check['value'], check['unit'])} {check['unit']}; min={check['minimum']}, max={check['maximum']}; {check['status']}; passing corners {bounds['passed']}/{bounds['evaluated']}.")
    if html_path is not None:
        import os
        from urllib.parse import quote
        relative = quote(Path(os.path.relpath(Path(html_path), destination.parent)).as_posix())
        preview = quote(Path(os.path.relpath(Path(html_path).with_suffix('.png'), destination.parent)).as_posix())
        lines[7:7] = [f"[Open interactive HTML report]({relative})", "", f"![Tolerance overview]({preview})", ""]
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _open_definitions(document: dict) -> list[dict[str, str]]:
    types = {b['type'] for b in document['blocks']}
    items = [{'location': 'Hardware qualification', 'note': 'Gain/loss tolerances and typical operating screens require validation at actual supply, temperature and loading.'}]
    if 'SumBlock' in types:
        items.append({'location': 'RF summation / leakage', 'note': 'Budget levels include the combined signal; detection SNR tracks the wanted rf_in input. Waveforms add coherently and the ADC clips. Analytical levels use phase-averaged powers and independent noise, without predicting leakage sidelobes, coherent cancellation, or analog compression distortion.'})
    if 'ADCBlock' in types:
        items.append({'location': 'ADC model', 'note': 'Ideal quantization; engineering RMS signal threshold. Leakage, DC offset, jitter and measured ENOB are not modeled.'})
    if 'RangeFFTBlock' in types:
        items.append({'location': 'FFT model', 'note': 'White uncorrelated noise and one-ramp acquisition; detection uses the selected FFT block threshold.'})
    if any(b.get('params', {}).get('reset_idle_ms', 0)>0 for b in document['blocks']):
        items.append({'location': 'Inter-chirp idle', 'note': 'Used in repetition-time/velocity calculations only; waveform samples omit the idle interval.'})
    items.append({'location': 'Analog model', 'note': 'Linear signal propagation; compression limits flag violations without modeling distortion. LO drive checks are static; phase noise and settling are not propagated into detection.'})
    return items


def _finite_values(value: Any) -> Any:
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: _finite_values(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_finite_values(item) for item in value]
    return value


def _format_value(value: Any) -> str:
    return (
        f"{value:g}"
        if isinstance(value, (int, float)) and not isinstance(value, bool)
        else str(value)
    )


def _format_number(value: Any) -> str:
    if value is None:
        return "—"
    return f"{value:.3f}".rstrip("0").rstrip(".")


def _format_nominal_level(value: Any, unit: str = '') -> str:
    if value is None:
        return '—'
    # Preserve small voltage magnitudes rather than displaying them as zero.
    if unit.startswith('V_') and 0 < abs(value) < 0.01:
        return f'{value:.2e}'
    return f'{value:.2f}'


def _divide(value: Any, divisor: float) -> float | None:
    return None if value is None else value / divisor


def _md(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def write_html_report(document: dict, results: dict, path: str | Path) -> None:
    """Self-contained interactive report. RF and IF retain separate physical units."""
    from html import escape
    import plotly.graph_objects as go
    from limit_plots import budget_limit_overlays
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    title = f"{results['design'].get('name', 'ToyRadar')} {results['design'].get('revision', '')}"
    esc = lambda value: escape(str(value))
    sections = []
    from graph_paths import lo_branch_ids
    lo_ids = lo_branch_ids(document)
    include_js = True
    for case_index, case in enumerate(results['scenarios']):
        env = case['tolerance_envelope']
        plots = []
        for domain, field, ylabel in [('RF', 'signal_level', 'RF signal (dBm)'),
                                       ('IF', 'signal_level', 'IF signal (dBV RMS)'),
                                       (None, 'snr_db', 'SNR (dB)')]:
            rows = [r for r in case['budget'] if r['block_id'] not in lo_ids and (domain is None or r['domain'] == domain)]
            labels = [r['label'] for r in rows]
            positions = list(range(len(rows)))
            low = [env['budget'][r['block_id']][field]['min'] for r in rows]
            high = [env['budget'][r['block_id']][field]['max'] for r in rows]
            fig = go.Figure()
            fig.add_scatter(x=positions, y=low, name='Lower corner', mode='lines', line=dict(width=0), hovertemplate='%{x}<br>Lower: %{y:.3f}<extra></extra>')
            fig.add_scatter(x=positions, y=high, name='Corner envelope', mode='lines', fill='tonexty', fillcolor='rgba(43,132,190,0.20)', line=dict(width=0), hovertemplate='%{x}<br>Upper: %{y:.3f}<extra></extra>')
            fig.add_scatter(x=positions, y=[r[field] for r in rows], name='Nominal', mode='lines+markers', line=dict(color='#167aab', width=3))
            if domain:
                fig.add_scatter(x=positions, y=[r['noise_level'] for r in rows], name='Nominal noise', mode='lines+markers', line=dict(color='#c86b30', dash='dot'))
                totals = [(x, r['total_level']) for x, r in zip(positions, rows) if r.get('total_level') is not None]
                if totals:
                    fig.add_scatter(x=[x for x, _ in totals], y=[y for _, y in totals], name='Nominal target + leakage', mode='lines+markers', line=dict(color='#9467bd', dash='dash'))
            elif domain is None:
                fig.add_hline(y=case['metrics'].get('snr_threshold_db', 10), line_dash='dash', line_color='#c86b30', annotation_text='Selected FFT detection threshold')
            if domain:
                overlays = budget_limit_overlays(document, case.get('level_checks', []), rows)
                for side in ('Input', 'Output'):
                    for bound in ('min', 'max'):
                        selected = [o for o in overlays if o['side']==side and o['bound']==bound]
                        if selected:
                            fig.add_scatter(x=[o['x'] for o in selected], y=[o['y'] for o in selected],
                                            mode='markers', name=f'{side} {bound} limit',
                                            marker=dict(symbol=('triangle-up' if bound=='min' else 'triangle-down') + ('-open' if side=='Input' else ''), size=12, color='#b33c45' if bound=='max' else '#88702a', line=dict(width=2)),
                                            text=[o['label'] for o in selected], hovertemplate='%{text}<br>Plot level: %{y:.3f}<extra></extra>')
            fig.update_xaxes(tickmode='array', tickvals=positions, ticktext=labels)
            fig.update_layout(template='plotly_white', title=ylabel, yaxis_title=ylabel, height=460,
                              margin=dict(l=65,r=25,t=60,b=155), legend=dict(orientation='h', y=-0.4),
                              font=dict(family='Segoe UI, sans-serif'), hovermode='x unified')
            plots.append(fig.to_html(full_html=False, include_plotlyjs=include_js,
                                     div_id=f'case-{case_index}-{domain or "snr"}', config={'responsive': True, 'displaylogo': False}))
            include_js = False
        table_rows = ''.join('<tr>' + ''.join(f'<td>{esc(v)}</td>' for v in [
            r['label'], r['unit'], _format_nominal_level(r['signal_level'], r['unit']),
            f"{_format_number(env['budget'][r['block_id']]['signal_level']['min'])} … {_format_number(env['budget'][r['block_id']]['signal_level']['max'])}",
            '' if r.get('total_level') is None else _format_nominal_level(r['total_level'], r['unit']),
            _format_number(r['noise_level']), _format_number(r['snr_db']), _format_number(r.get('headroom_db')), r.get('validity', 'open')]) + '</tr>' for r in case['budget'])
        warnings = ''.join(f'<li>{esc(w)}</li>' for w in case.get('warnings', []))
        limit_rows = []
        for check in case.get('level_checks', []):
            band = env['level_checks'][check['id']]
            levels = band.get('value', {})
            problem = check['status'] != 'pass' or band['passed'] < band['evaluated']
            status = check['status'] if check['status'] != 'pass' else 'Corner violation' if problem else 'Pass'
            port = esc(check['block']+' / '+check['port'])
            values = [check['unit'], _format_nominal_level(check['minimum'], check['unit']),
                      _format_nominal_level(check['maximum'], check['unit']),
                      _format_nominal_level(check['value'], check['unit']),
                      _format_nominal_level(levels.get('min'), check['unit']),
                      _format_nominal_level(levels.get('max'), check['unit']),
                      status, f"{band['passed']}/{band['evaluated']}"]
            row_class = ' class="problem"' if problem else ''
            limit_rows.append(f'<tr{row_class}><td>{port}</td>'+''.join(f'<td>{esc(v)}</td>' for v in values)+'</tr>')
        limits_html = '<h3>Stage operating levels</h3><p>Allowed min/max are the operating limits. Lowest/highest levels are the actual signal extremes across the tolerance cases, including nominal. Red rows indicate a nominal violation, an unavailable level, or at least one failing corner. Corner violation means nominal passes but some tolerance cases fail. Passing corners counts tested combinations, not probability. This table checks all configured ports; each FFT detection result uses its connected upstream path.</p><p>Plot markers: open triangles are input limits; filled triangles are output limits. Up/down marks minimum/maximum. Voltage values are differential signal magnitudes; zero volts has no finite dBV marker.</p><div class="table-wrap"><table class="limits-table"><tr><th>Stage / port</th><th>Unit</th><th>Allowed min</th><th>Allowed max</th><th>Nominal level</th><th>Lowest level</th><th>Highest level</th><th>Status</th><th>Passing corners</th></tr>'+''.join(limit_rows)+'</table></div>'

        fft_rows = []
        for bid, metrics in case.get('fft_metrics', {}).items():
            name = next(b['name'] for b in document['blocks'] if b['id']==bid)
            bounds = env.get('fft_metrics', {}).get(bid, {})
            bad = not metrics['detectable'] or bounds.get('passed', 0) < bounds.get('evaluated', 0)
            cls = ' class="problem"' if bad else ''
            values = [name, f"{metrics['snr_threshold_db']:.2f}", f"{metrics['snr_db']:.2f}", 'Detectable' if metrics['detectable'] else 'Below threshold / limit violation', f"{bounds.get('passed', 0)}/{bounds.get('evaluated', 0)}"]
            fft_rows.append(f'<tr{cls}>'+''.join(f'<td>{esc(v)}</td>' for v in values)+'</tr>')
        fft_html = '<h3>Detection by FFT output</h3><table><tr><th>FFT block</th><th>Required SNR (dB)</th><th>Actual SNR (dB)</th><th>Nominal detection</th><th>Passing corners</th></tr>'+''.join(fft_rows)+'</table>' if fft_rows else ''
        sections.append(f'<section id="case-{case_index}"><h2>{esc(case["label"])}</h2><p>{env["corner_count"]:,} corners + nominal. {esc(env["interpretation"])}</p><ul>{warnings}</ul>{"".join(plots)}{fft_html}{limits_html}<details><summary>Numerical checkpoints</summary><table><tr><th>Stage</th><th>Unit</th><th>Nominal signal</th><th>Signal corridor</th><th>Target + leakage</th><th>Nominal noise</th><th>SNR</th><th>Headroom (dB)</th><th>Validity</th></tr>{table_rows}</table></details></section>')
    parameters = []
    for block in document['blocks']:
        for key, meta in block.get('parameter_metadata', {}).items():
            tol = meta.get('tolerance')
            if tol:
                parameters.append('<tr>' + ''.join(f'<td>{esc(v)}</td>' for v in [block['name'], key, f"−{tol['minus']:g} / +{tol['plus']:g}"]) + '</tr>')
    summary_rows = []
    for i, case in enumerate(results['scenarios']):
        band = case['tolerance_envelope']['metrics']['snr_db']
        detection = case['tolerance_envelope']['detection']
        ranges = case['tolerance_envelope']['metrics']['max_range_m']
        target = case['overrides'].get('target', {})
        row_class = ' class="problem"' if not case['metrics']['detectable'] or detection['passed'] < detection['evaluated'] else ''
        summary_rows.append(f'<tr{row_class}><td><a href="#case-{i}">{esc(case["label"])}</a></td><td>{target.get("distance_m", "base")}</td><td>{case["metrics"]["snr_db"]:.2f}</td><td>{band["min"]:.2f} … {band["max"]:.2f}</td><td>{"detectable" if case["metrics"]["detectable"] else "below threshold / limit violation"}</td><td>{detection["passed"]}/{detection["evaluated"]}</td><td>{case["metrics"]["max_range_m"]:.2f}<br>({ranges["min"]:.2f} … {ranges["max"]:.2f})</td></tr>')

    unresolved = ''.join(f'<li><b>{esc(item["location"])}</b> {esc(item.get("note", ""))}</li>' for item in results['open_definitions'])
    processing_rows = ''.join('<tr>' + ''.join(f'<td>{esc(v)}</td>' for v in [c['label'], c['metrics']['acquired_samples'], _format_number(c['metrics']['observed_bandwidth_hz']/1e6), _format_number(c['metrics']['range_resolution_m']), _format_number(c['metrics']['range_bin_spacing_m']), _format_number(c['metrics']['window_enbw_bins'])]) + '</tr>' for c in results['scenarios'])
    inputs = copy.deepcopy(results['source_configuration'])
    for block in inputs.get('blocks', []):
        block.pop('source', None)
        for rule in block.get('level_limits', {}).values():
            for key in ('source', 'conditions', 'note', 'status'):
                rule.pop(key, None)
        for metadata in block.get('parameter_metadata', {}).values():
            for key in ('source', 'note', 'status'):
                metadata.pop(key, None)
            tolerance = metadata.get('tolerance', {})
            for key in ('source', 'status'):
                tolerance.pop(key, None)
    source = esc(json.dumps(inputs, indent=2, ensure_ascii=False))
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · Simulation report</title>
<style>body{{margin:0;background:#f1f5f8;color:#243746;font:16px/1.55 'Segoe UI',sans-serif}}main{{max-width:1480px;margin:auto;padding:38px 24px}}header{{background:#153b50;color:white;padding:34px;border-radius:16px}}h1{{font-size:36px;margin:8px 0}}h2{{color:#153b50}}.eyebrow{{text-transform:uppercase;letter-spacing:.16em;font-size:12px}}section{{background:white;padding:28px;margin-top:24px;border-radius:14px;box-shadow:0 3px 14px #163b5010}}.notice{{border-left:5px solid #d99032;background:#fff7e9;padding:16px;margin:20px 0}}table{{width:100%;border-collapse:collapse;table-layout:fixed;font-size:12px;line-height:1.4}}td,th{{padding:8px 6px;text-align:left;vertical-align:top;border-bottom:1px solid #e0e8ee;overflow-wrap:anywhere}}table th:first-child{{width:20%}}.limits-table{{font-size:12px}}.problem td{{background:#fff0f0;color:#8f2028}}.problem td:first-child{{border-left:3px solid #c34750}}.table-wrap{{overflow-x:auto}}th{{color:#537082}}a{{color:#137eaf}}code{{overflow-wrap:anywhere}}pre{{white-space:pre-wrap;font-size:12px}}summary{{cursor:pointer;font-weight:600}}@media(max-width:700px){{main{{padding:12px}}section{{padding:12px;overflow-x:auto}}h1{{font-size:28px}}}}</style></head><body><main>
<header><div class="eyebrow">Engineering analysis · {esc(results['engine_version'])}</div><h1>{esc(title)}</h1><p>Nominal performance and component tolerance corridors</p><small>Configuration SHA-256 <code>{esc(results['source_configuration_sha256'])}</code></small></header>
<div class="notice"><b>Provisional model results — hardware closure remains open.</b> Tolerances are independent bounded deviations. Envelopes include all configured endpoint combinations; they are neither percentiles nor detection guarantees. Unspecified effects are excluded. Obsidian design notes remain authoritative.</div>
<section><h2>Scenario overview</h2><p>Detectability requires the configured ADC threshold, SNR criterion, and operating limits on the selected FFT’s connected upstream path to pass. Finite analytical SNR can still be shown for an undetectable target. Range is limited by ADC threshold and SNR; it is conditional on stage validity and does not extrapolate arbitrary stage limits.</p><div style="overflow-x:auto"><table><tr><th>Scenario</th><th>Target (m)</th><th>Analytical SNR (dB)</th><th>SNR corridor (dB)</th><th>Nominal detection</th><th>Passing corners</th><th>ADC/SNR range estimate (m), corridor</th></tr>{''.join(summary_rows)}</table></div></section>
<section><h2>Acquisition and FFT conventions</h2><p>ADC minimum signal defaults to 0.5 LSB RMS per channel and is configurable on the ADC block (0 disables). This is an engineering detectability rule, separate from ideal quantization noise. Ideal bipolar ADC: differential span = 2 × peak magnitude, LSB = span / 2^bits, quantization RMS = LSB / √12. FFT noise assumes white uncorrelated sampled noise. Zero padding changes bin spacing, not physical resolution.</p><table><tr><th>Scenario</th><th>Used samples</th><th>Observed sweep (MHz)</th><th>Resolution (m)</th><th>Bin spacing (m)</th><th>Window ENBW (bins)</th></tr>{processing_rows}</table></section>
{''.join(sections)}
<section><h2>Tolerance assumptions</h2><p>Absolute parameter-unit deviations around each scenario's effective nominal. Shared upstream blocks vary once for every downstream branch. No probability distribution is assumed.</p><table><tr><th>Block</th><th>Parameter</th><th>Deviation</th></tr>{''.join(parameters)}</table></section>

<section><h2>Open definitions and model limits</h2><ul>{unresolved}</ul><p>RF levels are dBm; IF levels are RMS dBV. FFT output noise is per bin; upstream noise is integrated analog noise. Range extrapolation uses the current analytical SNR convention. ADC hardware qualification, acquisition timing, compression, leakage and LO validity require closure before these results qualify hardware.</p></section>
<section><details><summary>Simulation input values</summary><pre>{source}</pre></details></section></main></body></html>'''
    destination.write_text(page, encoding='utf-8')
    write_static_overview(results, destination.with_suffix('.png'))


def write_static_overview(results: dict, path: str | Path) -> None:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    cases = results['scenarios']
    fig, ax = plt.subplots(figsize=(10, 4.8), layout='constrained')
    x = list(range(len(cases)))
    nominal = [c['metrics']['snr_db'] for c in cases]
    lower = [c['tolerance_envelope']['metrics']['snr_db']['min'] for c in cases]
    upper = [c['tolerance_envelope']['metrics']['snr_db']['max'] for c in cases]
    ax.errorbar(x, nominal, yerr=[[n-l for n,l in zip(nominal,lower)], [u-n for n,u in zip(nominal,upper)]], fmt='o', capsize=8, color='#167aab', label='Nominal and corner envelope')
    ax.plot(x, [c['metrics'].get('snr_threshold_db',10) for c in cases], color='#c86b30', linestyle='--', marker='x', label='FFT detection threshold')
    ax.set_xticks(x, [c['label'].replace(', ', '\n') for c in cases])
    ax.set_ylabel('Post-FFT SNR (dB)')
    ax.set_title('Provisional simulation · component tolerance envelope')
    ax.grid(axis='y', alpha=.2)
    ax.legend()
    fig.savefig(path, dpi=150)
    plt.close(fig)
