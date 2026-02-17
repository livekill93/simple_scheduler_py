"""Linear timeline renderer for events."""

import tkinter as tk
from tkinter import Canvas
from datetime import datetime, date, timedelta
from typing import List, Callable, Dict
import calendar

from models.schedule import Event
from models.category import Category
from ui.fonts import DEFAULT_FONT, SMALL_FONT


class TimelineRenderer:
    """Renders events in a calendar-grid timeline format."""
    
    EVENT_ITEM_HEIGHT = 45  # Height of each event item in grid
    PADDING = 20      # Padding around canvas
    DATE_COLUMN_WIDTH = 60  # Width of each date column
    HEADER_HEIGHT = 50  # Height for date/day headers
    
    def __init__(self, canvas: Canvas, events: List[Event], categories: List[Category], 
                 start_date: date = None, months_span: int = 3, on_event_click: Callable = None):
        self.canvas = canvas
        self.events = sorted(events, key=lambda e: e.start or '')
        self.categories = {c.id: c for c in categories}
        self.on_event_click = on_event_click
        self.start_date = start_date or date.today()
        self.end_date = self._add_months(self.start_date, months_span)
        
        self.event_ids = {}  # Maps canvas item ID to Event object
        self.date_positions = {}  # Maps date to x coordinate
        self.today_scroll_x = None
        
    def _add_months(self, d: date, months: int) -> date:
        """Add months to a date."""
        month = d.month - 1 + months
        year = d.year + month // 12
        month = month % 12 + 1
        day = min(d.day, 28)
        return date(year, month, day)
    
    def render(self):
        """Render the timeline on the canvas."""
        self.canvas.delete('all')
        self.event_ids.clear()
        self.date_positions.clear()
        self.today_scroll_x = None
        
        # Get all events in the month
        filtered_events = [
            e for e in self.events
            if e.start and self.start_date <= datetime.fromisoformat(e.start).date() <= self.end_date
        ]
        
        # Draw main header with date range
        y = self.PADDING
        self.canvas.create_text(
            self.PADDING + 10,
            y,
            text=f"📅 {self.start_date.strftime('%Y년 %m월')} ~ {self.end_date.strftime('%m월')}",
            font=("Segoe UI", 12, "bold"),
            anchor='nw',
            fill='#333'
        )
        
        y += 35
        
        # Draw date/day headers and get date positions
        self._draw_date_headers(y)
        y += self.HEADER_HEIGHT
        
        # Create a mapping of dates to events that span across them
        month_start = date(self.start_date.year, self.start_date.month, 1)
        last_day = calendar.monthrange(self.start_date.year, self.start_date.month)[1]
        month_end = date(self.start_date.year, self.start_date.month, last_day)
        
        # Generate all dates in the month
        all_month_dates = []
        current = month_start
        while current <= month_end:
            all_month_dates.append(current)
            current += timedelta(days=1)
        
        # Create position tracking for each event across dates
        event_positions = {}  # Maps event_id to assigned row number
        events_by_row = {}  # Maps row number to list of events
        row_counter = 0
        
        # Assign row positions for each event
        for event in filtered_events:
            event_start = datetime.fromisoformat(event.start).date()
            event_end = datetime.fromisoformat(event.end).date() if event.end else event_start
            
            # Find available row for this event
            assigned_row = None
            for row_num in range(row_counter + 1):
                if row_num not in events_by_row:
                    events_by_row[row_num] = []
                
                # Check if row is available for this event's date range
                row_available = True
                for existing_event in events_by_row[row_num]:
                    existing_start = datetime.fromisoformat(existing_event.start).date()
                    existing_end = datetime.fromisoformat(existing_event.end).date() if existing_event.end else existing_start
                    
                    # Check for overlap
                    if not (event_end < existing_start or event_start > existing_end):
                        row_available = False
                        break
                
                if row_available:
                    assigned_row = row_num
                    break
            
            if assigned_row is None:
                assigned_row = row_counter
                row_counter += 1
                events_by_row[assigned_row] = []
            
            event_positions[event.id] = assigned_row
            events_by_row[assigned_row].append(event)
        
        # Draw events across their date ranges
        for event in filtered_events:
            event_start = datetime.fromisoformat(event.start).date()
            event_end = datetime.fromisoformat(event.end).date() if event.end else event_start
            
            # Get the assigned row for this event
            row = event_positions[event.id]
            event_y = y + row * self.EVENT_ITEM_HEIGHT
            
            # Draw event across all dates in its range
            for current_date in all_month_dates:
                if event_start <= current_date <= event_end:
                    if current_date in self.date_positions:
                        x = self.date_positions[current_date]
                        is_start = (current_date == event_start)
                        is_end = (current_date == event_end)
                        self._draw_event_card(event, x, event_y, is_start, is_end)
        
        # Update canvas scroll region
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
        
        # Scroll to today's date if available
        if self.today_scroll_x:
            bbox = self.canvas.bbox('all')
            if bbox and bbox[2] - bbox[0] > 0:
                scroll_x = (self.today_scroll_x - self.PADDING) / (bbox[2] - bbox[0])
                self.canvas.xview_moveto(max(0, min(1, scroll_x - 0.3)))  # Center with offset
    
    def _draw_date_headers(self, y: int):
        """Draw date and day headers horizontally for the entire month."""
        # Get the month from start_date
        month_start = date(self.start_date.year, self.start_date.month, 1)
        last_day = calendar.monthrange(self.start_date.year, self.start_date.month)[1]
        month_end = date(self.start_date.year, self.start_date.month, last_day)
        
        # Generate all dates in the month
        all_dates = []
        current = month_start
        while current <= month_end:
            all_dates.append(current)
            current += timedelta(days=1)
        
        # Draw header background
        header_width = len(all_dates) * self.DATE_COLUMN_WIDTH + self.PADDING + 20
        self.canvas.create_rectangle(
            self.PADDING,
            y,
            header_width,
            y + self.HEADER_HEIGHT,
            fill='#F5F5F5',
            outline='#CCCCCC'
        )
        
        # Draw date headers
        x = self.PADDING + 10
        day_names = ['월', '화', '수', '목', '금', '토', '일']
        today = date.today()
        
        for current_date in all_dates:
            is_today = current_date == today
            
            # Store position for this date
            self.date_positions[current_date] = x + self.DATE_COLUMN_WIDTH // 2
            
            # Day name
            day_name = day_names[current_date.weekday()]
            day_color = '#FF6B6B' if is_today else '#666'
            day_font_weight = "bold" if is_today else "normal"
            
            self.canvas.create_text(
                x + self.DATE_COLUMN_WIDTH // 2,
                y + 10,
                text=day_name,
                font=("Segoe UI", 9, day_font_weight),
                anchor='center',
                fill=day_color
            )
            
            # Date
            date_str = current_date.strftime('%m.%d')
            date_color = '#FF6B6B' if is_today else '#333'
            date_font_weight = "bold" if is_today else "normal"
            
            self.canvas.create_text(
                x + self.DATE_COLUMN_WIDTH // 2,
                y + 28,
                text=date_str,
                font=("Segoe UI", 10, date_font_weight),
                anchor='center',
                fill=date_color
            )
            
            # Draw vertical line for today
            if is_today:
                self.canvas.create_line(
                    x,
                    y,
                    x,
                    y + self.HEADER_HEIGHT,
                    fill='#FF6B6B',
                    width=2
                )
                self.canvas.create_line(
                    x + self.DATE_COLUMN_WIDTH,
                    y,
                    x + self.DATE_COLUMN_WIDTH,
                    y + self.HEADER_HEIGHT,
                    fill='#FF6B6B',
                    width=2
                )
                self.today_scroll_x = x + self.DATE_COLUMN_WIDTH // 2
            
            x += self.DATE_COLUMN_WIDTH
    
    def _draw_event_card(self, event: Event, x: int, y: int, is_start: bool = True, is_end: bool = True):
        """Draw a single event card in grid position."""
        # Get category color
        category = self.categories.get(event.category_id)
        color = category.color if category else '#CCCCCC'
        
        # Draw event card background
        card_width = self.DATE_COLUMN_WIDTH - 4
        card_height = self.EVENT_ITEM_HEIGHT - 4
        
        # Adjust card drawing based on position (start/middle/end)
        if is_start and is_end:
            # Single day event - full card
            card_id = self.canvas.create_rectangle(
                x - card_width // 2,
                y + 2,
                x + card_width // 2,
                y + card_height,
                fill=color,
                outline='#999999',
                width=1
            )
        elif is_start:
            # Start of multi-day event - rounded left
            card_id = self.canvas.create_rectangle(
                x - card_width // 2,
                y + 2,
                x + card_width // 2 + 5,
                y + card_height,
                fill=color,
                outline='#999999',
                width=1
            )
        elif is_end:
            # End of multi-day event - rounded right
            card_id = self.canvas.create_rectangle(
                x - card_width // 2 - 5,
                y + 2,
                x + card_width // 2,
                y + card_height,
                fill=color,
                outline='#999999',
                width=1
            )
        else:
            # Middle of multi-day event - extended
            card_id = self.canvas.create_rectangle(
                x - card_width // 2 - 5,
                y + 2,
                x + card_width // 2 + 5,
                y + card_height,
                fill=color,
                outline=None
            )
        
        # Draw event title (only on first day)
        if is_start:
            title_text = event.title[:12]  # Truncate to fit
            if len(event.title) > 12:
                title_text += '..'
            
            title_id = self.canvas.create_text(
                x - card_width // 4,
                y + 8,
                text=title_text,
                font=("Segoe UI", 8, "bold"),
                anchor='nw',
                fill='white'
            )
        else:
            title_id = None
        
        # Draw category name (only on first day)
        if is_start:
            cat_text = category.name if category else 'N/A'
            cat_id = self.canvas.create_text(
                x - card_width // 4,
                y + 22,
                text=cat_text,
                font=("Segoe UI", 7),
                anchor='nw',
                fill='white'
            )
        else:
            cat_id = None
        
        # Store mapping for click handler
        event_item_ids = [card_id]
        if title_id:
            event_item_ids.append(title_id)
        if cat_id:
            event_item_ids.append(cat_id)
        
        for item_id in event_item_ids:
            self.event_ids[item_id] = event
        
        # Add click handler
        if self.on_event_click:
            for item_id in event_item_ids:
                self.canvas.tag_bind(item_id, '<Button-1>', lambda e, evt=event: self.on_event_click(evt))
                self.canvas.tag_bind(item_id, '<Enter>', lambda e, rid=card_id, c=color: self.canvas.itemconfig(rid, fill=self._lighten_color(c)))
                self.canvas.tag_bind(item_id, '<Leave>', lambda e, rid=card_id, c=color: self.canvas.itemconfig(rid, fill=c))
    
    def _lighten_color(self, hex_color: str) -> str:
        """Lighten a hex color for hover effect."""
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r, g, b = min(255, r + 30), min(255, g + 30), min(255, b + 30)
        return f'#{r:02x}{g:02x}{b:02x}'


