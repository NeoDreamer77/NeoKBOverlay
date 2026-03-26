import json
from pathlib import Path


class Config:
    def __init__(self):
        self.config_path = Path.home() / ".config" / "neokboverlay" / "config.json"
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self._config = self._load_config()

    def _load_config(self):
        if self.config_path.exists():
            try:
                with open(self.config_path, "r") as f:
                    return json.load(f)
            except:
                pass

        return {
            "current_profile": "full_keyboard",
            "overlay_opacity": 0.9,
            "overlay_position_x": None,
            "overlay_position_y": None,
            "toggle_hotkey": "ctrl+alt+o",
            "start_minimized": False,
            "auto_start": False,
        }

    def save(self):
        with open(self.config_path, "w") as f:
            json.dump(self._config, f, indent=2)

    def get(self, key, default=None):
        return self._config.get(key, default)

    def set(self, key, value):
        self._config[key] = value
        self.save()

    def __getitem__(self, key):
        return self._config[key]

    def __setitem__(self, key, value):
        self._config[key] = value
        self.save()
