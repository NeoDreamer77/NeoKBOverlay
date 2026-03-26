from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QSlider,
    QCheckBox,
    QGroupBox,
    QFormLayout,
    QLineEdit,
)
from PyQt6.QtCore import Qt


class SettingsWindow(QWidget):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("NeoKBOverlay - Settings")
        self.setMinimumSize(400, 300)

        layout = QVBoxLayout(self)

        profile_group = QGroupBox("Profile")
        profile_layout = QFormLayout()

        self.profile_combo = QComboBox()
        self.profile_combo.addItems(["full_keyboard", "wasd", "arrows"])
        current = self.config.get("current_profile", "full_keyboard")
        self.profile_combo.setCurrentText(current)
        profile_layout.addRow("Current Profile:", self.profile_combo)

        profile_group.setLayout(profile_layout)
        layout.addWidget(profile_group)

        display_group = QGroupBox("Display")
        display_layout = QFormLayout()

        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setMinimum(10)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(int(self.config.get("overlay_opacity", 0.9) * 100))
        self.opacity_slider.valueChanged.connect(self.on_opacity_changed)
        display_layout.addRow("Opacity:", self.opacity_slider)

        display_group.setLayout(display_layout)
        layout.addWidget(display_group)

        hotkey_group = QGroupBox("Hotkeys")
        hotkey_layout = QFormLayout()

        self.hotkey_edit = QLineEdit(self.config.get("toggle_hotkey", "ctrl+alt+o"))
        hotkey_layout.addRow("Toggle Overlay:", self.hotkey_edit)

        hotkey_group.setLayout(hotkey_layout)
        layout.addWidget(hotkey_group)

        startup_group = QGroupBox("Startup")
        startup_layout = QFormLayout()

        self.minimized_check = QCheckBox("Start minimized to tray")
        self.minimized_check.setChecked(self.config.get("start_minimized", False))
        startup_layout.addRow("", self.minimized_check)

        self.auto_start_check = QCheckBox("Start on system login")
        self.auto_start_check.setChecked(self.config.get("auto_start", False))
        startup_layout.addRow("", self.auto_start_check)

        startup_group.setLayout(startup_layout)
        layout.addWidget(startup_group)

        layout.addStretch()

        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_settings)
        cancel_btn = QPushButton("Close")
        cancel_btn.clicked.connect(self.close)

        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

    def on_opacity_changed(self, value):
        opacity = value / 100.0
        self.config.set("overlay_opacity", opacity)

    def save_settings(self):
        self.config.set("current_profile", self.profile_combo.currentText())
        self.config.set("toggle_hotkey", self.hotkey_edit.text())
        self.config.set("start_minimized", self.minimized_check.isChecked())
        self.config.set("auto_start", self.auto_start_check.isChecked())
        self.close()
