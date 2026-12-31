from __future__ import annotations
import math
from copy import deepcopy
from collections import defaultdict, deque
from dataclasses import dataclass

from physics.signal import SignalState
from physics.radar_equation import (
    range_resolution_m, max_unambiguous_velocity_ms,
)
from blocks.base import Block
from .connection import Connection
from .registry import _BLOCK_REGISTRY


@dataclass
class RadarMetrics:
    snr_threshold_db: float = 10.0
    detectable: bool = False
    snr_limit_range_m: float = 0.0
    adc_limit_range_m: float | None = None
    adc_margin_db: float | None = None
    acquired_samples: int = 0
    range_bin_spacing_m: float = 0.0
    observed_bandwidth_hz: float = 0.0
    window_coherent_gain: float = 1.0
    window_enbw_bins: float = 1.0
    range_resolution_m: float = 0.0
    max_range_m: float = 0.0
    max_doppler_velocity_ms: float = 0.0
    beat_freq_hz: float = 0.0
    snr_db: float = 0.0
    bandwidth_hz: float = 0.0
    center_freq_hz: float = 0.0
    chirp_duration_s: float = 0.0


class NodeGraph:
    """Manages all blocks and their connections; runs the simulation."""

    def __init__(self):
        self.blocks: dict[str, Block] = {}
        self.connections: list[Connection] = []
        self._last_signals: dict[str, dict[str, SignalState]] = {}
        self.document_metadata: dict = {
            "schema_version": 1,
            "design": {"name": "Untitled", "revision": "working"},
            "environment": {
                "reference_temperature_k": 290.0,
                "rf_impedance_ohm": 50.0,
            },
            "scenarios": [],
            "analyses": {"snr_min_db": 10.0},
        }
        self.load_warnings: list[str] = []

    # ------------------------------------------------------------------
    # Block management
    # ------------------------------------------------------------------

    def add_block(self, block: Block):
        self.blocks[block.block_id] = block

    def remove_block(self, block_id: str):
        self.blocks.pop(block_id, None)
        self.connections = [
            c for c in self.connections
            if c.src_block_id != block_id and c.dst_block_id != block_id
        ]
        self._last_signals.pop(block_id, None)
        for scenario in self.document_metadata.get("scenarios", []):
            overrides = scenario.get("overrides", {})
            if isinstance(overrides, dict):
                overrides.pop(block_id, None)

    # ------------------------------------------------------------------
    # Connection management
    # ------------------------------------------------------------------

    def connect(self, src_block_id: str, src_port: str,
                dst_block_id: str, dst_port: str,
                dpg_link_id: int = 0) -> Connection:
        # Remove any existing connection to the same destination port
        self.connections = [
            c for c in self.connections
            if not (c.dst_block_id == dst_block_id and c.dst_port_name == dst_port)
        ]
        conn = Connection(src_block_id, src_port, dst_block_id, dst_port, dpg_link_id)
        self.connections.append(conn)
        return conn

    def disconnect_by_dpg_link(self, dpg_link_id: int):
        self.connections = [c for c in self.connections if c.dpg_link_id != dpg_link_id]

    def disconnect(self, src_block_id: str, src_port: str,
                   dst_block_id: str, dst_port: str):
        self.connections = [
            c for c in self.connections
            if not (c.src_block_id == src_block_id and c.src_port_name == src_port
                    and c.dst_block_id == dst_block_id and c.dst_port_name == dst_port)
        ]

    def get_connection_to(self, dst_block_id: str,
                          dst_port: str) -> Connection | None:
        return next(
            (c for c in self.connections
             if c.dst_block_id == dst_block_id and c.dst_port_name == dst_port),
            None,
        )

    # ------------------------------------------------------------------
    # Topological sort (Kahn's algorithm)
    # ------------------------------------------------------------------

    def topological_sort(self) -> list[Block]:
        in_degree: dict[str, int] = {bid: 0 for bid in self.blocks}
        adj: dict[str, list[str]] = defaultdict(list)

        for c in self.connections:
            if c.src_block_id in self.blocks and c.dst_block_id in self.blocks:
                adj[c.src_block_id].append(c.dst_block_id)
                in_degree[c.dst_block_id] += 1

        queue = deque(bid for bid, deg in in_degree.items() if deg == 0)
        order = []
        while queue:
            bid = queue.popleft()
            order.append(bid)
            for neighbour in adj[bid]:
                in_degree[neighbour] -= 1
                if in_degree[neighbour] == 0:
                    queue.append(neighbour)

        if len(order) != len(self.blocks):
            raise ValueError("Cycle detected in node graph — cannot run simulation.")

        return [self.blocks[bid] for bid in order]

    # ------------------------------------------------------------------
    # Simulation
    # ------------------------------------------------------------------

    def run(self, *, strict: bool = False) -> dict[str, dict[str, SignalState]]:
        """Run all blocks in topological order. Returns {block_id: {port: signal}}."""
        sorted_blocks = self.topological_sort()
        signals: dict[str, dict[str, SignalState]] = {}

        for block in sorted_blocks:
            # Gather inputs from connected upstream ports
            inputs: dict[str, SignalState] = {}
            for port in block.input_ports():
                conn = self.get_connection_to(block.block_id, port.name)
                if conn and conn.src_block_id in signals:
                    src_outputs = signals[conn.src_block_id]
                    if conn.src_port_name in src_outputs:
                        inputs[port.name] = src_outputs[conn.src_port_name]

            try:
                outputs = block.process(inputs)
            except Exception as e:
                if strict:
                    raise RuntimeError(
                        f"Block {block.instance_name!r} ({block.block_id}) failed: {e}"
                    ) from e
                outputs = {}
                print(f"[NodeGraph] Error in block {block.instance_name}: {e}")

            signals[block.block_id] = outputs

        self._last_signals = signals
        return signals

    def run_to(self, block_id: str) -> dict[str, SignalState] | None:
        """Run only up to and including the specified block."""
        try:
            sorted_blocks = self.topological_sort()
        except ValueError:
            return None

        signals: dict[str, dict[str, SignalState]] = {}
        for block in sorted_blocks:
            inputs: dict[str, SignalState] = {}
            for port in block.input_ports():
                conn = self.get_connection_to(block.block_id, port.name)
                if conn and conn.src_block_id in signals:
                    src_outputs = signals[conn.src_block_id]
                    if conn.src_port_name in src_outputs:
                        inputs[port.name] = src_outputs[conn.src_port_name]
            try:
                outputs = block.process(inputs)
            except Exception as e:
                outputs = {}
                print(f"[NodeGraph] Error in block {block.instance_name}: {e}")
            signals[block.block_id] = outputs
            if block.block_id == block_id:
                break

        return signals.get(block_id)

    def get_last_signal(self, block_id: str) -> dict[str, SignalState] | None:
        return self._last_signals.get(block_id)

    _BUDGET_PORT_PREF = ("rf_out", "range_out", "I_out", "through")

    def lo_path_block_ids(self) -> set[str]:
        """Blocks that only serve mixer LO inputs (the LO distribution branch).

        Main path = every block that reaches a sink (Range FFT, or any block
        without outgoing connections) without passing through an LO-type input.
        LO path = blocks off the main path that feed an LO input, plus anything
        hanging off them (e.g. unused LO splitter outputs).  Shared blocks such
        as the VCO or the TX/LO splitter stay on the main path.
        """
        def is_lo_edge(c) -> bool:
            dst = self.blocks.get(c.dst_block_id)
            port = dst.get_port(c.dst_port_name) if dst else None
            return port is not None and port.port_type == "lo"

        has_out = {c.src_block_id for c in self.connections}
        sinks = {bid for bid, b in self.blocks.items()
                 if any(p.name == "range_out" for p in b.output_ports())}
        if not sinks:
            sinks = {bid for bid in self.blocks if bid not in has_out}

        main = set(sinks)
        todo = list(sinks)
        while todo:
            bid = todo.pop()
            for c in self.connections:
                if c.dst_block_id == bid and not is_lo_edge(c) and c.src_block_id not in main:
                    main.add(c.src_block_id); todo.append(c.src_block_id)

        lo = set()
        todo = [c.src_block_id for c in self.connections
                if is_lo_edge(c) and c.src_block_id not in main]
        while todo:
            bid = todo.pop()
            if bid in lo or bid in main:
                continue
            lo.add(bid)
            for c in self.connections:
                if c.dst_block_id == bid:
                    todo.append(c.src_block_id)
                if c.src_block_id == bid and not is_lo_edge(c):
                    todo.append(c.dst_block_id)
        return lo

    @staticmethod
    def _budget_row(block, port: str, sig: SignalState, label: str) -> dict:
        # Behind an RF Sum the level contains target + leakage.  "Signal" and SNR
        # follow the wanted target; the combined level is reported separately.
        combined = math.isfinite(sig.desired_power_dbm)
        is_if = math.isfinite(sig.voltage_dbv)
        total = sig.voltage_dbv if is_if else sig.power_dbm
        signal = total + (sig.desired_power_dbm - sig.power_dbm) if combined else total
        headroom = None
        validity = "not hardware-qualified"
        if type(block).__name__ == "ADCBlock" and is_if:
            peak_v = math.sqrt(2.0) * 10.0 ** (sig.voltage_dbv / 20.0)
            headroom = 20.0 * math.log10(block.params["full_scale_pm_v"] / peak_v)
            if combined:
                validity = "combined-signal overload" if headroom < 0 else "combined-signal headroom; ADC waveform clips at full scale"
            else:
                validity = "target-only overload" if headroom < 0 else "target-only headroom; leakage/DC/noise excluded"
        return {
            "port": port,
            "headroom_db": headroom,
            "validity": validity,
            "block_id":     block.block_id,
            "block_type":   type(block).__name__,
            "label":        label,
            "part_number":  block.part_number,
            "signal_level": signal,
            "total_level":  total if combined else None,
            "noise_level":  (total - sig.snr_db) if is_if else sig.noise_floor_dbm,
            "snr_db":       sig.desired_snr_db,
            "unit":         "dBV" if is_if else "dBm",
            "domain":       "IF" if is_if else "RF",
        }

    def get_power_budget(self) -> list[dict]:
        """Signal power and noise floor at each stage in topological order.

        One row per block with outputs.  ``budget_plot`` is the plot the block
        is shown in (HIDDEN if hidden); ``auto_plot`` is where Auto would put it.
        """
        from budget_plots import RF_PLOT, LO_PLOT, IF_PLOT, HIDDEN, plot_names
        if not self._last_signals:
            return []
        try:
            sorted_blocks = self.topological_sort()
        except ValueError:
            return []
        budget = []
        seen: dict[str, int] = {}
        lo_ids = self.lo_path_block_ids()
        configured = set(plot_names(self.document_metadata))
        for block in sorted_blocks:
            outputs = self._last_signals.get(block.block_id, {})
            if not outputs:
                continue
            selected_port = next((p for p in self._BUDGET_PORT_PREF if p in outputs), next(iter(outputs)))
            name = block.instance_name
            n = seen.get(name, 0) + 1
            seen[name] = n
            label = f"{name} {n}" if n > 1 else name
            row = self._budget_row(block, selected_port, outputs[selected_port], label)
            auto = IF_PLOT if row["domain"] == "IF" else LO_PLOT if block.block_id in lo_ids else RF_PLOT
            chosen = block.budget_plot
            row["auto_plot"] = auto
            row["budget_plot"] = chosen if chosen and (chosen in configured or chosen == HIDDEN) else auto
            budget.append(row)
        return budget

    def get_budget_plots(self) -> list[dict]:
        """Budget view sections in configured plot order (display only).

        Each section is {"title", "unit", "entries"}; empty plots are skipped.
        A plot holding both RF and IF blocks is split into "(RF)" and "(IF)"
        sections, since dBm and dBV cannot share an axis.  Every section also
        gets an entry row wherever a block in it is fed by a block shown
        elsewhere (e.g. "TX/LO Split (out2)" starting the LO path), so each
        plot starts from the level it actually receives.
        """
        from budget_plots import HIDDEN, plot_names
        rows = self.get_power_budget()
        if not rows:
            return []
        sections = []
        for plot in plot_names(self.document_metadata):
            members = [r for r in rows if r["budget_plot"] == plot]
            domains = [d for d in ("RF", "IF") if any(r["domain"] == d for r in members)]
            for domain in domains:
                ids = {r["block_id"] for r in members if r["domain"] == domain}
                entries = []
                tapped = set()
                for r in rows:
                    bid = r["block_id"]
                    if bid in ids:
                        entries.append(r)
                        continue
                    if r["budget_plot"] == HIDDEN:
                        continue
                    outputs = self._last_signals.get(bid, {})
                    for c in self.connections:
                        if c.src_block_id != bid or c.dst_block_id not in ids:
                            continue
                        sig = outputs.get(c.src_port_name)
                        if sig is None or (c.src_block_id, c.src_port_name) in tapped:
                            continue
                        if ("IF" if math.isfinite(sig.voltage_dbv) else "RF") != domain:
                            continue
                        tapped.add((c.src_block_id, c.src_port_name))
                        tap = self._budget_row(self.blocks[bid], c.src_port_name, sig,
                                               f"{r['label']} ({c.src_port_name})")
                        tap["tap"] = True
                        entries.append(tap)
                title = plot if len(domains) == 1 else f"{plot} ({domain})"
                sections.append({"title": title, "plot": plot,
                                 "unit": entries[0]["unit"] if entries else "", "entries": entries})
        return sections

    # ------------------------------------------------------------------
    # Metrics
    # ------------------------------------------------------------------

    def compute_metrics(self, snr_min_db: float | None = None, detection_block_id: str | None = None) -> RadarMetrics:
        """Derive radar performance metrics from the last simulation run."""
        if not self._last_signals:
            self.run()

        # Prefer RangeFFT output (post-FFT SNR), fall back to ADC, then last block.
        from blocks.dsp import RangeFFTBlock
        from blocks.rx_path import ADCBlock
        adc_signal: SignalState | None = None

        detection_block_id = detection_block_id or self.document_metadata.get("analyses", {}).get("selected_fft_id")
        selected_fft = None
        for bid, block in self.blocks.items():
            if detection_block_id and bid != detection_block_id: continue
            if isinstance(block, RangeFFTBlock) and bid in self._last_signals:
                outputs = self._last_signals[bid]
                sig = outputs.get("range_out") or next(iter(outputs.values()), None)
                if sig is not None:
                    adc_signal = sig
                    selected_fft = block
                    break

        if adc_signal is None:
            for bid, block in self.blocks.items():
                if isinstance(block, ADCBlock) and bid in self._last_signals:
                    outputs = self._last_signals[bid]
                    adc_signal = next(iter(outputs.values()), None)
                    break

        if adc_signal is None:
            # Fall back to last non-empty output
            for bid in reversed(list(self._last_signals.keys())):
                outputs = self._last_signals[bid]
                if outputs:
                    adc_signal = next(iter(outputs.values()))
                    break

        if adc_signal is None:
            return RadarMetrics()

        relevant_ids = set(self.blocks)
        if selected_fft is not None:
            relevant_ids = {selected_fft.block_id}
            todo = [selected_fft.block_id]
            while todo:
                bid = todo.pop()
                for c in self.connections:
                    if c.dst_block_id == bid and c.src_block_id not in relevant_ids:
                        relevant_ids.add(c.src_block_id); todo.append(c.src_block_id)
        fft_block = selected_fft
        if snr_min_db is None:
            snr_min_db = selected_fft.params["snr_min_db"] if selected_fft else 10.0
        count = len(adc_signal.samples) or adc_signal.analytical_sample_count
        observed_bw = adc_signal.chirp_bandwidth_hz
        bin_spacing = 0.0
        coherent_gain, enbw = 1.0, 1.0
        if fft_block is not None and count:
            from blocks.signal_plots import window_statistics
            observed_bw = min(observed_bw, adc_signal.sweep_rate_hz_per_s * count / adc_signal.sample_rate_hz)
            bin_spacing = 299792458.0 * adc_signal.sample_rate_hz / (2 * adc_signal.sweep_rate_hz_per_s * fft_block.params["nfft"])
            coherent_gain, enbw = window_statistics(count, fft_block.params["window"])
        rr = range_resolution_m(observed_bw)
        source = next((b for b in self.blocks.values() if b.block_id in relevant_ids and "chirp_duration_ms" in b.params), None)
        triangular = source is not None and source.params["waveform"] == "Triangular"
        T_rep = (2.0 if triangular else 1.0) * adc_signal.chirp_duration_s
        T_rep += source.params.get("reset_idle_ms", 0.0) * 1e-3 if source else 0.0
        v_max = max_unambiguous_velocity_ms(T_rep, adc_signal.carrier_freq_hz)

        from blocks.target import TargetBlock
        target_block = next(
            (b for b in self.blocks.values() if b.block_id in relevant_ids and isinstance(b, TargetBlock)), None
        )
        if target_block is not None and adc_signal.desired_snr_db > -200:
            if snr_min_db is None:
                snr_min_db = float(
                    self.document_metadata.get("analyses", {}).get("snr_min_db", 10.0)
                )
            r = float(target_block.params["distance_m"])
            mr = r * 10.0 ** ((adc_signal.desired_snr_db - snr_min_db) / 40.0)
        else:
            mr = 0.0

        snr_range = mr
        adc_range = None
        adc_margin = None
        from level_limits import graph_checks
        checks = [c for c in graph_checks(self) if c["id"].split(".")[0] in relevant_ids]
        for adc in (b for b in self.blocks.values() if b.block_id in relevant_ids and isinstance(b, ADCBlock)):
            threshold = adc.params["minimum_signal_lsb"] * 2 * adc.params["full_scale_pm_v"] / 2 ** adc.params["bits"]
            if threshold > 0:
                for port in adc.input_ports():
                    conn = self.get_connection_to(adc.block_id, port.name)
                    sig = self._last_signals.get(conn.src_block_id, {}).get(conn.src_port_name) if conn else None
                    if sig is not None and math.isfinite(sig.voltage_dbv):
                        desired_vdbv = sig.voltage_dbv
                        if math.isfinite(sig.desired_power_dbm):
                            desired_vdbv += sig.desired_power_dbm - sig.power_dbm
                        margin = desired_vdbv - 20 * math.log10(threshold)
                        adc_margin = margin if adc_margin is None else min(adc_margin, margin)
                        if target_block is not None:
                            limit = float(target_block.params["distance_m"]) * 10 ** (margin / 40)
                            adc_range = limit if adc_range is None else min(adc_range, limit)
        if adc_range is not None:
            mr = min(mr, adc_range)
        threshold_snr = snr_min_db if snr_min_db is not None else float(self.document_metadata.get("analyses", {}).get("snr_min_db", 10))
        detectable = selected_fft is not None and target_block is not None and adc_signal.desired_snr_db >= threshold_snr and (adc_margin is None or adc_margin >= -1e-12) and all(c["status"] == "pass" for c in checks)
        return RadarMetrics(
            snr_threshold_db=threshold_snr,
            detectable=detectable,
            snr_limit_range_m=snr_range,
            adc_limit_range_m=adc_range,
            adc_margin_db=adc_margin,
            acquired_samples=count,
            observed_bandwidth_hz=observed_bw,
            range_bin_spacing_m=bin_spacing,
            window_coherent_gain=coherent_gain,
            window_enbw_bins=enbw,
            range_resolution_m=rr,
            max_range_m=mr,
            max_doppler_velocity_ms=v_max,
            beat_freq_hz=adc_signal.beat_freq_hz,
            snr_db=adc_signal.desired_snr_db,
            bandwidth_hz=adc_signal.chirp_bandwidth_hz,
            center_freq_hz=adc_signal.carrier_freq_hz,
            chirp_duration_s=adc_signal.chirp_duration_s,
        )

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        result = deepcopy(self.document_metadata)
        result.update({
            "blocks": [b.to_dict() for b in self.blocks.values()],
            "connections": [c.to_dict() for c in self.connections],
        })
        return result

    def from_dict(self, d: dict):
        self.blocks.clear()
        self.connections.clear()
        self._last_signals.clear()
        self.document_metadata = {
            key: deepcopy(value)
            for key, value in d.items()
            if key not in {"blocks", "connections"}
        }

        for bd in d.get("blocks", []):
            cls_name = bd.get("type", "")
            cls = _BLOCK_REGISTRY.get(cls_name)
            if cls is None:
                raise ValueError(f"Unknown block type '{cls_name}'.")
            block = cls.from_dict(bd)
            self.blocks[block.block_id] = block

        for cd in d.get("connections", []):
            conn = Connection.from_dict(cd)
            self.connections.append(conn)

    def save_to_file(self, path: str):
        from config import save_configuration

        save_configuration(self.to_dict(), path, require_connected=False)

    def load_from_file(self, path: str):
        from config import load_configuration

        document, warnings = load_configuration(path, require_connected=False)
        self.from_dict(document)
        self.load_warnings = warnings
        return warnings

    def clear(self):
        self.blocks.clear()
        self.connections.clear()
        self._last_signals.clear()
        self.load_warnings.clear()
