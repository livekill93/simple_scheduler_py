from pathlib import Path
import json
from threading import RLock
from typing import Any, Callable, Dict


class ConfigError(ValueError):
    pass


class ConfigManager:
    ALLOWED_MONTHS = {1, 3, 6, 9, 12}
    DEFAULT_TEMPLATE = {"name": "default", "colors": ["#1E90FF", "#32CD32", "#FF8C00"]}
    DEFAULTS = {
        "transparency": 0.85,
        "display_months": 3,
        "color_template": DEFAULT_TEMPLATE,
        "auto_start": False,
    }

    def __init__(self, path: str):
        self.path = Path(path)
        self._lock = RLock()
        self._subscribers = []

        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._config = dict(self.DEFAULTS)
            self._write()
        else:
            self._config = self._read()
            changed = False
            for k, v in self.DEFAULTS.items():
                if k not in self._config:
                    self._config[k] = v
                    changed = True
            if changed:
                self._write()

    def _read(self) -> Dict[str, Any]:
        with self.path.open('r', encoding='utf-8') as f:
            return json.load(f)

    def _write(self) -> None:
        with self.path.open('w', encoding='utf-8') as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

    def get(self, key: str = None):
        with self._lock:
            if key is None:
                return dict(self._config)
            return self._config.get(key)

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._validate_and_set(key, value)
            self._write()
            self._notify(key, value)

    # Backwards-compatible alias requested by UI: update_setting(key, value)
    def update_setting(self, key: str, value: Any) -> None:
        """Alias for `set` to match UI integration contract."""
        self.set(key, value)

    def update(self, changes: Dict[str, Any]) -> None:
        with self._lock:
            for k, v in changes.items():
                self._validate_and_set(k, v)
            self._write()
            for k, v in changes.items():
                self._notify(k, v)

    def _validate_and_set(self, key: str, value: Any) -> None:
        if key == 'transparency':
            if not isinstance(value, (int, float)) or not (0.0 <= float(value) <= 1.0):
                raise ConfigError('transparency must be a number between 0.0 and 1.0')
            self._config['transparency'] = float(value)
        elif key == 'display_months':
            if not isinstance(value, int) or value not in self.ALLOWED_MONTHS:
                raise ConfigError(f'display_months must be one of {sorted(self.ALLOWED_MONTHS)}')
            self._config['display_months'] = int(value)
        elif key == 'color_template':
            if not isinstance(value, dict) or 'name' not in value or 'colors' not in value or not isinstance(value['colors'], list):
                raise ConfigError('color_template must be a dict with "name" and "colors" list')
            self._config['color_template'] = value
        elif key == 'auto_start':
            self._config['auto_start'] = bool(value)
        else:
            self._config[key] = value

    def subscribe(self, fn: Callable[[str, Any, Dict[str, Any]], None]) -> None:
        with self._lock:
            if fn not in self._subscribers:
                self._subscribers.append(fn)

    def unsubscribe(self, fn: Callable) -> None:
        with self._lock:
            if fn in self._subscribers:
                self._subscribers.remove(fn)

    def _notify(self, key: str, value: Any) -> None:
        cfg_copy = dict(self._config)
        for fn in list(self._subscribers):
            try:
                fn(key, value, cfg_copy)
            except Exception:
                pass
