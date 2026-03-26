from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QFrame,
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QDrag, QPainter, QColor, QBrush

from neokboverlay.key_map import KEY_MAP, DISPLAY_NAMES


class DraggableKey(QFrame):
    moved = pyqtSignal(int, int)

    def __init__(self, key_name, parent=None):
        super().__init__(parent)
        self.key_name = key_name
        self.grid_row = 0
        self.grid_col = 0
        self.grid_width = 1
        self.grid_height = 1

        display = DISPLAY_NAMES.get(key_name, KEY_MAP.get(key_name, key_name.upper()))
        self.setToolTip(f"{key_name}")

        self.setFixedSize(50, 50)
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(40, 40, 40, 200);
                border: 2px solid #505050;
                border-radius: 8px;
            }
            QFrame:hover {
                border: 2px solid #707070;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        label = QLabel(display)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: #dcdcdc; font-weight: bold;")
        layout.addWidget(label)

    def set_grid_position(self, row, col, width=1, height=1):
        self.grid_row = row
        self.grid_col = col
        self.grid_width = width
        self.grid_height = height
        self.setFixedSize(50 * width, 50 * height)


class EditorWindow(QWidget):
    def __init__(self, profile_manager, config):
        super().__init__()
        self.profile_manager = profile_manager
        self.config = config
        self.current_profile = None
        self.key_widgets = []

        self.setup_ui()
        self.load_profile(self.config.get("current_profile", "full_keyboard"))

    def setup_ui(self):
        self.setWindowTitle("NeoKBOverlay - Editor")
        self.setMinimumSize(800, 600)

        layout = QHBoxLayout(self)

        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(self.sidebar)

        profile_group = QGroupBox("Profile")
        profile_layout = QVBoxLayout()

        self.profile_list = QListWidget()
        self.profile_list.addItems(self.profile_manager.get_all_profiles())
        self.profile_list.currentRowChanged.connect(self.on_profile_selected)
        profile_layout.addWidget(self.profile_list)

        new_btn = QPushButton("New Profile")
        new_btn.clicked.connect(self.new_profile)
        profile_layout.addWidget(new_btn)

        delete_btn = QPushButton("Delete Profile")
        delete_btn.clicked.connect(self.delete_profile)
        profile_layout.addWidget(delete_btn)

        profile_group.setLayout(profile_layout)
        sidebar_layout.addWidget(profile_group)

        keys_group = QGroupBox("Keys")
        keys_layout = QVBoxLayout()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        self.keys_widget = QWidget()
        keys_list_layout = QVBoxLayout(self.keys_widget)

        available_keys = list(KEY_MAP.keys())[:20]
        for key in available_keys:
            btn = QPushButton(DISPLAY_NAMES.get(key, key.upper()))
            btn.setFixedHeight(30)
            btn.setProperty("key_name", key)
            btn.clicked.connect(lambda checked, k=key: self.add_key_to_grid(k))
            keys_list_layout.addWidget(btn)

        scroll.setWidget(self.keys_widget)
        keys_layout.addWidget(scroll)

        keys_group.setLayout(keys_layout)
        sidebar_layout.addWidget(keys_group)

        layout.addWidget(self.sidebar)

        self.canvas = QWidget()
        canvas_layout = QVBoxLayout(self.canvas)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(5)
        canvas_layout.addLayout(self.grid_layout)

        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_profile)
        button_layout.addWidget(save_btn)

        clear_btn = QPushButton("Clear All")
        clear_btn.clicked.connect(self.clear_grid)
        button_layout.addWidget(clear_btn)

        canvas_layout.addLayout(button_layout)

        layout.addWidget(self.canvas)

    def load_profile(self, profile_name):
        self.clear_grid()

        profile = self.profile_manager.load_profile(profile_name)
        if not profile:
            return

        self.current_profile = profile_name

        keys = profile.get("keys", [])
        for key_data in keys:
            key_name = key_data.get("name")
            row = key_data.get("row", 0)
            col = key_data.get("col", 0)
            width = key_data.get("width", 1)
            height = key_data.get("height", 1)

            self.add_key_to_grid(key_name, row, col, width, height)

    def add_key_to_grid(self, key_name, row=None, col=None, width=1, height=1):
        key_widget = DraggableKey(key_name)

        if row is None or col is None:
            row = self.grid_layout.rowCount()
            col = 0

        key_widget.set_grid_position(row, col, width, height)

        self.grid_layout.addWidget(key_widget, row, col, height, width)
        self.key_widgets.append(key_widget)

    def clear_grid(self):
        for widget in self.key_widgets:
            self.grid_layout.removeWidget(widget)
            widget.deleteLater()
        self.key_widgets = []

    def on_profile_selected(self, index):
        if index >= 0:
            profile_name = self.profile_list.item(index).text()
            self.load_profile(profile_name)

    def new_profile(self, name=None):
        if not name:
            name = f"custom_{len(self.profile_manager.get_all_profiles())}"

        new_profile = {"name": name, "keys": []}

        self.profile_manager.save_profile(name, new_profile)
        self.profile_list.addItem(name)
        self.profile_list.setCurrentRow(self.profile_list.count() - 1)

    def delete_profile(self):
        current = self.profile_list.currentItem()
        if current:
            name = current.text()
            if self.profile_manager.delete_profile(name):
                self.profile_list.takeItem(self.profile_list.currentRow())

    def save_profile(self):
        if not self.current_profile:
            return

        keys = []
        for widget in self.key_widgets:
            keys.append(
                {
                    "name": widget.key_name,
                    "row": widget.grid_row,
                    "col": widget.grid_col,
                    "width": widget.grid_width,
                    "height": widget.grid_height,
                }
            )

        profile_data = {"name": self.current_profile, "keys": keys}

        self.profile_manager.save_profile(self.current_profile, profile_data)
