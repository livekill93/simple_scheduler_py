"""Category manager window."""

import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
from typing import Callable, Optional
from uuid import uuid4

from models.category import Category
from ui.fonts import DEFAULT_FONT, TITLE_FONT, SMALL_FONT


class CategoryManager(tk.Toplevel):
    """Window for managing categories."""
    
    def __init__(self, parent, schedule_service, on_saved: Optional[Callable] = None):
        super().__init__(parent)
        self.title("카테고리 관리")
        self.geometry("500x400")
        self.resizable(False, False)
        
        self.svc = schedule_service
        self.on_saved = on_saved
        self.selected_category = None
        
        self._build_ui()
        self._load_categories()
    
    def _build_ui(self):
        """Build the manager UI."""
        # Main frame
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill='both', expand=True)
        
        # Title
        ttk.Label(main_frame, text="카테고리 관리", font=TITLE_FONT).pack(anchor='w', pady=(0, 10))
        
        # List frame
        list_frame = ttk.LabelFrame(main_frame, text="카테고리 목록", padding="10")
        list_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Listbox with scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=DEFAULT_FONT,
            height=10
        )
        self.listbox.pack(fill='both', expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        self.listbox.bind('<<ListboxSelect>>', self._on_select)
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Button(button_frame, text="+ 추가", command=self._add_category).pack(side='left', padx=2)
        ttk.Button(button_frame, text="✏️ 수정", command=self._edit_category).pack(side='left', padx=2)
        ttk.Button(button_frame, text="🗑️ 삭제", command=self._delete_category).pack(side='left', padx=2)
        
        # Details frame
        details_frame = ttk.LabelFrame(main_frame, text="상세 정보", padding="10")
        details_frame.pack(fill='x')
        
        # Name
        ttk.Label(details_frame, text="이름:", font=DEFAULT_FONT).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.name_var = tk.StringVar()
        ttk.Label(details_frame, textvariable=self.name_var, font=DEFAULT_FONT).grid(row=0, column=1, sticky='w', padx=5, pady=5)
        
        # Color
        ttk.Label(details_frame, text="색상:", font=DEFAULT_FONT).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.color_frame = tk.Frame(details_frame, width=40, height=25, bg='white', relief='solid', borderwidth=1)
        self.color_frame.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        self.color_frame.pack_propagate(False)
        
        # Icon
        ttk.Label(details_frame, text="아이콘:", font=DEFAULT_FONT).grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.icon_var = tk.StringVar()
        ttk.Label(details_frame, textvariable=self.icon_var, font=DEFAULT_FONT).grid(row=2, column=1, sticky='w', padx=5, pady=5)
        
        self.categories = []
    
    def _load_categories(self):
        """Load categories from service."""
        self.categories = self.svc.get_categories()
        self.listbox.delete(0, tk.END)
        
        for cat in self.categories:
            self.listbox.insert(tk.END, cat.name)
    
    def _on_select(self, event):
        """Handle category selection."""
        selection = self.listbox.curselection()
        if not selection:
            return
        
        cat = self.categories[selection[0]]
        self.selected_category = cat
        
        self.name_var.set(cat.name)
        self.color_frame.config(bg=cat.color)
        self.icon_var.set(cat.icon or cat.default_icon)
    
    def _add_category(self):
        """Open dialog to add category."""
        dialog = CategoryDialog(self, category=None)
        self.wait_window(dialog)
        
        if dialog.result:
            self.svc.add_category(dialog.result)
            self._load_categories()
            if self.on_saved:
                self.on_saved()
    
    def _edit_category(self):
        """Open dialog to edit selected category."""
        if not self.selected_category:
            messagebox.showwarning("선택 필요", "수정할 카테고리를 선택하세요.")
            return
        
        dialog = CategoryDialog(self, category=self.selected_category)
        self.wait_window(dialog)
        
        if dialog.result:
            self.svc.update_category(dialog.result)
            self._load_categories()
            if self.on_saved:
                self.on_saved()
    
    def _delete_category(self):
        """Delete selected category."""
        if not self.selected_category:
            messagebox.showwarning("선택 필요", "삭제할 카테고리를 선택하세요.")
            return
        
        if messagebox.askyesno("확인", f"'{self.selected_category.name}' 카테고리를 삭제하시겠습니까?\n\n이 카테고리의 모든 일정도 삭제됩니다."):
            self.svc.delete_category(self.selected_category.id)
            self._load_categories()
            if self.on_saved:
                self.on_saved()


class CategoryDialog(tk.Toplevel):
    """Dialog for adding/editing a category."""
    
    def __init__(self, parent, category: Optional[Category] = None):
        super().__init__(parent)
        self.title("카테고리 추가" if category is None else "카테고리 수정")
        self.geometry("400x300")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.category = category
        self.result = None
        self.selected_color = category.color if category else '#FF5733'
        
        self._build_ui()
    
    def _build_ui(self):
        """Build dialog UI."""
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill='both', expand=True)
        
        # Name
        ttk.Label(main_frame, text="이름:", font=DEFAULT_FONT).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.name_var = tk.StringVar(value=self.category.name if self.category else '')
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, font=DEFAULT_FONT, width=30)
        name_entry.grid(row=0, column=1, sticky='ew', padx=5, pady=5)
        name_entry.focus()
        
        # Color
        ttk.Label(main_frame, text="색상:", font=DEFAULT_FONT).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        color_frame = ttk.Frame(main_frame)
        color_frame.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        
        self.color_display = tk.Frame(color_frame, width=50, height=30, bg=self.selected_color, relief='solid', borderwidth=1)
        self.color_display.pack(side='left', padx=5)
        self.color_display.pack_propagate(False)
        
        ttk.Button(color_frame, text="색상 선택", command=self._choose_color).pack(side='left', padx=5)
        
        # Icon
        ttk.Label(main_frame, text="아이콘:", font=DEFAULT_FONT).grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.icon_var = tk.StringVar(value=self.category.icon or self.category.default_icon if self.category else '●')
        icon_entry = ttk.Entry(main_frame, textvariable=self.icon_var, font=DEFAULT_FONT, width=30)
        icon_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=15)
        
        ttk.Button(button_frame, text="저장", command=self._save).pack(side='left', padx=5)
        ttk.Button(button_frame, text="취소", command=self.destroy).pack(side='left', padx=5)
        
        main_frame.columnconfigure(1, weight=1)
    
    def _choose_color(self):
        """Open color chooser."""
        color = colorchooser.askcolor(color=self.selected_color, title="색상 선택")[1]
        if color:
            self.selected_color = color
            self.color_display.config(bg=color)
    
    def _save(self):
        """Save category."""
        name = self.name_var.get().strip()
        icon = self.icon_var.get().strip()
        
        if not name:
            messagebox.showwarning("입력 오류", "카테고리 이름을 입력하세요.")
            return
        
        if not icon:
            messagebox.showwarning("입력 오류", "아이콘 기호를 입력하세요.")
            return
        
        if self.category:
            self.category.name = name
            self.category.color = self.selected_color
            self.category.icon = icon
            self.result = self.category
        else:
            self.result = Category(id=str(uuid4()), name=name, color=self.selected_color, icon=icon)
        
        self.destroy()
