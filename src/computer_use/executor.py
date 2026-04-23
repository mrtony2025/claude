"""
Executes Computer Use actions returned by Claude.
Maps the computer_20250124 tool action schema → pyautogui calls.
"""
import base64
import io
import time
from pathlib import Path

import pyautogui
from PIL import ImageGrab


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3


class ActionExecutor:
    """Translates Claude Computer Use action dicts into real OS-level actions."""

    def execute(self, action: dict) -> list[dict]:
        action_type = action["action"]
        handler = getattr(self, f"_do_{action_type}", None)
        if handler is None:
            return self._text_result(f"Unknown action: {action_type}")
        return handler(action)

    # --- screenshot ---

    def _do_screenshot(self, _: dict) -> list[dict]:
        img = ImageGrab.grab()
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        data = base64.standard_b64encode(buf.getvalue()).decode()
        return [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}}]

    # --- click variants ---

    def _do_left_click(self, action: dict) -> list[dict]:
        x, y = action["coordinate"]
        pyautogui.click(x, y, button="left")
        return self._text_result(f"Left-clicked at ({x}, {y})")

    def _do_right_click(self, action: dict) -> list[dict]:
        x, y = action["coordinate"]
        pyautogui.click(x, y, button="right")
        return self._text_result(f"Right-clicked at ({x}, {y})")

    def _do_double_click(self, action: dict) -> list[dict]:
        x, y = action["coordinate"]
        pyautogui.doubleClick(x, y)
        return self._text_result(f"Double-clicked at ({x}, {y})")

    def _do_triple_click(self, action: dict) -> list[dict]:
        x, y = action["coordinate"]
        pyautogui.click(x, y, clicks=3, interval=0.1)
        return self._text_result(f"Triple-clicked at ({x}, {y})")

    def _do_left_click_drag(self, action: dict) -> list[dict]:
        sx, sy = action["start_coordinate"]
        ex, ey = action["coordinate"]
        pyautogui.moveTo(sx, sy)
        pyautogui.dragTo(ex, ey, duration=0.5, button="left")
        return self._text_result(f"Dragged from ({sx},{sy}) to ({ex},{ey})")

    # --- keyboard ---

    def _do_type(self, action: dict) -> list[dict]:
        text = action["text"]
        pyautogui.write(text, interval=0.02)
        return self._text_result(f"Typed {len(text)} characters")

    def _do_key(self, action: dict) -> list[dict]:
        key_str = action["text"]
        keys = [k.strip() for k in key_str.replace("+", " ").split()]
        if len(keys) == 1:
            pyautogui.press(keys[0])
        else:
            pyautogui.hotkey(*keys)
        return self._text_result(f"Pressed key(s): {key_str}")

    # --- scroll ---

    def _do_scroll(self, action: dict) -> list[dict]:
        x, y = action["coordinate"]
        direction = action.get("direction", "down")
        amount = action.get("amount", 3)
        clicks = amount if direction == "up" else -amount
        pyautogui.scroll(clicks, x=x, y=y)
        return self._text_result(f"Scrolled {direction} {amount} at ({x},{y})")

    # --- mouse move ---

    def _do_mouse_move(self, action: dict) -> list[dict]:
        x, y = action["coordinate"]
        pyautogui.moveTo(x, y, duration=0.2)
        return self._text_result(f"Moved mouse to ({x},{y})")

    # --- wait (non-standard helper Claude sometimes emits) ---

    def _do_wait(self, action: dict) -> list[dict]:
        seconds = action.get("seconds", 3)
        time.sleep(seconds)
        return self._text_result(f"Waited {seconds}s")

    @staticmethod
    def _text_result(msg: str) -> list[dict]:
        return [{"type": "text", "text": msg}]
