"""
Academic Planner - A desktop app for tracking research articles and to-dos.
Built with CustomTkinter for a modern dark-themed UI.
"""

import customtkinter as ctk
import json
import os
import uuid
from datetime import date
from tkinter import messagebox

# ─── Constants ────────────────────────────────────────────────────────────────

STAGES = ("data_collection", "analysis", "writing", "review", "r_and_r", "accept")

STAGE_CONFIG = {
    "data_collection": {"name": "Data Collection", "bg": "#1a3a4a", "accent": "#2196F3"},
    "analysis":        {"name": "Analysis",        "bg": "#1a3a2a", "accent": "#4CAF50"},
    "writing":         {"name": "Writing",          "bg": "#3a3a1a", "accent": "#FF9800"},
    "review":          {"name": "Review",           "bg": "#3a1a3a", "accent": "#9C27B0"},
    "r_and_r":         {"name": "R&R",              "bg": "#3a2a1a", "accent": "#F44336"},
    "accept":          {"name": "Accept",           "bg": "#1a3a3a", "accent": "#00BCD4"},
}

PRIORITY_COLORS = {"high": "#F44336", "medium": "#FF9800", "low": "#4CAF50"}

PRIORITY_ORDER = ("low", "medium", "high")
PRIORITY_COLUMN_CONFIG = {
    "low":    {"name": "Low",    "bg": "#1a3a2a", "accent": "#4CAF50"},
    "medium": {"name": "Medium", "bg": "#3a3a1a", "accent": "#FF9800"},
    "high":   {"name": "High",   "bg": "#3a1a1a", "accent": "#F44336"},
}

import sys
_APP_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
DATA_FILE = os.path.join(_APP_DIR, "data.json")

FONT_HEADING = ("Segoe UI", 14, "bold")
FONT_BODY = ("Segoe UI", 12)
FONT_SMALL = ("Segoe UI", 10)


# ─── Data Manager ─────────────────────────────────────────────────────────────

class DataManager:
    """Handles all JSON persistence for articles and todos."""

    def __init__(self):
        self.filepath = DATA_FILE
        self.data = self._load()

    def _default_data(self):
        return {"articles": {}, "todos": {}}

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if "articles" not in data:
                    data["articles"] = {}
                if "todos" not in data:
                    data["todos"] = {}
                return data
            except (json.JSONDecodeError, IOError):
                return self._default_data()
        return self._default_data()

    def save(self):
        tmp = self.filepath + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            os.replace(tmp, self.filepath)
        except IOError as e:
            messagebox.showerror("Save Error", f"Could not save data:\n{e}")

    # ── Articles ──

    def add_article(self, stage, title, authors="", journal="", notes=""):
        aid = uuid.uuid4().hex[:8]
        self.data["articles"][aid] = {
            "id": aid,
            "title": title,
            "authors": authors,
            "journal": journal,
            "notes": notes,
            "stage": stage,
            "date_added": str(date.today()),
        }
        self.save()
        return aid

    def update_article(self, aid, **kwargs):
        if aid in self.data["articles"]:
            self.data["articles"][aid].update(kwargs)
            self.save()

    def delete_article(self, aid):
        if aid in self.data["articles"]:
            del self.data["articles"][aid]
            self.save()

    def move_article(self, aid, new_stage):
        if aid in self.data["articles"]:
            self.data["articles"][aid]["stage"] = new_stage
            self.save()

    def get_articles_by_stage(self, stage):
        return [a for a in self.data["articles"].values() if a["stage"] == stage]

    # ── Todos ──

    def add_todo(self, text, priority="medium"):
        tid = uuid.uuid4().hex[:8]
        self.data["todos"][tid] = {
            "id": tid,
            "text": text,
            "priority": priority,
            "completed": False,
            "date_added": str(date.today()),
        }
        self.save()
        return tid

    def toggle_todo(self, tid):
        if tid in self.data["todos"]:
            self.data["todos"][tid]["completed"] = not self.data["todos"][tid]["completed"]
            self.save()

    def delete_todo(self, tid):
        if tid in self.data["todos"]:
            del self.data["todos"][tid]
            self.save()

    def get_todos_sorted(self):
        todos = list(self.data["todos"].values())
        priority_order = {"high": 0, "medium": 1, "low": 2}
        incomplete = sorted(
            [t for t in todos if not t["completed"]],
            key=lambda t: priority_order.get(t["priority"], 1),
        )
        completed = [t for t in todos if t["completed"]]
        return incomplete, completed


# ─── Article Dialog ───────────────────────────────────────────────────────────

class ArticleDialog(ctk.CTkToplevel):
    """Modal dialog for adding or editing an article."""

    def __init__(self, parent, callback, article=None):
        super().__init__(parent)
        self.callback = callback
        self.article = article
        self.editing = article is not None

        self.title("Edit Article" if self.editing else "Add New Article")
        self.geometry("460x440")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self.after(10, self._center_on_parent, parent)

    def _center_on_parent(self, parent):
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = self.winfo_width(), self.winfo_height()
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"+{x}+{y}")

    def _build_ui(self):
        pad = {"padx": 20, "pady": (8, 0)}

        ctk.CTkLabel(self, text="Title *", font=FONT_BODY).pack(anchor="w", **pad)
        self.title_entry = ctk.CTkEntry(self, font=FONT_BODY, width=400)
        self.title_entry.pack(padx=20, pady=(2, 0))

        ctk.CTkLabel(self, text="Authors", font=FONT_BODY).pack(anchor="w", **pad)
        self.authors_entry = ctk.CTkEntry(self, font=FONT_BODY, width=400)
        self.authors_entry.pack(padx=20, pady=(2, 0))

        ctk.CTkLabel(self, text="Journal / Target", font=FONT_BODY).pack(anchor="w", **pad)
        self.journal_entry = ctk.CTkEntry(self, font=FONT_BODY, width=400)
        self.journal_entry.pack(padx=20, pady=(2, 0))

        if self.editing:
            ctk.CTkLabel(self, text="Stage", font=FONT_BODY).pack(anchor="w", **pad)
            stage_names = [STAGE_CONFIG[s]["name"] for s in STAGES]
            current_name = STAGE_CONFIG[self.article["stage"]]["name"]
            self.stage_var = ctk.StringVar(value=current_name)
            ctk.CTkOptionMenu(
                self, values=stage_names, variable=self.stage_var,
                font=FONT_BODY, width=400
            ).pack(padx=20, pady=(2, 0))

        ctk.CTkLabel(self, text="Notes", font=FONT_BODY).pack(anchor="w", **pad)
        self.notes_text = ctk.CTkTextbox(self, font=FONT_BODY, width=400, height=80)
        self.notes_text.pack(padx=20, pady=(2, 0))

        if self.editing:
            self.title_entry.insert(0, self.article.get("title", ""))
            self.authors_entry.insert(0, self.article.get("authors", ""))
            self.journal_entry.insert(0, self.article.get("journal", ""))
            self.notes_text.insert("1.0", self.article.get("notes", ""))

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=20)
        ctk.CTkButton(btn_frame, text="Cancel", width=100, fg_color="gray40",
                       hover_color="gray30", command=self.destroy).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="Save", width=100,
                       command=self._on_save).pack(side="left", padx=8)

        self.title_entry.focus()
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self._on_save())

    def _on_save(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Missing Title", "Please enter a title.", parent=self)
            return
        data = {
            "title": title,
            "authors": self.authors_entry.get().strip(),
            "journal": self.journal_entry.get().strip(),
            "notes": self.notes_text.get("1.0", "end-1c").strip(),
        }
        if self.editing:
            display_name = self.stage_var.get()
            for key, cfg in STAGE_CONFIG.items():
                if cfg["name"] == display_name:
                    data["stage"] = key
                    break
        self.callback(data)
        self.destroy()


# ─── Article Card ─────────────────────────────────────────────────────────────

class ArticleCard(ctk.CTkFrame):
    """A single article card displayed within a Kanban column."""

    def __init__(self, parent, article, stage_index, on_move, on_edit, on_delete):
        cfg = STAGE_CONFIG[STAGES[stage_index]]
        super().__init__(
            parent, corner_radius=10, border_width=2,
            fg_color=cfg["bg"], border_color=cfg["accent"],
        )
        self.article = article

        # Title
        ctk.CTkLabel(
            self, text=article["title"], font=("Segoe UI", 12, "bold"),
            wraplength=180, justify="left", anchor="w",
        ).pack(fill="x", padx=10, pady=(10, 2))

        # Authors
        if article.get("authors"):
            ctk.CTkLabel(
                self, text=article["authors"], font=FONT_SMALL,
                text_color="gray60", wraplength=180, justify="left", anchor="w",
            ).pack(fill="x", padx=10, pady=0)

        # Journal
        if article.get("journal"):
            ctk.CTkLabel(
                self, text=article["journal"], font=FONT_SMALL,
                text_color="gray60", wraplength=180, justify="left", anchor="w",
            ).pack(fill="x", padx=10, pady=0)

        # Date
        ctk.CTkLabel(
            self, text=f"Added: {article['date_added']}", font=FONT_SMALL,
            text_color="gray50", anchor="w",
        ).pack(fill="x", padx=10, pady=(2, 0))

        # Notes preview
        if article.get("notes"):
            preview = article["notes"][:60] + ("..." if len(article["notes"]) > 60 else "")
            ctk.CTkLabel(
                self, text=preview, font=FONT_SMALL,
                text_color="gray55", wraplength=180, justify="left", anchor="w",
            ).pack(fill="x", padx=10, pady=(2, 0))

        # Button row
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=6, pady=(6, 8))

        btn_size = 28
        aid = article["id"]

        if stage_index > 0:
            ctk.CTkButton(
                btn_frame, text="\u25C0", width=btn_size, height=btn_size,
                font=("Segoe UI", 11), fg_color="gray30", hover_color="gray25",
                command=lambda: on_move(aid, -1),
            ).pack(side="left", padx=2)

        if stage_index < len(STAGES) - 1:
            ctk.CTkButton(
                btn_frame, text="\u25B6", width=btn_size, height=btn_size,
                font=("Segoe UI", 11), fg_color="gray30", hover_color="gray25",
                command=lambda: on_move(aid, 1),
            ).pack(side="left", padx=2)

        ctk.CTkButton(
            btn_frame, text="\u2716", width=btn_size, height=btn_size,
            font=("Segoe UI", 11), fg_color="#5a2020", hover_color="#7a3030",
            command=lambda: on_delete(aid),
        ).pack(side="right", padx=2)

        ctk.CTkButton(
            btn_frame, text="\u270E", width=btn_size, height=btn_size,
            font=("Segoe UI", 11), fg_color="gray30", hover_color="gray25",
            command=lambda: on_edit(aid),
        ).pack(side="right", padx=2)


# ─── Kanban Column ────────────────────────────────────────────────────────────

class KanbanColumn(ctk.CTkFrame):
    """A single stage column in the Kanban board."""

    def __init__(self, parent, stage_key, stage_index, on_add, on_move, on_edit, on_delete):
        cfg = STAGE_CONFIG[stage_key]
        super().__init__(parent, corner_radius=10, fg_color="#2b2b2b", border_width=1, border_color=cfg["accent"])
        self.stage_key = stage_key
        self.stage_index = stage_index

        # Header
        self.header_label = ctk.CTkLabel(
            self, text=cfg["name"], font=FONT_HEADING, text_color=cfg["accent"],
        )
        self.header_label.pack(padx=8, pady=(10, 2))

        self.count_label = ctk.CTkLabel(self, text="(0)", font=FONT_SMALL, text_color="gray50")
        self.count_label.pack(pady=(0, 4))

        # Scrollable card area
        self.card_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0,
        )
        self.card_frame.pack(fill="both", expand=True, padx=4, pady=0)

        # Add button
        ctk.CTkButton(
            self, text="+ Add", font=FONT_BODY, height=32,
            fg_color=cfg["accent"], hover_color=cfg["bg"],
            command=lambda: on_add(stage_key),
        ).pack(fill="x", padx=8, pady=8)

        self.on_move = on_move
        self.on_edit = on_edit
        self.on_delete = on_delete

    def set_cards(self, articles):
        for w in self.card_frame.winfo_children():
            w.destroy()

        self.count_label.configure(text=f"({len(articles)})")

        if not articles:
            ctk.CTkLabel(
                self.card_frame, text="No articles", font=FONT_SMALL, text_color="gray40",
            ).pack(pady=20)
            return

        for article in articles:
            card = ArticleCard(
                self.card_frame, article, self.stage_index,
                self.on_move, self.on_edit, self.on_delete,
            )
            card.pack(fill="x", padx=4, pady=4)


# ─── Kanban Tab ───────────────────────────────────────────────────────────────

class KanbanTab(ctk.CTkFrame):
    """The full Kanban board with all stage columns."""

    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.dm = data_manager
        self.columns = {}
        self._dialog = None

        for i, stage in enumerate(STAGES):
            col = KanbanColumn(
                self, stage, i,
                on_add=self._on_add,
                on_move=self._on_move,
                on_edit=self._on_edit,
                on_delete=self._on_delete,
            )
            col.grid(row=0, column=i, sticky="nsew", padx=4, pady=4)
            self.columns[stage] = col
            self.grid_columnconfigure(i, weight=1, uniform="col")

        self.grid_rowconfigure(0, weight=1)
        self.refresh()

    def refresh(self):
        for stage in STAGES:
            articles = self.dm.get_articles_by_stage(stage)
            self.columns[stage].set_cards(articles)

    def _on_add(self, stage):
        if self._dialog is not None and self._dialog.winfo_exists():
            self._dialog.focus()
            return
        self._dialog = ArticleDialog(
            self.winfo_toplevel(),
            callback=lambda data: self._save_new(stage, data),
        )

    def _save_new(self, stage, data):
        self.dm.add_article(stage, data["title"], data["authors"], data["journal"], data["notes"])
        self.refresh()

    def _on_edit(self, aid):
        article = self.dm.data["articles"].get(aid)
        if not article:
            return
        if self._dialog is not None and self._dialog.winfo_exists():
            self._dialog.focus()
            return
        self._dialog = ArticleDialog(
            self.winfo_toplevel(),
            callback=lambda data: self._save_edit(aid, data),
            article=article,
        )

    def _save_edit(self, aid, data):
        self.dm.update_article(aid, **data)
        self.refresh()

    def _on_delete(self, aid):
        article = self.dm.data["articles"].get(aid)
        if not article:
            return
        if messagebox.askyesno("Delete Article", f"Delete \"{article['title']}\"?"):
            self.dm.delete_article(aid)
            self.refresh()

    def _on_move(self, aid, direction):
        article = self.dm.data["articles"].get(aid)
        if not article:
            return
        idx = STAGES.index(article["stage"])
        new_idx = idx + direction
        if 0 <= new_idx < len(STAGES):
            self.dm.move_article(aid, STAGES[new_idx])
            self.refresh()

    def add_new_article(self):
        """Called by Ctrl+N shortcut."""
        self._on_add(STAGES[0])


# ─── Todo Item ────────────────────────────────────────────────────────────────

class TodoItem(ctk.CTkFrame):
    """A single to-do item card for a priority column."""

    def __init__(self, parent, todo, on_toggle, on_delete):
        priority = todo.get("priority", "medium")
        cfg = PRIORITY_COLUMN_CONFIG.get(priority, PRIORITY_COLUMN_CONFIG["medium"])
        super().__init__(
            parent, corner_radius=10, border_width=2,
            fg_color=cfg["bg"], border_color=cfg["accent"],
        )

        completed = todo["completed"]
        text_color = "gray45" if completed else "gray90"

        # Checkbox + task text
        self.check_var = ctk.BooleanVar(value=completed)
        cb = ctk.CTkCheckBox(
            self, text=todo["text"], variable=self.check_var,
            font=FONT_BODY, text_color=text_color,
            command=lambda: on_toggle(todo["id"]),
            checkbox_width=20, checkbox_height=20,
        )
        cb.pack(fill="x", padx=10, pady=(10, 4))

        # Date
        ctk.CTkLabel(
            self, text=todo.get("date_added", ""), font=FONT_SMALL,
            text_color="gray50", anchor="w",
        ).pack(fill="x", padx=10, pady=(0, 2))

        # Delete button
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=6, pady=(2, 8))
        ctk.CTkButton(
            btn_frame, text="\u2716", width=28, height=28,
            font=("Segoe UI", 11), fg_color="#5a2020", hover_color="#7a3030",
            command=lambda: on_delete(todo["id"]),
        ).pack(side="right", padx=2)


# ─── Todo Column ──────────────────────────────────────────────────────────────

class TodoColumn(ctk.CTkFrame):
    """A single priority column in the to-do board."""

    def __init__(self, parent, priority_key, on_toggle, on_delete):
        cfg = PRIORITY_COLUMN_CONFIG[priority_key]
        super().__init__(parent, corner_radius=10, fg_color="#2b2b2b", border_width=1, border_color=cfg["accent"])
        self.priority_key = priority_key

        # Header
        self.header_label = ctk.CTkLabel(
            self, text=cfg["name"], font=FONT_HEADING, text_color=cfg["accent"],
        )
        self.header_label.pack(padx=8, pady=(10, 2))

        self.count_label = ctk.CTkLabel(self, text="(0)", font=FONT_SMALL, text_color="gray50")
        self.count_label.pack(pady=(0, 4))

        # Scrollable card area
        self.card_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0,
        )
        self.card_frame.pack(fill="both", expand=True, padx=4, pady=0)

        self.on_toggle = on_toggle
        self.on_delete = on_delete

    def set_cards(self, todos):
        for w in self.card_frame.winfo_children():
            w.destroy()

        incomplete = [t for t in todos if not t["completed"]]
        completed = [t for t in todos if t["completed"]]
        total = len(incomplete)
        self.count_label.configure(text=f"({total})")

        if not incomplete and not completed:
            ctk.CTkLabel(
                self.card_frame, text="No tasks", font=FONT_SMALL, text_color="gray40",
            ).pack(pady=20)
            return

        for todo in incomplete:
            card = TodoItem(self.card_frame, todo, self.on_toggle, self.on_delete)
            card.pack(fill="x", padx=4, pady=4)

        if completed:
            ctk.CTkLabel(
                self.card_frame, text="--- Completed ---",
                font=FONT_SMALL, text_color="gray40",
            ).pack(pady=(12, 4))
            for todo in completed:
                card = TodoItem(self.card_frame, todo, self.on_toggle, self.on_delete)
                card.pack(fill="x", padx=4, pady=4)


# ─── Todo Tab ─────────────────────────────────────────────────────────────────

class TodoTab(ctk.CTkFrame):
    """The full to-do board with priority columns: Low | Medium | High."""

    def __init__(self, parent, data_manager):
        super().__init__(parent, fg_color="transparent")
        self.dm = data_manager

        # ── Top bar ──
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(16, 8))

        self.entry = ctk.CTkEntry(top, font=FONT_BODY, placeholder_text="Enter new task...")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self._on_add())

        self.priority_var = ctk.StringVar(value="Medium")
        ctk.CTkOptionMenu(
            top, values=["Low", "Medium", "High"],
            variable=self.priority_var, font=FONT_BODY, width=100,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            top, text="Add", font=FONT_BODY, width=80,
            command=self._on_add,
        ).pack(side="left")

        # ── Priority columns ──
        columns_frame = ctk.CTkFrame(self, fg_color="transparent")
        columns_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.columns = {}
        for i, priority in enumerate(PRIORITY_ORDER):
            col = TodoColumn(
                columns_frame, priority,
                on_toggle=self._on_toggle,
                on_delete=self._on_delete,
            )
            col.grid(row=0, column=i, sticky="nsew", padx=4, pady=4)
            self.columns[priority] = col
            columns_frame.grid_columnconfigure(i, weight=1, uniform="todocol")

        columns_frame.grid_rowconfigure(0, weight=1)
        self.refresh()

    def refresh(self):
        all_todos = list(self.dm.data["todos"].values())
        for priority in PRIORITY_ORDER:
            todos = [t for t in all_todos if t.get("priority", "medium") == priority]
            self.columns[priority].set_cards(todos)

    def _on_add(self):
        text = self.entry.get().strip()
        if not text:
            return
        priority = self.priority_var.get().lower()
        self.dm.add_todo(text, priority)
        self.entry.delete(0, "end")
        self.refresh()

    def _on_toggle(self, tid):
        self.dm.toggle_todo(tid)
        self.refresh()

    def _on_delete(self, tid):
        self.dm.delete_todo(tid)
        self.refresh()

    def add_new_todo(self):
        """Called by Ctrl+N shortcut."""
        self.entry.focus()


# ─── Main App ─────────────────────────────────────────────────────────────────

class App(ctk.CTk):
    """Root application window."""

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Academic Planner")
        self.geometry("1400x800")
        self.minsize(1000, 600)

        # Data
        self.dm = DataManager()

        # Tab view
        self.tabview = ctk.CTkTabview(self, corner_radius=10)
        self.tabview.pack(fill="both", expand=True, padx=12, pady=12)

        self.tabview.add("Article Tracker")
        self.tabview.add("To-Do List")

        # Tabs
        self.kanban = KanbanTab(self.tabview.tab("Article Tracker"), self.dm)
        self.kanban.pack(fill="both", expand=True)

        self.todo = TodoTab(self.tabview.tab("To-Do List"), self.dm)
        self.todo.pack(fill="both", expand=True)

        # Keyboard shortcuts
        self.bind("<Control-n>", self._on_ctrl_n)
        self.bind("<Escape>", lambda e: self.focus())

    def _on_ctrl_n(self, event=None):
        active = self.tabview.get()
        if active == "Article Tracker":
            self.kanban.add_new_article()
        else:
            self.todo.add_new_todo()


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()
