"""Limit idle GUI redraws without changing simulation scheduling."""
import time


class FramePacer:
    def __init__(self, now, active_fps=60, idle_fps=10, active_seconds=0.5):
        self.last_activity = now
        self.active_fps = active_fps
        self.idle_fps = idle_fps
        self.active_seconds = active_seconds

    def activity(self, now):
        self.last_activity = now

    def delay(self, frame_start, now):
        fps = self.active_fps if now - self.last_activity <= self.active_seconds else self.idle_fps
        return max(0.0, 1.0 / fps - (now - frame_start))


def run_render_loop(dpg):
    pacer = FramePacer(time.monotonic())

    def activity(_sender=None, _app_data=None):
        pacer.activity(time.monotonic())

    with dpg.handler_registry():
        dpg.add_mouse_move_handler(callback=activity)
        dpg.add_mouse_down_handler(callback=activity)
        dpg.add_mouse_wheel_handler(callback=activity)
        dpg.add_key_down_handler(callback=activity)

    while dpg.is_dearpygui_running():
        started = time.monotonic()
        dpg.render_dearpygui_frame()
        delay = pacer.delay(started, time.monotonic())
        if delay:
            time.sleep(delay)
