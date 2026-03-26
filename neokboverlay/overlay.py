import json
from pathlib import Path
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QPoint
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout
from PyQt6.QtGui import QPainter, QColor, QBrush, QFont, QPen, QPainterPath

from neokboverlay.key_map import KEY_MAP, MODIFIER_KEYS, DISPLAY_NAMES


class KeyButton(QWidget):
    def __init__(self, key_name, parent=None):
        super().__init__(parent)
        self.key_name = key_name
        self.pressed = False
        self.setMinimumSize(50, 50)

        display = DISPLAY_NAMES.get(key_name, KEY_MAP.get(key_name, key_name.upper()))
        self.key_label = display

    def set_pressed(self, pressed):
        self.pressed = pressed
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        rect_f = rect.toRectF()

        if self.pressed:
            bg_color = QColor(70, 130, 180)
            border_color = QColor(100, 160, 210)
        else:
            bg_color = QColor(40, 40, 40, 200)
            border_color = QColor(80, 80, 80)

        path = QPainterPath()
        radius = 8.0
        path.addRoundedRect(rect_f, radius, radius)

        painter.fillPath(path, QBrush(bg_color))
        painter.setPen(QPen(border_color, 2))
        painter.drawPath(path)

        font = QFont("Sans", 10, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(QColor(220, 220, 220))

        text_rect = rect.adjusted(0, 0, 0, 0)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.key_label)


class OverlayWindow(QWidget):
    close_requested = pyqtSignal()

    def __init__(self, config, profile_manager):
        super().__init__()
        self.config = config
        self.profile_manager = profile_manager
        self.key_widgets = {}

        self.setup_window()
        self.load_profile(config.get("current_profile", "full_keyboard"))

    def setup_window(self):
        self.setWindowTitle("NeoKBOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
        )

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(5)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(5)
        self.main_layout.addLayout(self.grid_layout)

        screen = self.screen()
        if screen:
            geometry = screen.geometry()
            self.resize(800, 200)
            self.move(geometry.width() - 820, geometry.height() - 250)

    def load_profile(self, profile_name):
        profile_path = self.profile_manager.get_profile_path(profile_name)

        for widget in self.key_widgets.values():
            widget.deleteLater()
        self.key_widgets.clear()

        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if profile_path and profile_path.exists():
            with open(profile_path, "r") as f:
                profile = json.load(f)
        else:
            profile = self._get_default_full_keyboard()

        self.profile_data = profile

        keys = profile.get("keys", {})
        for key_data in keys:
            key_name = key_data.get("name")
            row = key_data.get("row", 0)
            col = key_data.get("col", 0)
            width = key_data.get("width", 1)
            height = key_data.get("height", 1)

            key_widget = KeyButton(key_name)
            key_widget.setMinimumSize(50 * width, 50 * height)

            self.grid_layout.addWidget(key_widget, row, col, height, width)
            self.key_widgets[key_name] = key_widget

    def _get_default_full_keyboard(self):
        keys = []
        row = 0
        col = 0

        row1_keys = (
            ["esc"]
            + [f"f{i}" for i in range(1, 13)]
            + ["printscreen", "scrolllock", "pause"]
        )
        for key in row1_keys:
            keys.append({"name": key, "row": row, "col": col})
            col += 1
        row += 1
        col = 0

        row2_keys = [
            "`",
            "1",
            "2",
            "3",
            "4",
            "5",
            "6",
            "7",
            "8",
            "9",
            "0",
            "-",
            "=",
            "backspace",
        ]
        key_widths = {"backspace": 2}
        for key in row2_keys:
            w = key_widths.get(key, 1)
            keys.append({"name": key, "row": row, "col": col, "width": w})
            col += w
        row += 1
        col = 0

        row3_keys = ["tab"] + [chr(ord("a") + i) for i in range(26)] + ["backslash"]
        key_widths = {"tab": 2}
        for key in row3_keys:
            w = key_widths.get(key, 1)
            keys.append({"name": key, "row": row, "col": col, "width": w})
            col += w
        row += 1
        col = 0

        row4_keys = ["capslock"] + [chr(ord("a") + i) for i in range(26)] + ["enter"]
        key_widths = {"capslock": 2, "enter": 2}
        for key in row4_keys:
            w = key_widths.get(key, 1)
            keys.append({"name": key, "row": row, "col": col, "width": w})
            col += w
        row += 1
        col = 0

        row5_keys = (
            ["leftshift"] + [chr(ord("a") + i) for i in range(26)] + ["rightshift"]
        )
        key_widths = {"leftshift": 2, "rightshift": 2}
        for key in row5_keys:
            w = key_widths.get(key, 1)
            keys.append({"name": key, "row": row, "col": col, "width": w})
            col += w
        row += 1
        col = 0

        row6_keys = [
            "leftctrl",
            "leftmeta",
            "leftalt",
            "space",
            "rightalt",
            "rightmeta",
            "menu",
            "rightctrl",
        ]
        key_widths = {
            "leftctrl": 2,
            "leftmeta": 2,
            "leftalt": 2,
            "space": 6,
            "rightalt": 2,
            "rightmeta": 2,
            "menu": 2,
            "rightctrl": 2,
        }
        for key in row6_keys:
            w = key_widths.get(key, 1)
            keys.append({"name": key, "row": row, "col": col, "width": w})
            col += w
        row += 1
        col = 0

        row7_keys = ["insert", "home", "pageup", "delete", "end", "pagedown"]
        for key in row7_keys:
            keys.append({"name": key, "row": row, "col": col})
            col += 1
        row += 1
        col = 0

        row8_keys = ["up", "down", "left", "right"]
        for key in row8_keys:
            keys.append({"name": key, "row": row, "col": col})
            col += 1
        row += 1
        col = 0

        return {"name": "Full Keyboard", "keys": keys}

    def update_keys(self, active_keys):
        for key_name, widget in self.key_widgets.items():
            widget.set_pressed(key_name.lower() in active_keys)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint()
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self.close_requested.emit()
            event.accept()

    def mouseMoveEvent(self, event):
        if hasattr(self, "drag_position"):
            diff = event.globalPosition().toPoint() - self.drag_position
            self.move(self.pos() + diff)
            self.drag_position = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        if hasattr(self, "drag_position"):
            del self.drag_position
