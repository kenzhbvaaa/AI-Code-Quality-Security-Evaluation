"""RunLog desktop client. The CLI and the GUI use the same storage API."""
import json
import sqlite3
import sys
import tkinter as tk
from contextlib import closing
from pathlib import Path
from tkinter import messagebox, ttk

from storage import read_all, save

INK, WHITE, MUTED, LINE, PAPER = "#151515", "#ffffff", "#616161", "#d9d9d9", "#f6f6f6"
BASE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
ASSETS = Path(__file__).resolve().parent


def font(size=14, bold=False):
    return ("Segoe UI" + (" Semibold" if bold else ""), -size)


def label(parent, text, size=14, bold=False, color=INK, **kw):
    return tk.Label(parent, text=text, fg=color, bg=parent["bg"], font=font(size, bold),
                    bd=0, padx=0, pady=0, anchor="w", **kw)


def button(parent, text, command, primary=False):
    bg, fg = (INK, WHITE) if primary else (PAPER, INK)
    hover = "#363636" if primary else "#e7e7e7"
    b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg, bd=0, relief="flat",
                  activebackground=hover, activeforeground=fg, font=font(14, True),
                  cursor="hand2", padx=12, pady=5, highlightthickness=0)
    b.bind("<Enter>", lambda _: b.configure(bg=hover))
    b.bind("<Leave>", lambda _: b.configure(bg=bg))
    return b


def split(parent):
    tk.Frame(parent, bg=LINE, height=1).pack(fill="x")


def parse_fields(values):
    data = values.copy()
    for key in ("passed", "total", "seconds", "temperature"):
        value = data[key].strip()
        if not value:
            raise ValueError(f"Enter a value for {key.title()}.")
        try:
            data[key] = int(value) if key in ("passed", "total") else float(value.replace(",", "."))
        except ValueError:
            kind = "a whole number" if key in ("passed", "total") else "a number"
            raise ValueError(f"Enter {kind} for {key.title()}.") from None
    return data


class Journal:
    def __init__(self, root, db):
        self.root, self.db = root, db
        self.fields, self.tabs = {}, {}
        root.title("RunLog  /  Experiment journal")
        root.configure(bg=WHITE)
        root.geometry(f"{min(1100, root.winfo_screenwidth()-36)}x{min(728, root.winfo_screenheight()-88)}")
        root.minsize(860, 600)
        self.logo = tk.PhotoImage(file=str(ASSETS / "mark.png"))
        root.iconphoto(True, self.logo)
        top = tk.Frame(root, bg=WHITE, padx=26, pady=13)
        top.pack(fill="x")
        tk.Label(top, image=self.logo, bg=WHITE, bd=0).pack(side="left")
        label(top, "RunLog", 23, True).pack(side="left", padx=(9, 18))
        label(top, "/    Experiment journal", 14, color=MUTED).pack(side="left")
        label(top, "●   Local storage", 13, True).pack(side="right")
        split(root)
        body = tk.Frame(root, bg=LINE)
        body.pack(fill="both", expand=True)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=43, uniform="pane")
        body.grid_columnconfigure(1, weight=57, uniform="pane")
        left = tk.Frame(body, bg=WHITE, padx=26, pady=20)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 1))
        right = tk.Frame(body, bg="#fafafa", padx=26, pady=20)
        right.grid(row=0, column=1, sticky="nsew")
        self.form(left)
        self.history(right)
        self.reset()
        self.refresh()
        root.bind("<Control-Return>", lambda _: self.submit())

    def form(self, panel):
        header = tk.Frame(panel, bg=WHITE)
        header.pack(fill="x", pady=(0, 12))
        label(header, "New run", 23, True).pack(side="left")
        self.example_button = button(header, "Load example", self.example)
        self.example_button.pack(side="right")
        label(panel, "Context", 13, True).pack(fill="x", pady=(0, 5))
        group = tk.Frame(panel, bg=WHITE)
        group.pack(fill="x")
        for code, title in (("A", "A   Minimal"), ("B", "B   Extended")):
            b = tk.Button(group, text=title, bd=0, relief="flat", pady=6, cursor="hand2",
                          font=font(14, True), command=lambda c=code: self.select(c),
                          activebackground="#353535", activeforeground=WHITE)
            b.pack(side="left", fill="x", expand=True, padx=(0, 3) if code=="A" else (3, 0))
            self.tabs[code] = b
        config = tk.Frame(panel, bg=WHITE)
        config.pack(fill="x")
        self.field(config, "model", "Model", 0, 2)
        self.field(config, "temperature", "Temperature", 1)
        self.field(panel, "prompt", "Prompt")
        self.field(panel, "response", "Response")
        numbers = tk.Frame(panel, bg=WHITE)
        numbers.pack(fill="x")
        for i, name in enumerate(("passed", "total", "seconds")):
            self.field(numbers, name, name.title(), i)
        self.status = label(panel, "", 13, True)
        self.status.pack(fill="x", pady=7)
        self.save_button = button(panel, "Save run", self.submit, True)
        self.save_button.configure(pady=9)
        self.save_button.pack(fill="x")

    def field(self, parent, key, title, col=None, weight=1):
        block = tk.Frame(parent, bg=WHITE)
        if col is None:
            block.pack(fill="both", expand=True, pady=(11, 0))
        else:
            parent.columnconfigure(col, weight=weight, uniform="field")
            block.grid(row=0, column=col, sticky="ew", padx=(10 if col else 0, 0), pady=(11, 0))
        label(block, title, 13, True).pack(fill="x", pady=(0, 4))
        border = tk.Frame(block, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        border.pack(fill="both", expand=True)
        opts = dict(font=font(), width=1, relief="flat", bd=0, bg=WHITE, fg=INK,
                    selectbackground=INK, selectforeground=WHITE, insertbackground=INK)
        if col is None:
            widget = tk.Text(border, height=2, wrap="word", undo=True, **opts)
            widget.bind("<Tab>", lambda e: (e.widget.tk_focusNext().focus_set(), "break")[1])
        else:
            widget = tk.Entry(border, **opts)
        widget.pack(fill="both", expand=True, padx=9, pady=6)
        widget.bind("<FocusIn>", lambda _: border.config(highlightbackground=INK))
        widget.bind("<FocusOut>", lambda _: border.config(highlightbackground=LINE))
        self.fields[key] = widget

    def select(self, code):
        self.context = code
        for c, b in self.tabs.items():
            b.config(bg=INK if c == code else PAPER, fg=WHITE if c == code else INK)

    def populate(self, data):
        self.select(data.get("context", "A"))
        for k, w in self.fields.items():
            start = "1.0" if isinstance(w, tk.Text) else 0
            w.delete(start, "end")
            w.insert(start, str(data.get(k, "")))
            if isinstance(w, tk.Text):
                w.edit_reset()
                w.yview_moveto(0)

    def values(self):
        return {k: w.get("1.0", "end-1c") if isinstance(w, tk.Text) else w.get()
                for k, w in self.fields.items()}

    def reset(self):
        self.populate({"temperature": "0.2"})
        self.status.config(text="")

    def confirm_replacement(self):
        modal = tk.Toplevel(self.root, bg=WHITE, padx=20, pady=20)
        modal.transient(self.root)
        modal.title("Load example")
        modal.resizable(False, False)
        label(modal, "Replace your unsaved form with sample data?", 15, True).pack(pady=(0,18))
        accepted = tk.BooleanVar(value=False)
        def replace():
            accepted.set(True)
            modal.destroy()
        button(modal, "Replace", replace, True).pack(side="right")
        button(modal, "Cancel", modal.destroy).pack(side="right", padx=8)
        modal.bind("<Escape>", lambda _: modal.destroy())
        modal.geometry(f"+{self.root.winfo_rootx()+60}+{self.root.winfo_rooty()+110}")
        modal.grab_set()
        self.root.wait_window(modal)
        return accepted.get()

    def example(self):
        if self.context != "A" or any(v != ("0.2" if k == "temperature" else "") for k, v in self.values().items()):
            if not self.confirm_replacement():
                return
        self.populate(json.loads((ASSETS / "example.json").read_text(encoding="utf-8-sig")))
        self.status.config(text="Example loaded. Select Save run to keep it.")

    def submit(self):
        try:
            number = save(self.db, parse_fields(dict(self.values(), context=self.context)))
        except ValueError as error:
            self.status.config(text=str(error))
            return
        except sqlite3.Error as error:
            messagebox.showerror("Could not save run", str(error))
            return
        self.reset()
        self.status.config(text=f"Run #{number} saved.")
        self.refresh()

    def history(self, panel):
        header = tk.Frame(panel, bg=panel["bg"])
        header.pack(fill="x", pady=(0, 14))
        label(header, "Saved runs", 23, True).pack(side="left")
        self.count = label(header, "", 14, color=MUTED)
        self.count.pack(side="right")
        self.blank = tk.Frame(panel, bg=panel["bg"])
        empty = tk.Frame(self.blank, bg=panel["bg"])
        empty.place(relx=.5, rely=.46, anchor="center")
        art = tk.Canvas(empty, width=108, height=90, bg=panel["bg"], highlightthickness=0)
        art.pack()
        for y in (37, 24, 11):
            art.create_polygon(11, y+20, 54, y, 97, y+20, 54, y+40, fill=WHITE, outline=INK, width=2)
        art.create_polygon(30, 31, 54, 20, 78, 31, 54, 42, fill=INK)
        label(empty, "No runs yet", 20, True).pack(pady=(8, 4))
        label(empty, "Fill in the form or choose Load example.", color=MUTED).pack()
        label(empty, "Select Save run to see it here.", color=MUTED).pack()
        self.results = tk.Frame(panel, bg=panel["bg"])
        area = tk.Frame(self.results, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        area.pack(fill="both", expand=True)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=font(), rowheight=35, background=WHITE, foreground=INK,
                        fieldbackground=WHITE, borderwidth=0)
        style.configure("Treeview.Heading", font=font(13, True), background="#efefef",
                        foreground=INK, relief="flat", padding=(3, 7))
        style.map("Treeview", background=[("selected", INK)], foreground=[("selected", WHITE)])
        style.map("Treeview.Heading", background=[("active", "#efefef")])
        cols = ("ID", "Model", "Context", "Passed", "Time")
        self.table = ttk.Treeview(area, columns=cols, show="headings", selectmode="browse", height=2)
        for col, width in zip(cols, (43, 100, 78, 80, 70)):
            self.table.heading(col, text=col, anchor="w" if col=="Model" else "center")
            self.table.column(col, width=width, minwidth=36, stretch=col=="Model",
                              anchor="w" if col=="Model" else "center")
        scroll = ttk.Scrollbar(area, command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.details)
        self.caption = label(self.results, "Run details", 18, True)
        self.caption.pack(fill="x", pady=(18, 9))
        detail = tk.Frame(self.results, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        detail.pack(fill="both", expand=True)
        self.notes = tk.Text(detail, wrap="word", width=1, height=8, bg=WHITE, fg=INK, padx=14,
                             pady=12, font=font(), relief="flat", selectbackground=INK, selectforeground=WHITE)
        self.notes.tag_configure("key", font=font(13, True), foreground=MUTED, spacing3=3)
        self.notes.tag_configure("code", font=("Consolas", -14))
        bar = ttk.Scrollbar(detail, command=self.notes.yview)
        self.notes.config(yscrollcommand=bar.set, state="disabled")
        bar.pack(side="right", fill="y")
        self.notes.pack(fill="both", expand=True)

    def refresh(self):
        self.rows = {str(r["id"]): r for r in reversed(read_all(self.db))}
        n = len(self.rows)
        self.count.config(text=f"{n} run" + ("" if n == 1 else "s"))
        if not n:
            self.blank.pack(fill="both", expand=True)
            return
        self.blank.pack_forget()
        self.results.pack(fill="both", expand=True)
        self.table.delete(*self.table.get_children())
        for key, r in self.rows.items():
            self.table.insert("", "end", iid=key, values=(key, r["model"], r["context"],
                              f"{r['passed']} / {r['total']}", f"{r['seconds']} s"))
        newest = next(iter(self.rows))
        self.table.selection_set(newest)
        self.table.see(newest)

    def details(self, event=None):
        selected = self.table.selection()
        if not selected:
            return
        r = self.rows[selected[0]]
        self.caption.config(text=f"Run #{r['id']}")
        self.notes.configure(state="normal")
        self.notes.delete("1.0", "end")
        context = "A · Minimal" if r["context"] == "A" else "B · Extended"
        self.notes.insert("end", f"{r['model']}    /    {context}    /    Temperature {r['temperature']}\n", "key")
        self.notes.insert("end", f"{r['passed']} of {r['total']} tests passed    /    {r['seconds']} s\n\n")
        for title, content in (("Prompt", r["prompt"]), ("Response", r["response"])):
            self.notes.insert("end", title + "\n", "key")
            self.notes.insert("end", content + "\n\n", "code" if title == "Response" else ())
        self.notes.configure(state="disabled")
        self.notes.yview_moveto(0)


def main():
    root = tk.Tk()
    try:
        with closing(sqlite3.connect(BASE / "runs.sqlite")) as db:
            Journal(root, db)
            root.mainloop()
    except (sqlite3.Error, OSError, ValueError) as error:
        messagebox.showerror("RunLog", f"Open RunLog in a writable folder.\n\n{error}", parent=root)
        root.destroy()


if __name__ == "__main__":
    main()
