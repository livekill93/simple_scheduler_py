from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class Event:
    id: str
    title: str
    category_id: str
    description: Optional[str] = None
    start: str = ''  # ISO datetime (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
    end: Optional[str] = None  # ISO datetime or None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def is_ongoing(self) -> bool:
        return self.end is None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "category_id": self.category_id,
            "description": self.description,
            "start": self.start,
            "end": self.end,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def _normalize_dt(cls, val: Optional[str]) -> Optional[str]:
        if val is None:
            return None
        if 'T' in val:
            return val
        return val + 'T00:00:00'

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Event':
        start = cls._normalize_dt(data.get('start'))
        end = cls._normalize_dt(data.get('end'))
        return cls(
            id=data.get('id', ''),
            title=data.get('title', ''),
            category_id=data.get('category_id', ''),
            description=data.get('description'),
            start=start or '',
            end=end,
            created_at=data.get('created_at', datetime.utcnow().isoformat()),
            updated_at=data.get('updated_at', datetime.utcnow().isoformat()),
        )

    def occurs_on(self, iso_date) -> bool:
        """Check if event occurs on the given date.
        
        Args:
            iso_date: Either a date object or ISO date string (YYYY-MM-DD)
        """
        from datetime import date
        
        # Convert date object to ISO string if needed
        if isinstance(iso_date, date):
            iso_date = str(iso_date)
        
        s_date = (self.start.split('T')[0]) if self.start else ''
        if not s_date:
            return False
        
        if self.end:
            e_date = self.end.split('T')[0]
            return s_date <= iso_date <= e_date
        else:
            return s_date == iso_date
