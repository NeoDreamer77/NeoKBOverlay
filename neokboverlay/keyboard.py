import os
import json
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QPainter, QColor, QBrush, QFont, QPen

from neokboverlay.key_map import KEY_MAP, MODIFIER_KEYS


class KeyboardCapture(QObject):
    key_pressed = pyqtSignal(str)
    key_released = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.evdev_device = None
        self.running = False
        self._device_path = None

    def find_keyboard_device(self):
        import evdev
        from evdev import ecodes

        devices = [evdev.InputDevice(path) for path in evdev.list_devices()]

        keyboard_devices = []
        for device in devices:
            try:
                caps = device.capabilities()
                if ecodes.EV_KEY in caps:
                    keyboard_devices.append((device.path, device.name))
            except Exception as e:
                pass

        if not keyboard_devices:
            return None

        import logging

        logger = logging.getLogger(__name__)
        logger.info(f"Found keyboard devices: {keyboard_devices}")

        for path, name in keyboard_devices:
            if "input-remapper" in name.lower():
                return path

        return keyboard_devices[0][0]

    def start(self):
        try:
            import evdev
            from evdev import InputDevice

            device_path = self.find_keyboard_device()
            if not device_path:
                self.error.emit("No keyboard device found")
                return False

            self._device_path = device_path
            self.evdev_device = InputDevice(device_path)
            self.running = True

            import threading

            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()

            return True
        except ImportError:
            self.error.emit("evdev not installed. Install with: pip install evdev")
            return False
        except Exception as e:
            self.error.emit(f"Failed to start keyboard capture: {e}")
            return False

    def _capture_loop(self):
        import evdev
        from evdev import ecodes

        try:
            import select

            while self.running:
                r, _, _ = select.select([self.evdev_device.fd], [], [], 0.1)
                if r:
                    try:
                        for event in self.evdev_device.read():
                            if event.type == ecodes.EV_KEY:
                                key_name = self._get_key_name(event.code)
                                if key_name:
                                    if event.value == 1:
                                        self.key_pressed.emit(key_name)
                                    elif event.value == 0:
                                        self.key_released.emit(key_name)
                    except BlockingIOError:
                        pass
        except Exception as e:
            self.error.emit(f"Capture loop error: {e}")

    def _get_key_name(self, code):
        import evdev.ecodes as ecodes

        key = ecodes.KEY[code] if code in ecodes.KEY else None
        if key:
            return key.replace("KEY_", "").lower()
        return None

    def stop(self):
        self.running = False
        if self.evdev_device:
            try:
                self.evdev_device.ungrab()
            except:
                pass
