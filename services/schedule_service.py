from datetime import datetime
from typing import List, Dict, Optional, Any
from uuid import uuid4

from models.category import Category
from models.schedule import Event


class ScheduleService:
    def __init__(self, data: Dict[str, Any]):
        self._data = data

    def list_categories(self) -> List[Category]:
        cats = []
        for c in self._data.get("categories", []):
            try:
                cats.append(Category.from_dict(c))
            except Exception:
                cats.append(Category(**c))
        return cats

    def get_categories(self) -> List[Category]:
        """Alias for list_categories."""
        return self.list_categories()

    def add_category(self, category: Category) -> Category:
        """Add a new category."""
        if not category.id:
            category.id = f"cat-{uuid4().hex}"
        self._data.setdefault('categories', []).append(category.to_dict())
        return category

    def update_category(self, category: Category) -> Optional[Category]:
        """Update existing category."""
        categories = self._data.get('categories', [])
        for idx, c in enumerate(categories):
            if c.get('id') == category.id:
                categories[idx] = category.to_dict()
                return Category.from_dict(categories[idx])
        return None

    def delete_category(self, category_id: str) -> bool:
        """Delete category and all associated events."""
        categories = self._data.get('categories', [])
        events = self._data.get('events', [])
        
        # Delete category
        for idx, c in enumerate(categories):
            if c.get('id') == category_id:
                del categories[idx]
                break
        
        # Delete associated events
        self._data['events'] = [e for e in events if e.get('category_id') != category_id]
        return True

    def list_events(self) -> List[Event]:
        evs = []
        for e in self._data.get("events", []):
            try:
                evs.append(Event.from_dict(e))
            except Exception:
                evs.append(Event(**e))
        return evs

    def get_event(self, event_id: str) -> Optional[Event]:
        for e in self.list_events():
            if e.id == event_id:
                return e
        return None

    def add_event(self, event: Any) -> Event:
        if isinstance(event, dict):
            if not event.get('id'):
                event['id'] = f"evt-{uuid4().hex}"
            now = datetime.utcnow().isoformat()
            event.setdefault('created_at', now)
            event['updated_at'] = now
            ev = Event.from_dict(event)
        else:
            ev = event
            if not getattr(ev, 'id', None):
                ev.id = f"evt-{uuid4().hex}"
            ev.created_at = getattr(ev, 'created_at', datetime.utcnow().isoformat())
            ev.updated_at = datetime.utcnow().isoformat()

        self._data.setdefault('events', []).append(ev.to_dict())
        return ev

    def update_event(self, event: Event) -> Optional[Event]:
        """Update existing event with full event object."""
        events = self._data.get('events', [])
        for idx, ed in enumerate(events):
            if ed.get('id') == event.id:
                updated = event.to_dict()
                updated['updated_at'] = datetime.utcnow().isoformat()
                events[idx] = updated
                return Event.from_dict(updated)
        return None

    def remove_event(self, event_id: str) -> bool:
        """Remove event by ID."""
        events = self._data.get('events', [])
        for idx, ed in enumerate(events):
            if ed.get('id') == event_id:
                del events[idx]
                return True
        return False

    def list_events_by_category(self, category_id: str, *, sort_by_start: bool = True) -> List[Event]:
        res = [e for e in self.list_events() if e.category_id == category_id]
        if sort_by_start:
            res = self.sort_events_by_start(res)
        return res

    def sort_events_by_start(self, events: List[Event], reverse: bool = False) -> List[Event]:
        return sorted(events, key=lambda e: (e.start or ''), reverse=reverse)

    def events_for_date(self, iso_date: str) -> List[Event]:
        results = []
        for e in self.list_events():
            try:
                if e.occurs_on(iso_date):
                    results.append(e)
            except Exception:
                s = (e.start.split('T')[0]) if e.start else ''
                if e.end:
                    ed = e.end.split('T')[0]
                    if s <= iso_date <= ed:
                        results.append(e)
                else:
                    if s <= iso_date:
                        results.append(e)
        return results
