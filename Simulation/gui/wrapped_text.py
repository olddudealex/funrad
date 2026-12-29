"""Word-wrapped multiline inputs with display-only line breaks.

Dear PyGui's native multiline input does not support soft wrapping. Reflow on
resize and after editing (never while the caret is active), and track inserted
breaks separately so saving preserves the user's paragraphs and whitespace.
"""
from difflib import SequenceMatcher


def wrap_text(text, columns):
    columns = max(1, columns)
    display, breaks = [], set()
    length = 0
    for paragraph in text.splitlines(keepends=True):
        ending = '\n' if paragraph.endswith('\n') else ''
        remaining = paragraph[:-1] if ending else paragraph
        while len(remaining) > columns:
            boundary = remaining.rfind(' ', 0, columns + 1)
            cut = boundary + 1 if boundary >= 0 else columns
            display.append(remaining[:cut])
            length += cut
            breaks.add(length)
            display.append('\n')
            length += 1
            remaining = remaining[cut:]
        display.append(remaining + ending)
        length += len(remaining) + len(ending)
    return ''.join(display), breaks


def edited_text(display, soft_breaks, edited):
    """Apply edits while discarding only unchanged, inserted wrapping breaks."""
    result = []
    for operation, start, end, new_start, new_end in SequenceMatcher(
            None, display, edited, autojunk=False).get_opcodes():
        if operation == 'equal':
            result.append(''.join(display[i] for i in range(start, end)
                                  if i not in soft_breaks or
                                  not display[start:end].strip('\n')))
        elif operation in ('insert', 'replace'):
            result.append(edited[new_start:new_end])
    return ''.join(result)


_inputs = {}


def add_wrapped_input(*, default_value='', width=-1, height=80, **kwargs):
    import dearpygui.dearpygui as dpg
    # Rebuilt property panels delete their old widgets. Release associated state
    # and handlers here instead of accumulating them on every block selection.
    for item, state in list(_inputs.items()):
        if not dpg.does_item_exist(item):
            dpg.delete_item(state['registry'])
            del _inputs[item]
    state = dict(text=default_value, columns=max(1, int((width if width > 0 else 500) / 8) - 3))
    state['display'], state['breaks'] = wrap_text(default_value, state['columns'])

    def capture(sender, value):
        state['text'] = edited_text(state['display'], state['breaks'], value)
        # Keep the existing soft-break positions aligned with edits until blur.
        matcher = SequenceMatcher(None, state['display'], value, autojunk=False)
        state['breaks'] = {new_start + i - start
                          for operation, start, end, new_start, _ in matcher.get_opcodes()
                          if operation == 'equal'
                          and state['display'][start:end].strip('\n')
                          for i in state['breaks'] if start <= i < end}
        state['display'] = value

    def reflow():
        if dpg.is_item_active(tag):
            return
        capture(tag, dpg.get_value(tag))
        available = dpg.get_item_rect_size(tag)[0]
        glyph = dpg.get_text_size('M')
        if available and glyph and glyph[0]:
            state['columns'] = max(1, int((available - 24) / glyph[0]))
        state['display'], state['breaks'] = wrap_text(state['text'], state['columns'])
        dpg.set_value(tag, state['display'])

    tag = dpg.add_input_text(default_value=state['display'], width=width,
                             height=height, multiline=True, callback=capture, **kwargs)
    with dpg.item_handler_registry() as registry:
        dpg.add_item_resize_handler(callback=lambda: reflow())
        dpg.add_item_deactivated_after_edit_handler(callback=lambda: reflow())
    dpg.bind_item_handler_registry(tag, registry)
    state.update(registry=registry, capture=capture)
    _inputs[tag] = state
    return tag


def text_value(tag):
    import dearpygui.dearpygui as dpg
    value = dpg.get_value(tag)
    if tag not in _inputs:
        return value
    state = _inputs[tag]
    state['capture'](tag, value)
    return state['text']
