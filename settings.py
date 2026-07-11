# settings.py
import json
import os

FONT_NAME = "Vazir"

THEMES = {
    "dark": {
        "BG": "#1e1e2e",
        "BG2": "#2a2a3d",
        "FG": "#cdd6f4",
        "ACCENT": "#89b4fa",
        "GREEN_C": "#a6e3a1",
        "RED_C": "#f38ba8",
        "HEADER_BG": "#1e1e24",
        "CARD_BG": "#1e1e24",
        "LIST_BG": "#151518",
    }
}

class Settings:
    _PATH = os.path.join(os.path.expanduser("~"), ".restaurant_pos.json")

    def __init__(self):
        self.theme = "dark"
        self._load()

    def _load(self):
        try:
            if os.path.exists(self._PATH):
                with open(self._PATH) as f:
                    d = json.load(f)
                self.theme = d.get("theme", "dark")
        except Exception:
            pass

    def save(self):
        try:
            with open(self._PATH, "w") as f:
                json.dump({"theme": self.theme}, f)
        except Exception:
            pass

    def get(self, key):
        return THEMES.get(self.theme, THEMES["dark"]).get(key, "#ffffff")