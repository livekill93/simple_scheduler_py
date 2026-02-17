from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime

DEFAULT_ICONS = ('●', '■', '⬤')


@dataclass
class Category:
    id: str
    name: str
    color: str  # hex string like '#RRGGBB'
    icon: Optional[str] = None  # optional file path or filename
    default_icon: str = field(default=DEFAULT_ICONS[0])
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def __post_init__(self):
        if self.default_icon not in DEFAULT_ICONS:
            self.default_icon = DEFAULT_ICONS[0]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "color": self.color,
            "icon": self.icon,
            "default_icon": self.default_icon,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Category':
        return cls(
            id=data.get('id', ''),
            name=data.get('name', ''),
            color=data.get('color', '#888888'),
            icon=data.get('icon'),
            default_icon=data.get('default_icon', DEFAULT_ICONS[0]),
            created_at=data.get('created_at', datetime.utcnow().isoformat()),
        )
