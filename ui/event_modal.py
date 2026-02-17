"""Event creation/editing modal dialog."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from typing import Optional, Callable, List

from models.schedule import Event
from models.category import Category
from ui.fonts import DEFAULT_FONT, TITLE_FONT, SMALL_FONT


class EventModal(tk.Toplevel):
    """Modal dialog for creating or editing an event."""
    
    def __init__(self, parent, categories: List[Category], event: Optional[Event] = None, 
                 on_save: Optional[Callable] = None, on_add_category: Optional[Callable] = None):
        super().__init__(parent)
        self.title("일정 추가" if event is None else "일정 수정")
        self.geometry("500x450")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.event = event
        self.on_save = on_save
        self.on_add_category = on_add_category
        self.categories = categories
        self.result = None
        
        self._build_ui()
        self._load_event_data()
    
    def _build_ui(self):
        """Build the modal UI."""
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill='both', expand=True)
        
        # Title label
        title_label = ttk.Label(main_frame, text="일정 추가" if self.event is None else "일정 수정", 
                 font=TITLE_FONT)
        title_label.pack(anchor='w', pady=(0, 15))
        
        # Content frame for grid layout
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True)
        
        # Title
        ttk.Label(content_frame, text="제목:", font=DEFAULT_FONT).grid(row=0, column=0, sticky='w', padx=5, pady=8)
        self.title_var = tk.StringVar()
        title_entry = ttk.Entry(content_frame, textvariable=self.title_var, font=DEFAULT_FONT, width=40)
        title_entry.grid(row=0, column=1, sticky='ew', padx=5, pady=8)
        title_entry.focus()
        
        # Category
        ttk.Label(content_frame, text="카테고리:", font=DEFAULT_FONT).grid(row=1, column=0, sticky='w', padx=5, pady=8)
        
        cat_frame = ttk.Frame(content_frame)
        cat_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=8)
        
        self.category_var = tk.StringVar()
        cat_names = [c.name for c in self.categories]
        self.category_menu = ttk.Combobox(
            cat_frame,
            textvariable=self.category_var,
            values=cat_names,
            font=DEFAULT_FONT,
            width=30,
            state='readonly'
        )
        self.category_menu.pack(side='left', fill='x', expand=True)
        
        ttk.Button(cat_frame, text="+ 새로 추가", command=self._add_category).pack(side='left', padx=5)
        
        # Start Date
        ttk.Label(content_frame, text="시작 날짜:", font=DEFAULT_FONT).grid(row=2, column=0, sticky='w', padx=5, pady=8)
        self.start_date_var = tk.StringVar()
        start_entry = ttk.Entry(content_frame, textvariable=self.start_date_var, font=DEFAULT_FONT, width=40)
        start_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=8)
        ttk.Label(content_frame, text="(YYYY-MM-DD)", font=SMALL_FONT, foreground='gray').grid(row=2, column=2, padx=5)
        
        # End Date
        ttk.Label(content_frame, text="종료 날짜:", font=DEFAULT_FONT).grid(row=3, column=0, sticky='w', padx=5, pady=8)
        self.end_date_var = tk.StringVar()
        end_entry = ttk.Entry(content_frame, textvariable=self.end_date_var, font=DEFAULT_FONT, width=40)
        end_entry.grid(row=3, column=1, sticky='ew', padx=5, pady=8)
        ttk.Label(content_frame, text="(선택사항, 미입력 시 진행중)", font=SMALL_FONT, foreground='gray').grid(row=3, column=2, padx=5)
        
        # Description
        ttk.Label(content_frame, text="설명:", font=DEFAULT_FONT).grid(row=4, column=0, sticky='nw', padx=5, pady=8)
        self.desc_text = tk.Text(content_frame, font=DEFAULT_FONT, width=40, height=5)
        self.desc_text.grid(row=4, column=1, columnspan=2, sticky='ew', padx=5, pady=8)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=15)
        
        ttk.Button(button_frame, text="저장", command=self._save).pack(side='left', padx=5)
        ttk.Button(button_frame, text="취소", command=self.destroy).pack(side='left', padx=5)
        
        content_frame.columnconfigure(1, weight=1)
    
    def _load_event_data(self):
        """Load event data into form (for editing)."""
        if self.event:
            self.title_var.set(self.event.title)
            # Find category name
            for cat in self.categories:
                if cat.id == self.event.category_id:
                    self.category_var.set(cat.name)
                    break
            if self.event.start:
                self.start_date_var.set(str(self.event.start[:10]))
            if self.event.end:
                self.end_date_var.set(str(self.event.end[:10]))
            if self.event.description:
                self.desc_text.insert('1.0', self.event.description)
    
    def _add_category(self):
        """Open category manager to add new category."""
        if self.on_add_category:
            self.on_add_category()
            # Refresh category list
            self.categories = self.on_add_category() or self.categories
            cat_names = [c.name for c in self.categories]
            self.category_menu['values'] = cat_names
    
    def _save(self):
        """Validate and save the event."""
        title = self.title_var.get().strip()
        category_name = self.category_var.get().strip()
        start_str = self.start_date_var.get().strip()
        end_str = self.end_date_var.get().strip()
        description = self.desc_text.get('1.0', 'end-1c').strip()
        
        # Validation
        if not title:
            messagebox.showwarning("입력 오류", "제목을 입력하세요.")
            return
        
        if not category_name:
            messagebox.showwarning("입력 오류", "카테고리를 선택하세요.")
            return
        
        if not start_str:
            messagebox.showwarning("입력 오류", "시작 날짜를 입력하세요.")
            return
        
        # Find category ID from name
        category_id = None
        for cat in self.categories:
            if cat.name == category_name:
                category_id = cat.id
                break
        
        if not category_id:
            messagebox.showerror("오류", "카테고리를 찾을 수 없습니다.")
            return
        
        # Parse dates
        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
        except ValueError:
            messagebox.showerror("날짜 오류", f"시작 날짜 형식이 잘못되었습니다: {start_str}")
            return
        
        end_date = None
        if end_str:
            try:
                end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
            except ValueError:
                messagebox.showerror("날짜 오류", f"종료 날짜 형식이 잘못되었습니다: {end_str}")
                return
        
        # Create or update event
        if self.event:
            self.event.title = title
            self.event.category_id = category_id
            self.event.start = str(start_date)
            self.event.end = str(end_date) if end_date else None
            self.event.description = description
            self.result = self.event
        else:
            self.result = Event(
                id=None,
                title=title,
                category_id=category_id,
                start=str(start_date),
                end=str(end_date) if end_date else None,
                description=description
            )
        
        if self.on_save:
            self.on_save(self.result)
        
        self.destroy()

