"""Category management tab."""

import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
from models.category import Category


class CategoryTab(ttk.Frame):
    """Tab for managing event categories."""
    
    def __init__(self, parent, schedule_service, on_data_changed=None):
        super().__init__(parent)
        self.svc = schedule_service
        self.on_data_changed = on_data_changed
        
        self._build_ui()
        self.refresh()
    
    def _build_ui(self):
        """Build the category management UI."""
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(toolbar, text="+ 새 카테고리", command=self._add_category).pack(side='left', padx=2)
        ttk.Button(toolbar, text="✏️ 편집", command=self._edit_category).pack(side='left', padx=2)
        ttk.Button(toolbar, text="🗑️ 삭제", command=self._delete_category).pack(side='left', padx=2)
        ttk.Button(toolbar, text="새로고침", command=self.refresh).pack(side='left', padx=2)
        
        # Listbox with categories
        list_frame = ttk.Frame(self)
        list_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        ttk.Label(list_frame, text="카테고리 목록:").pack(anchor='w')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, height=15)
        self.listbox.pack(fill='both', expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        self.listbox.bind('<Double-1>', lambda e: self._edit_category())
        
        # Details panel
        details_frame = ttk.LabelFrame(self, text="카테고리 상세")
        details_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(details_frame, text="이름:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.name_var, state='readonly', width=30).grid(row=0, column=1, sticky='ew', padx=5, pady=5)
        
        ttk.Label(details_frame, text="색상:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.color_frame = tk.Frame(details_frame, width=30, height=30, bg='white', relief='solid', borderwidth=1)
        self.color_frame.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        self.color_frame.pack_propagate(False)
        
        ttk.Label(details_frame, text="마커:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.marker_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.marker_var, state='readonly', width=30).grid(row=2, column=1, sticky='ew', padx=5, pady=5)
        
        ttk.Label(details_frame, text="아이콘 경로:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.icon_var = tk.StringVar()
        ttk.Entry(details_frame, textvariable=self.icon_var, state='readonly', width=30).grid(row=3, column=1, sticky='ew', padx=5, pady=5)
        
        details_frame.columnconfigure(1, weight=1)
        
        self.listbox.bind('<<ListboxSelect>>', self._on_select)
        self.categories = []
    
    def refresh(self):
        """Reload categories."""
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
        self.name_var.set(cat.name)
        self.marker_var.set(cat.marker)
        self.icon_var.set(cat.icon_path or '(없음)')
        self.color_frame.config(bg=cat.color)
    
    def _add_category(self):
        """Open dialog to add new category."""
        dialog = CategoryDialog(self.winfo_toplevel(), category=None)
        self.wait_window(dialog)
        
        if dialog.result:
            self.svc.add_category(dialog.result)
            self.refresh()
            if self.on_data_changed:
                self.on_data_changed()
    
    def _edit_category(self):
        """Open dialog to edit selected category."""
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("선택 필요", "편집할 카테고리를 선택하세요.")
            return
        
        cat = self.categories[selection[0]]
        
        dialog = CategoryDialog(self.winfo_toplevel(), category=cat)
        self.wait_window(dialog)
        
        if dialog.result:
            self.svc.update_category(dialog.result)
            self.refresh()
            if self.on_data_changed:
                self.on_data_changed()
    
    def _delete_category(self):
        """Delete selected category."""
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("선택 필요", "삭제할 카테고리를 선택하세요.")
            return
        
        cat = self.categories[selection[0]]
        
        if messagebox.askyesno("확인", f"'{cat.name}' 카테고리를 삭제하시겠습니까?\n\n이 카테고리의 모든 일정도 삭제됩니다."):
            self.svc.delete_category(cat.id)
            self.refresh()
            if self.on_data_changed:
                self.on_data_changed()


class CategoryDialog(tk.Toplevel):
    """Dialog for adding or editing a category."""
    
    def __init__(self, parent, category: Category = None):
        super().__init__(parent)
        self.title("카테고리 추가" if category is None else "카테고리 편집")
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
        main_frame = ttk.Frame(self, padding="12")
        main_frame.pack(fill='both', expand=True)
        
        # Name
        ttk.Label(main_frame, text="이름:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.name_var = tk.StringVar(value=self.category.name if self.category else '')
        ttk.Entry(main_frame, textvariable=self.name_var, width=30).grid(row=0, column=1, sticky='ew', padx=5, pady=5)
        
        # Color
        ttk.Label(main_frame, text="색상:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        color_frame = ttk.Frame(main_frame)
        color_frame.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        
        self.color_display = tk.Frame(color_frame, width=50, height=30, bg=self.selected_color, relief='solid', borderwidth=1)
        self.color_display.pack(side='left', padx=5)
        self.color_display.pack_propagate(False)
        
        ttk.Button(color_frame, text="색상 선택", command=self._choose_color).pack(side='left', padx=5)
        
        # Marker
        ttk.Label(main_frame, text="마커 기호:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.marker_var = tk.StringVar(value=self.category.marker if self.category else '●')
        ttk.Entry(main_frame, textvariable=self.marker_var, width=30).grid(row=2, column=1, sticky='ew', padx=5, pady=5)
        
        # Icon path
        ttk.Label(main_frame, text="아이콘 경로:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.icon_var = tk.StringVar(value=self.category.icon_path if self.category else '')
        ttk.Entry(main_frame, textvariable=self.icon_var, width=30).grid(row=3, column=1, sticky='ew', padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
        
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
        marker = self.marker_var.get().strip()
        icon = self.icon_var.get().strip()
        
        if not name:
            messagebox.showwarning("입력 오류", "카테고리 이름을 입력하세요.")
            return
        
        if not marker:
            messagebox.showwarning("입력 오류", "마커 기호를 입력하세요.")
            return
        
        if self.category:
            # Update
            self.category.name = name
            self.category.color = self.selected_color
            self.category.marker = marker
            self.category.icon_path = icon if icon else None
            self.result = self.category
        else:
            # Create new
            self.result = Category(name=name, color=self.selected_color, marker=marker, icon_path=icon if icon else None)
        
        self.destroy()
