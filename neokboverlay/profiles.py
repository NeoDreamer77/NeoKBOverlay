import json
from pathlib import Path


class ProfileManager:
    def __init__(self, config):
        self.config = config
        self.profiles_dir = Path(__file__).parent.parent / "data" / "profiles"
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_default_profiles()

    def _ensure_default_profiles(self):
        if not (self.profiles_dir / "full_keyboard.json").exists():
            self.save_profile("full_keyboard", self._get_full_keyboard_profile())

        if not (self.profiles_dir / "wasd.json").exists():
            self.save_profile("wasd", self._get_wasd_profile())

        if not (self.profiles_dir / "arrows.json").exists():
            self.save_profile("arrows", self._get_arrows_profile())

    def _get_full_keyboard_profile(self):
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

        return {"name": "Full Keyboard", "keys": keys}

    def _get_wasd_profile(self):
        return {
            "name": "WASD",
            "keys": [
                {"name": "w", "row": 0, "col": 1},
                {"name": "a", "row": 1, "col": 0},
                {"name": "s", "row": 1, "col": 1},
                {"name": "d", "row": 1, "col": 2},
                {"name": "space", "row": 2, "col": 0, "width": 3},
                {"name": "shift", "row": 2, "col": 3, "width": 2},
                {"name": "ctrl", "row": 2, "col": 5, "width": 2},
            ],
        }

    def _get_arrows_profile(self):
        return {
            "name": "Arrow Keys",
            "keys": [
                {"name": "up", "row": 0, "col": 1},
                {"name": "left", "row": 1, "col": 0},
                {"name": "down", "row": 1, "col": 1},
                {"name": "right", "row": 1, "col": 2},
            ],
        }

    def get_profile_path(self, profile_name):
        return self.profiles_dir / f"{profile_name}.json"

    def get_all_profiles(self):
        profiles = []
        for f in self.profiles_dir.glob("*.json"):
            profiles.append(f.stem)
        return profiles

    def save_profile(self, name, data):
        profile_path = self.profiles_dir / f"{name}.json"
        with open(profile_path, "w") as f:
            json.dump(data, f, indent=2)

    def delete_profile(self, name):
        if name in ["full_keyboard", "wasd", "arrows"]:
            return False
        profile_path = self.get_profile_path(name)
        if profile_path.exists():
            profile_path.unlink()
            return True
        return False

    def load_profile(self, name):
        profile_path = self.get_profile_path(name)
        if profile_path.exists():
            with open(profile_path, "r") as f:
                return json.load(f)
        return None
