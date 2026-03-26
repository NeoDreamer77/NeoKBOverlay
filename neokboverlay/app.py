import sys
import signal
import logging
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QTimer, Qt

from neokboverlay.overlay import OverlayWindow
from neokboverlay.settings import SettingsWindow
from neokboverlay.editor import EditorWindow
from neokboverlay.keyboard import KeyboardCapture
from neokboverlay.profiles import ProfileManager
from neokboverlay.config import Config

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class NeoKBOverlayApp:
    def __init__(self):
        self.config = Config()
        self.profile_manager = ProfileManager(self.config)

        self.keyboard_capture = None
        self.overlay_window = None
        self.settings_window = None
        self.editor_window = None

        self.tray_icon = None

        self.current_keys = set()
        self.overlay_visible = True

    def setup_keyboard_capture(self):
        self.keyboard_capture = KeyboardCapture()
        self.keyboard_capture.key_pressed.connect(self.on_key_pressed)
        self.keyboard_capture.key_released.connect(self.on_key_released)
        self.keyboard_capture.error.connect(self.on_keyboard_error)

        if not self.keyboard_capture.start():
            logger.error("Failed to start keyboard capture")
            return False
        return True

    def setup_overlay(self):
        self.overlay_window = OverlayWindow(self.config, self.profile_manager)
        self.overlay_window.update_keys(self.current_keys)
        self.overlay_window.show()

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon()
        self.tray_icon.setToolTip("NeoKBOverlay")

        menu = QMenu()

        show_action = QAction("Show/Hide Overlay", self.tray_icon)
        show_action.triggered.connect(self.toggle_overlay)
        show_action.setShortcut("Ctrl+Alt+O")
        menu.addAction(show_action)

        menu.addSeparator()

        settings_action = QAction("Settings", self.tray_icon)
        settings_action.triggered.connect(self.show_settings)
        menu.addAction(settings_action)

        editor_action = QAction("Editor", self.tray_icon)
        editor_action.triggered.connect(self.show_editor)
        menu.addAction(editor_action)

        menu.addSeparator()

        quit_action = QAction("Quit", self.tray_icon)
        quit_action.triggered.connect(self.quit)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.toggle_overlay()

    def toggle_overlay(self):
        if self.overlay_visible:
            self.overlay_window.hide()
        else:
            self.overlay_window.show()
        self.overlay_visible = not self.overlay_visible

    def show_settings(self):
        if self.settings_window is None:
            self.settings_window = SettingsWindow(self.config)
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()

    def show_editor(self):
        if self.editor_window is None:
            self.editor_window = EditorWindow(self.profile_manager, self.config)
        self.editor_window.show()
        self.editor_window.raise_()
        self.editor_window.activateWindow()

    def on_key_pressed(self, key_name):
        self.current_keys.add(key_name)
        if self.overlay_window and self.overlay_visible:
            self.overlay_window.update_keys(self.current_keys)

    def on_key_released(self, key_name):
        self.current_keys.discard(key_name)
        if self.overlay_window and self.overlay_visible:
            self.overlay_window.update_keys(self.current_keys)

    def on_keyboard_error(self, error_msg):
        logger.error(f"Keyboard capture error: {error_msg}")

    def quit(self):
        logger.info("Shutting down NeoKBOverlay")
        if self.keyboard_capture:
            self.keyboard_capture.stop()
        QApplication.quit()

    def run(self):
        if not self.setup_keyboard_capture():
            logger.error("Failed to setup keyboard capture, exiting")
            return 1

        self.setup_overlay()
        self.setup_tray()

        logger.info("NeoKBOverlay started successfully")
        return 0


def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    signal.signal(signal.SIGTERM, signal.SIG_DFL)

    app = QApplication(sys.argv)
    app.setApplicationName("NeoKBOverlay")
    app.setQuitOnLastWindowClosed(False)

    neo_app = NeoKBOverlayApp()
    exit_code = neo_app.run()

    if exit_code != 0:
        return exit_code

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
