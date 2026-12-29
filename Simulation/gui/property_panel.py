from __future__ import annotations
from typing import Callable
import dearpygui.dearpygui as dpg
from blocks.base import Block
from gui.wrapped_text import add_wrapped_input, text_value

_LABEL_COL_W = 300   # px — wide enough for "Tx Antenna Gain Dbi"


class PropertyPanel:
    """Right-side panel: shows and edits parameters of the selected block."""

    def __init__(self, on_apply: Callable[[str, dict], None],
                 on_mirror: Callable[[str], None],
                 on_reset_override: Callable[[str, str], None],
                 on_promote_overrides: Callable[[str], None],
                 on_tolerances: Callable[[str, dict], None] | None = None,
                 on_limits: Callable[[str, dict], None] | None = None,
                 on_identity: Callable[[str, dict], None] | None = None,
                 on_budget_plot: Callable[[str, str], None] | None = None):
        self._on_identity = on_identity
        self._on_budget_plot = on_budget_plot
        self._budget_choices: dict[str, str] = {}
        self._identity_tags = {}
        self._on_limits = on_limits
        self._limit_tags = {}
        self._on_tolerances = on_tolerances
        self._tolerance_tags = {}
        self._on_apply = on_apply
        self._on_mirror = on_mirror
        self._on_reset_override = on_reset_override
        self._on_promote_overrides = on_promote_overrides
        self._block: Block | None = None
        self._child_window_tag: int | str = 0
        self._param_tags: dict[str, int | str] = {}
        self._shown_values: dict[str, object] = {}

    def build(self, parent: int | str):
        self._child_window_tag = dpg.add_child_window(
            parent=parent, width=-1, height=-1, border=True, label="Properties"
        )
        with dpg.group(parent=self._child_window_tag):
            dpg.add_text("Select a block to edit its parameters.",
                         color=(160, 160, 160), wrap=0)

    def show_block(self, block: Block | None, signal=None,
                   override_keys: set[str] | None = None,
                   base_params: dict | None = None, level_checks: list | None = None,
                   budget_plots: list[str] | None = None, auto_plot: str | None = None):
        """budget_plots: configured plot names; auto_plot: where Auto puts this
        block (None if it has no output to plot)."""
        self._block = block
        override_keys = override_keys or set()
        base_params = base_params or {}
        dpg.delete_item(self._child_window_tag, children_only=True)
        self._identity_tags.clear()
        self._limit_tags.clear()
        self._tolerance_tags.clear()
        self._param_tags.clear()
        self._shown_values.clear()

        if block is None:
            with dpg.group(parent=self._child_window_tag):
                dpg.add_text("Select a block to edit its parameters.",
                             color=(160, 160, 160), wrap=0)
            return

        with dpg.group(parent=self._child_window_tag):
            dpg.add_text(block.instance_name, wrap=0, color=(100, 200, 255))
            dpg.add_text(f"Type: {type(block).__name__}", wrap=0, color=(140, 140, 140))
            for key, label, value in [('name', 'Block name', block.instance_name), ('part_number', 'Component part number', block.part_number), ('note', 'Notes (optional)', block.note)]:
                dpg.add_text(label, wrap=0)
                editor = add_wrapped_input if key == 'note' else dpg.add_input_text
                self._identity_tags[key] = editor(label='##identity_'+key, default_value=value or '', width=-1)
            dpg.add_button(label='Apply block identity', callback=self._apply_identity)
            if budget_plots is not None:
                self._add_budget_plot_combo(block, budget_plots, auto_plot)
            if override_keys:
                dpg.add_text("* Active scenario override", color=(255, 195, 80), wrap=0)
            for check in level_checks or []:
                color = (110, 210, 140) if check['status']=='pass' else (255, 135, 90)
                value = 'unavailable' if check['value'] is None else f"{check['value']:.6g} {check['unit']}"
                dpg.add_text(f"{check['port']}: {value} — {check['status']} ({check['origin']})", color=color, wrap=0)
            dpg.add_separator()

            # Two-column table: fixed label column | stretching input column
            with dpg.table(header_row=False,
                           borders_innerV=False, borders_outerV=False,
                           borders_innerH=False, borders_outerH=False):
                dpg.add_table_column(width_fixed=True,
                                     init_width_or_weight=_LABEL_COL_W - 20)
                dpg.add_table_column()   # stretches to fill panel width
                dpg.add_table_column(width_fixed=True, init_width_or_weight=48)

                for key, val in block.params.items():
                    spec = block.param_specs[key]
                    overridden = key in override_keys
                    label = f"{spec.label} *" if overridden else spec.label
                    with dpg.table_row():
                        label_tag = dpg.add_text(
                            label, wrap=0,
                            color=(255, 195, 80) if overridden else (180, 180, 180),
                        )
                        if overridden:
                            with dpg.tooltip(label_tag):
                                dpg.add_text(f"Base value: {base_params.get(key)!r}", wrap=0)
                        if isinstance(val, bool):
                            tag = dpg.add_checkbox(
                                label=f"##{key}", default_value=val)
                        elif isinstance(val, float):
                            tag = dpg.add_input_float(
                                label=f"##{key}", default_value=val,
                                width=-1, step=0, format="%.4g",
                            )
                        elif isinstance(val, int):
                            tag = dpg.add_input_int(
                                label=f"##{key}", default_value=val, width=-1,
                            )
                        elif isinstance(val, str):
                            options = block.param_options.get(key)
                            if options:
                                tag = dpg.add_combo(
                                    items=options, default_value=val,
                                    label=f"##{key}", width=-1,
                                )
                            else:
                                tag = dpg.add_input_text(
                                    label=f"##{key}", default_value=val, width=-1,
                                )
                        else:
                            dpg.add_text(f"{val}", color=(140, 140, 140), wrap=0)
                            dpg.add_text("", wrap=0)
                            continue
                        self._param_tags[key] = tag
                        self._shown_values[key] = val
                        if overridden:
                            dpg.add_button(
                                label="Reset",
                                width=46,
                                callback=self._reset_override,
                                user_data=key,
                            )
                        else:
                            dpg.add_text("", wrap=0)

            with dpg.group():
                dpg.add_separator()
                dpg.add_text("Stage operating limits (shared across scenarios)", color=(100,200,255), wrap=0)
                dpg.add_text("Signal magnitude limits; checks flag operating points without clipping the model.", wrap=0)
                for port in block.ports:
                    rule = block.level_limits.get(port.name, {})
                    units = ["V_rms", "V_peak"] if port.port_type == "if" else ["dBm"]
                    with dpg.tree_node(label=f"{port.direction}: {port.name}", default_open=bool(rule)):
                        unit = dpg.add_combo(label="Unit", items=units, default_value=rule.get("unit", units[0]))
                        lower_on = dpg.add_checkbox(label="Enable minimum", default_value=rule.get("min") is not None)
                        lower = dpg.add_input_double(label="Minimum", default_value=rule.get("min") or 0.0, step=0, format="%.8g")
                        upper_on = dpg.add_checkbox(label="Enable maximum", default_value=rule.get("max") is not None)
                        upper = dpg.add_input_double(label="Maximum", default_value=rule.get("max") or 0.0, step=0, format="%.8g")
                        self._limit_tags[port.name] = (unit, lower_on, lower, upper_on, upper)
                dpg.add_button(label="Apply stage limits", callback=self._apply_limits)

            from uncertainty import TOLERANCE_KEYS
            with dpg.group():
                dpg.add_separator()
                dpg.add_text("Component tolerances (shared across scenarios)", color=(100,200,255), wrap=0)
                dpg.add_text("Absolute deviations in parameter units.", wrap=0)
                for key in sorted(block.params.keys() & TOLERANCE_KEYS):
                    tol = block.parameter_metadata.get(key, {}).get("tolerance", {})
                    with dpg.tree_node(label=block.param_specs[key].label):
                        enabled = dpg.add_checkbox(label="Include tolerance", default_value=bool(tol))
                        minus = dpg.add_input_float(label="Minus", default_value=tol.get("minus", 0.0), min_value=0, min_clamped=True, step=0)
                        plus = dpg.add_input_float(label="Plus", default_value=tol.get("plus", 0.0), min_value=0, min_clamped=True, step=0)
                        self._tolerance_tags[key] = (enabled, minus, plus)
                dpg.add_button(label="Apply tolerances", callback=self._apply_tolerances)

            dpg.add_spacer(height=8)
            with dpg.group(horizontal=True):
                dpg.add_button(label="Apply", width=160, callback=self._apply)
                mirror_label = "Un-mirror" if block.mirrored else "Mirror"
                dpg.add_button(label=mirror_label, width=160,
                               callback=self._mirror)
            if override_keys:
                dpg.add_button(
                    label="Promote block overrides to base",
                    width=-1,
                    callback=self._promote_overrides,
                )

            if getattr(block, 'model_help', ''):
                dpg.add_spacer(height=6)
                with dpg.group():
                    dpg.add_separator()
                    dpg.add_text("Model description", color=(100,200,255), wrap=0)
                    dpg.add_text(block.model_help, wrap=0)

    def _apply(self):
        if self._block is None:
            return
        changes = {}
        for key, tag in self._param_tags.items():
            try:
                val = dpg.get_value(tag)
                if val is not None:
                    orig = self._block.params[key]
                    if isinstance(orig, bool):
                        self._block.params[key] = bool(val)
                    elif isinstance(orig, float):
                        self._block.params[key] = float(val)
                    elif isinstance(orig, int):
                        self._block.params[key] = int(val)
                    else:
                        self._block.params[key] = val
                    if self._block.params[key] != self._shown_values.get(key):
                        changes[key] = self._block.params[key]
            except Exception:
                pass
        if changes:
            self._on_apply(self._block.block_id, changes)

    _NEW_PLOT = "New plot…"

    def _add_budget_plot_combo(self, block: Block, plots: list[str], auto_plot: str | None):
        from budget_plots import HIDDEN
        auto_label = f"Auto (→ {auto_plot})" if auto_plot else "Auto (no output to plot)"
        self._budget_choices = {auto_label: ""}
        self._budget_choices.update({name: name for name in plots})
        self._budget_choices[HIDDEN] = HIDDEN
        self._budget_choices[self._NEW_PLOT] = self._NEW_PLOT
        current = next((label for label, value in self._budget_choices.items()
                        if value == block.budget_plot), auto_label)
        with dpg.group(horizontal=True):
            dpg.add_text("Budget plot")
            dpg.add_combo(items=list(self._budget_choices), default_value=current,
                          width=-1, callback=self._budget_plot_selected)

    def _budget_plot_selected(self, sender, label):
        if self._block is None or self._on_budget_plot is None:
            return
        value = self._budget_choices.get(label, "")
        if value == self._NEW_PLOT:
            self._ask_new_plot_name(sender)
            return
        self._on_budget_plot(self._block.block_id, value)

    def _ask_new_plot_name(self, combo):
        block_id = self._block.block_id
        previous = next((label for label, value in self._budget_choices.items()
                         if value == self._block.budget_plot), next(iter(self._budget_choices)))
        dpg.set_value(combo, previous)   # until the new plot actually exists
        if dpg.does_item_exist("_new_budget_plot"):
            dpg.delete_item("_new_budget_plot")
        with dpg.window(tag="_new_budget_plot", label="New budget plot", modal=True,
                        width=420, height=120, no_resize=True):
            name = dpg.add_input_text(label="Name", width=-60, on_enter=True,
                                      callback=lambda: create())
            def create():
                text = dpg.get_value(name).strip()
                dpg.delete_item("_new_budget_plot")
                if text:
                    self._on_budget_plot(block_id, text)
            with dpg.group(horizontal=True):
                dpg.add_button(label="Create and assign", callback=lambda: create())
                dpg.add_button(label="Cancel",
                               callback=lambda: dpg.delete_item("_new_budget_plot"))
            dpg.focus_item(name)

    def _apply_identity(self):
        if self._block is not None and self._on_identity:
            self._on_identity(self._block.block_id, {key: text_value(tag) for key, tag in self._identity_tags.items()})

    def _apply_limits(self):
        if self._block is None or self._on_limits is None:
            return
        limits = {}
        for port, tags in self._limit_tags.items():
            unit, lower_on, lower, upper_on, upper = (text_value(tag) for tag in tags)
            if lower_on or upper_on:
                limits[port] = dict(self._block.level_limits.get(port, {}))
                old = (limits[port].get("unit"), limits[port].get("min"), limits[port].get("max"))
                new = (unit, lower if lower_on else None, upper if upper_on else None)
                if old != new:
                    for key in ('source', 'conditions', 'note', 'status'):
                        limits[port].pop(key, None)
                limits[port].pop("min", None)
                limits[port].pop("max", None)
                limits[port]["unit"] = unit
                if lower_on: limits[port]["min"] = lower
                if upper_on: limits[port]["max"] = upper
        self._on_limits(self._block.block_id, limits)

    def _apply_tolerances(self):
        if self._block is None or self._on_tolerances is None:
            return
        tolerances = {}
        for key, tags in self._tolerance_tags.items():
            enabled, minus, plus = (text_value(tag) for tag in tags)
            if enabled:
                tolerances[key] = dict(minus=minus, plus=plus)
        self._on_tolerances(self._block.block_id, tolerances)

    def _mirror(self):
        if self._block is None:
            return
        self._block.mirrored = not self._block.mirrored
        self._on_mirror(self._block.block_id)

    def _reset_override(self, _sender, _app_data, key):
        if self._block is not None:
            self._on_reset_override(self._block.block_id, key)

    def _promote_overrides(self):
        if self._block is not None:
            self._on_promote_overrides(self._block.block_id)
