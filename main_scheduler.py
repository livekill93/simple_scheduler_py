"""Main scheduler application window with linear timeline."""

import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import date

from services.icon_manager import IconManager
from services.schedule_service import ScheduleService
from settings.settings_manager import ConfigManager
from ui.fonts import DEFAULT_FONT, TITLE_FONT, HEADER_FONT
from ui.timeline_renderer import TimelineRenderer
from ui.event_modal import EventModal
from ui.category_manager import CategoryManager


def load_json(path: Path):
    """Load JSON file or return empty dict."""
    if not path.exists():
        return {}
    with path.open('r', encoding='utf-8') as f:
        return json.load(f)


def save_json(path: Path, data: dict):
    """Save dict to JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class SchedulerApp:
    """Main scheduler application window."""
    
    MONTHS_OPTIONS = [1, 3, 6, 9, 12]
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Scheduler - 일정 관리")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        # Setup paths
        self.base = Path(__file__).resolve().parent
        self.data_dir = self.base / 'data'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.categories_path = self.data_dir / 'categories.json'
        self.schedules_path = self.data_dir / 'schedules.json'
        self.settings_path = self.data_dir / 'settings.json'
        
        # Load data
        data = {
            'categories': load_json(self.categories_path).get('categories', self._default_categories()),
            'events': load_json(self.schedules_path).get('events', []),
        }
        
        # Initialize services
        self.svc = ScheduleService(data)
        self.icon_mgr = IconManager(str(self.base / 'assets' / 'icons'))
        self.cfg_mgr = ConfigManager(str(self.settings_path))
        
        self.months_span = 3  # Default 3 months
        self.timeline_renderer = None
        
        self._build_ui()
        self._save_data()
    
    def _default_categories(self):
        """Return default categories."""
        return [
            {
                'id': 'cat-work',
                'name': '업무',
                'color': '#FF6B6B',
                'marker': '▼',
                'icon_path': None
            },
            {
                'id': 'cat-personal',
                'name': '개인',
                'color': '#4ECDC4',
                'marker': '●',
                'icon_path': None
            },
            {
                'id': 'cat-meeting',
                'name': '회의',
                'color': '#95E1D3',
                'marker': '■',
                'icon_path': None
            }
        ]
    
    def _build_ui(self):
        """Build the main UI."""
        # Menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, font=DEFAULT_FONT)
        menubar.add_cascade(label='파일', menu=file_menu)
        file_menu.add_command(label='저장 (Ctrl+S)', command=self._save_data)
        file_menu.add_separator()
        file_menu.add_command(label='종료', command=self.root.quit)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0, font=DEFAULT_FONT)
        menubar.add_cascade(label='편집', menu=edit_menu)
        edit_menu.add_command(label='새로고침 (F5)', command=self._refresh)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, font=DEFAULT_FONT)
        menubar.add_cascade(label='도움말', menu=help_menu)
        help_menu.add_command(label='정보', command=self._show_about)
        
        # ========== TOP SECTION ==========
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(top_frame, text="표시 기간:", font=DEFAULT_FONT).pack(side='left', padx=5)
        
        # Months selection
        self.months_var = tk.IntVar(value=3)
        for months in self.MONTHS_OPTIONS:
            ttk.Radiobutton(
                top_frame,
                text=f"{months}개월",
                variable=self.months_var,
                value=months,
                command=self._on_months_changed
            ).pack(side='left', padx=2)
        
        # ========== CENTER SECTION (Timeline) ==========
        canvas_frame = ttk.Frame(self.root)
        canvas_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Create canvas with scrollbars (vertical and horizontal)
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient='vertical')
        v_scrollbar.pack(side='right', fill='y')
        
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient='horizontal')
        h_scrollbar.pack(side='bottom', fill='x')
        
        self.timeline_canvas = tk.Canvas(
            canvas_frame,
            bg='white',
            highlightthickness=1,
            highlightbackground='#CCCCCC',
            yscrollcommand=v_scrollbar.set,
            xscrollcommand=h_scrollbar.set
        )
        self.timeline_canvas.pack(side='left', fill='both', expand=True)
        v_scrollbar.config(command=self.timeline_canvas.yview)
        h_scrollbar.config(command=self.timeline_canvas.xview)
        
        # Mousewheel scrolling
        self.timeline_canvas.bind('<MouseWheel>', self._on_mousewheel)
        self.timeline_canvas.bind('<Button-4>', self._on_mousewheel)
        self.timeline_canvas.bind('<Button-5>', self._on_mousewheel)
        
        # ========== BOTTOM SECTION (Buttons) ==========
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(
            button_frame,
            text="+ 일정 추가",
            command=self._add_event,
            width=20
        ).pack(side='left', padx=5)
        
        ttk.Button(
            button_frame,
            text="⚙️ 카테고리 관리",
            command=self._open_category_manager,
            width=20
        ).pack(side='left', padx=5)
        
        ttk.Button(
            button_frame,
            text="🔄 새로고침",
            command=self._refresh,
            width=20
        ).pack(side='left', padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="준비됨")
        status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief='sunken',
            font=DEFAULT_FONT
        )
        status_bar.pack(fill='x', side='bottom')
        
        # Initial render
        self._render_timeline()
    
    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling."""
        if event.num == 5 or event.delta < 0:
            self.timeline_canvas.yview_scroll(1, 'units')
        elif event.num == 4 or event.delta > 0:
            self.timeline_canvas.yview_scroll(-1, 'units')
    
    def _on_months_changed(self):
        """Handle months selection change."""
        self.months_span = self.months_var.get()
        self._render_timeline()
    
    def _render_timeline(self):
        """Render the timeline."""
        self.timeline_renderer = TimelineRenderer(
            self.timeline_canvas,
            self.svc.list_events(),
            self.svc.get_categories(),
            start_date=date.today(),
            months_span=self.months_span,
            on_event_click=self._on_event_click
        )
        self.timeline_renderer.render()
    
    def _on_event_click(self, event):
        """Handle event click."""
        # Open event editor
        self._edit_event(event)
    
    def _add_event(self):
        """Open modal to create a new event."""
        categories = self.svc.get_categories()
        
        def on_save(event):
            if event.id is None:
                self.svc.add_event(event)
            else:
                self.svc.update_event(event)
            self._save_data()
            self._render_timeline()
            self.status_var.set("일정이 추가되었습니다")
        
        modal = EventModal(
            self.root,
            categories=categories,
            event=None,
            on_save=on_save,
            on_add_category=self._open_category_manager_for_modal
        )
    
    def _edit_event(self, event):
        """Open modal to edit an event."""
        categories = self.svc.get_categories()
        
        def on_save(updated_event):
            self.svc.update_event(updated_event)
            self._save_data()
            self._render_timeline()
            self.status_var.set("일정이 수정되었습니다")
        
        modal = EventModal(
            self.root,
            categories=categories,
            event=event,
            on_save=on_save,
            on_add_category=self._open_category_manager_for_modal
        )
    
    def _open_category_manager(self):
        """Open category manager window."""
        def on_saved():
            self._refresh()
            self.status_var.set("카테고리가 변경되었습니다")
        
        CategoryManager(self.root, self.svc, on_saved=on_saved)
    
    def _open_category_manager_for_modal(self):
        """Open category manager from modal and return updated categories."""
        def on_saved():
            self._refresh()
        
        CategoryManager(self.root, self.svc, on_saved=on_saved)
        return self.svc.get_categories()
    
    def _refresh(self):
        """Refresh the application."""
        self.svc._data = {
            'categories': load_json(self.categories_path).get('categories', []),
            'events': load_json(self.schedules_path).get('events', []),
        }
        self._render_timeline()
        self.status_var.set("새로고침 완료")
    
    def _save_data(self):
        """Save all data to JSON files."""
        categories = {'categories': [c.to_dict() for c in self.svc.get_categories()]}
        schedules = {'events': [e.to_dict() for e in self.svc.list_events()]}
        
        save_json(self.categories_path, categories)
        save_json(self.schedules_path, schedules)
    
    def _show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "정보",
            "Scheduler v2.0\n\n선형 타임라인 기반 스케줄러\n\n© 2026"
        )
    
    def run(self):
        """Run the application."""
        self.root.mainloop()


if __name__ == '__main__':
    app = SchedulerApp()
    app.run()
