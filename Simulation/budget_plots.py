"""Power-budget plot groups: which plot of the budget view each block appears in.

The design document may list plots in ``budget_plots`` (display order) and each
block may name one in ``budget_plot``.  A block without the field is on Auto:

* IF-domain output                      → "IF path"
* RF block that only serves mixer LOs   → "LO path"
* any other RF block                    → "RF path"

The three Auto targets are built in: they are always present (appended if the
document omits them) and cannot be renamed or deleted, only reordered.
"""
from __future__ import annotations

RF_PLOT = "RF path"
LO_PLOT = "LO path"
IF_PLOT = "IF path"
BUILTIN_PLOTS = (RF_PLOT, LO_PLOT, IF_PLOT)
HIDDEN = "(hidden)"


def plot_names(document: dict) -> list[str]:
    """Configured plot order, with any missing built-in plots appended."""
    names = [n for n in document.get("budget_plots", []) if isinstance(n, str)]
    return names + [n for n in BUILTIN_PLOTS if n not in names]


def validate(document: dict) -> list[str]:
    issues = []
    names = document.get("budget_plots", [])
    if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
        return ["budget_plots must be an array of strings."]
    seen = set()
    for name in names:
        if not name.strip():
            issues.append("budget_plots entries must be non-empty.")
        elif name.startswith("("):
            issues.append(f"budget_plots entry {name!r} must not start with '('.")
        elif name in seen:
            issues.append(f"budget_plots entry {name!r} is duplicated.")
        seen.add(name)
    allowed = set(plot_names(document)) | {HIDDEN}
    for block in document.get("blocks", []):
        if not isinstance(block, dict) or "budget_plot" not in block:
            continue
        value = block["budget_plot"]
        if not isinstance(value, str) or value not in allowed:
            issues.append(f"Block {block.get('id')!r}: budget_plot {value!r} is not a configured budget plot.")
    return issues


def rename(document: dict, old: str, new: str) -> None:
    """Rename a user plot and move every block assigned to it."""
    document["budget_plots"] = [new if n == old else n for n in plot_names(document)]
    for block in document.get("blocks", []):
        if block.get("budget_plot") == old:
            block["budget_plot"] = new


def remove(document: dict, name: str) -> None:
    """Delete a user plot; its blocks fall back to Auto."""
    if name in BUILTIN_PLOTS:
        raise ValueError(f"{name!r} is a built-in budget plot and cannot be removed.")
    document["budget_plots"] = [n for n in plot_names(document) if n != name]
    for block in document.get("blocks", []):
        if block.get("budget_plot") == name:
            block.pop("budget_plot")
