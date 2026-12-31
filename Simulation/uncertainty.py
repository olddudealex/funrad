"""Bounded, deterministic corner analysis of level tolerances.

Every endpoint combination is evaluated. These are model corner envelopes, not
statistical confidence intervals or a proof of interior extrema for nonlinear models.
"""
from copy import deepcopy
from dataclasses import asdict
from itertools import product
import math

from graph.node_graph import NodeGraph
from physics.chirp import ANALYTICAL_ONLY

TOLERANCE_KEYS = frozenset({"gain_db", "gain_dbi", "voltage_gain_db", "attenuation_db", "isolation_db",
                          "insertion_loss_db", "through_loss_db", "coupling_db", "power_dbm", "nf_db"})
MAX_DIMENSIONS = 14


def evaluate(document, snr_min_db=None, analytical=True):
    token = ANALYTICAL_ONLY.set(analytical)
    try:
        graph = NodeGraph()
        graph.from_dict(document)
        graph.run(strict=True)
        lo_outputs = []  # Compatibility field; no dedicated LO report.
        fft_metrics = {b.block_id: asdict(graph.compute_metrics(detection_block_id=b.block_id)) for b in graph.blocks.values() if type(b).__name__ == "RangeFFTBlock"}
        return {"fft_metrics": fft_metrics, "metrics": asdict(graph.compute_metrics(snr_min_db)), "budget": graph.get_power_budget(), "lo_outputs": lo_outputs, "level_checks": __import__("level_limits").graph_checks(graph)}
    finally:
        ANALYTICAL_ONLY.reset(token)


def tolerance_parameters(document):
    items = []
    for block in document["blocks"]:
        for key, metadata in block.get("parameter_metadata", {}).items():
            tolerance = metadata.get("tolerance")
            if tolerance is not None:
                items.append({"block_id": block["id"], "parameter": key,
                              "nominal": block["params"][key], **deepcopy(tolerance)})
    return items


def corner_envelope(document, nominal, snr_min_db=None):
    parameters = tolerance_parameters(document)
    varying = [p for p in parameters if p["minus"] or p["plus"]]
    if len(varying) > MAX_DIMENSIONS:
        raise ValueError(f"Exhaustive tolerance analysis supports at most {MAX_DIMENSIONS} varying parameters; got {len(varying)}.")
    result = {"method": "exhaustive independent endpoint corners plus nominal",
              "interpretation": "Model corner envelope; not a confidence interval or hardware guarantee. Interior extrema are not proven.",
              "parameters": parameters, "corner_count": 2 ** len(varying) if varying else 0,
              "fft_metrics": {}, "metrics": {}, "budget": {}, "level_checks": {}, "detection": {"passed": 0, "evaluated": 0}}
    def add(run, count_corner=False):
        if count_corner:
            result["detection"]["evaluated"] += 1
            result["detection"]["passed"] += int(run["metrics"]["detectable"])
        for bid, metrics in run.get('fft_metrics', {}).items():
            dst = result['fft_metrics'].setdefault(bid, {'passed': 0, 'evaluated': 0})
            for key, value in metrics.items(): update(dst, key, value)
            if count_corner:
                dst['evaluated'] += 1
                dst['passed'] += int(metrics['detectable'])
        for check in run["level_checks"]:
            dst = result["level_checks"].setdefault(check["id"], {"passed":0,"evaluated":0})
            for key in ("value", "lower_margin", "upper_margin"):
                update(dst, key, check[key])
            if count_corner:
                dst["evaluated"] += 1
                dst["passed"] += int(check["status"]=="pass")
        for key, value in run["metrics"].items():
            update(result["metrics"], key, value)
        for row in run["budget"]:
            dst = result["budget"].setdefault(row["block_id"], {})
            for key in ("signal_level", "total_level", "noise_level", "snr_db", "headroom_db"):
                update(dst, key, row[key])
    add(nominal)
    if varying:
        candidate = deepcopy(document)
        blocks = {b["id"]: b for b in candidate["blocks"]}
        for sides in product((0, 1), repeat=len(varying)):
            for p, side in zip(varying, sides):
                blocks[p["block_id"]]["params"][p["parameter"]] = p["nominal"] + (p["plus"] if side else -p["minus"])
            add(evaluate(candidate, snr_min_db), True)
    if not varying:
        add(nominal, True)
    return result


def update(destination, key, value):
    if value is None or isinstance(value, bool) or not math.isfinite(value):
        return
    interval = destination.setdefault(key, {"min": value, "max": value})
    interval["min"] = min(interval["min"], value)
    interval["max"] = max(interval["max"], value)
