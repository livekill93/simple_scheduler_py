from pathlib import Path
from typing import Optional

import tkinter as tk
from tkinter import PhotoImage

DEFAULT_EXTS = ("png", "gif", "ico", "jpg", "jpeg")


class IconResource:
    def __init__(self, photo: Optional[PhotoImage], marker: str):
        self.photo = photo
        self.marker = marker


class IconManager:
    def __init__(self, icons_root: str):
        self.icons_root = Path(icons_root)
        self.icons_root.mkdir(parents=True, exist_ok=True)
        self._cache = {}

        self._own_root = None
        if not tk._default_root:
            self._own_root = tk.Tk()
            self._own_root.withdraw()

    def ensure_category_folder(self, category_id: str) -> Path:
        p = self.icons_root / category_id
        p.mkdir(parents=True, exist_ok=True)
        return p

    def _find_image_in_folder(self, folder: Path) -> Optional[Path]:
        for ext in DEFAULT_EXTS:
            matches = list(folder.glob(f"*.{ext}"))
            if matches:
                return matches[0]
        return None

    def load_for_category(self, category) -> IconResource:
        cid = getattr(category, "id", None) or str(category)
        if cid in self._cache:
            return self._cache[cid]

        photo = None
        icon_field = getattr(category, "icon", None)
        if icon_field:
            p = Path(icon_field)
            if not p.is_file():
                p = self.icons_root / p.name
                if not p.is_file() and cid:
                    p = self.icons_root / cid / p.name
            if p.is_file():
                try:
                    photo = PhotoImage(file=str(p))
                except Exception:
                    photo = None

        if not photo and cid:
            folder = self.icons_root / cid
            if folder.is_dir():
                found = self._find_image_in_folder(folder)
                if found:
                    try:
                        photo = PhotoImage(file=str(found))
                    except Exception:
                        photo = None

        marker = getattr(category, "default_icon", "●")
        res = IconResource(photo=photo, marker=marker)
        self._cache[cid] = res
        return res

    def clear_cache(self):
        self._cache.clear()

    def close(self):
        if self._own_root:
            try:
                self._own_root.destroy()
            except Exception:
                pass
            self._own_root = None
