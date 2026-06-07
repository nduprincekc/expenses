#!/usr/bin/env python3
"""
ExpenseFlow GUI — Professional Expense Tracker
Built with tkinter (no extra dependencies)
"""

import json
import os
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

DATA_FILE = "expenses.json"

# ── Theme ─────────────────────────────────────────────────────
BG       = "#0f0f13"
SURFACE  = "#1a1a22"
SURFACE2 = "#22222e"
BORDER   = "#2e2e3e"
ACCENT   = "#f5a623"
GREEN    = "#4cde80"
RED      = "#ff5e5e"
BLUE     = "#5ea7f5"
PURPLE   = "#b45ef5"
TEXT     = "#f0f0f0"
MUTED    = "#6b6b80"

CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Health", "Entertainment", "Other"]

CAT_COLORS = {
    "Food":          "#f5a623",
    "Transport":     "#5ea7f5",
    "Shopping":      "#f55e8a",
    "Bills":         "#ff5e5e",
    "Health":        "#4cde80",
    "Entertainment": "#b45ef5",
    "Other":         "#6b6b80",
}

FONT_MAIN = ("Courier New", 11)
FONT_BOLD = ("Courier New", 11, "bold")
FONT_H1   = ("Courier New", 18, "bold")
FONT_SM   = ("Courier New", 9)
FONT_LG   = ("Courier New", 24, "bold")


# ── Storage ───────────────────────────────────────────────────
def load_expenses():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_expenses(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ── App ───────────────────────────────────────────────────────
class ExpenseFlowApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ExpenseFlow")
        self.root.geometry("740x800")
        self.root.minsize(600, 640)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        self.expenses   = load_expenses()
        self.filter_cat = "All"

        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Header ──
        hdr = tk.Frame(self.root, bg=BG)
        hdr.pack(fill="x", padx=28, pady=(24, 4))

        tk.Label(hdr, text="Expense", font=("Courier New", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")
        tk.Label(hdr, text="Flow", font=("Courier New", 20, "bold"),
                 bg=BG, fg=ACCENT).pack(side="left")

        self.date_lbl = tk.Label(hdr, text=datetime.now().strftime("%b %d, %Y"),
                                 font=FONT_SM, bg=BG, fg=MUTED)
        self.date_lbl.pack(side="right", anchor="s", pady=6)

        # ── Summary cards ──
        cards = tk.Frame(self.root, bg=BG)
        cards.pack(fill="x", padx=28, pady=(12, 18))

        self.total_lbl   = self._card(cards, "Total Spent",  "₦0.00",  ACCENT)
        self.highest_lbl = self._card(cards, "Highest",      "₦0.00",  RED)
        self.count_lbl   = self._card(cards, "Entries",      "0",       BLUE)
        self.avg_lbl     = self._card(cards, "Avg / Entry",  "₦0.00",  GREEN)

        # ── Input area ──
        inp = tk.Frame(self.root, bg=SURFACE, highlightthickness=1,
                       highlightbackground=BORDER)
        inp.pack(fill="x", padx=28, pady=(0, 14))

        row1 = tk.Frame(inp, bg=SURFACE)
        row1.pack(fill="x", padx=16, pady=(14, 6))

        # Description
        tk.Label(row1, text="Description", font=FONT_SM,
                 bg=SURFACE, fg=MUTED).pack(anchor="w")
        self.desc_entry = tk.Entry(row1, font=FONT_MAIN, bg=SURFACE2, fg=TEXT,
                                   insertbackground=ACCENT, relief="flat",
                                   highlightthickness=1, highlightbackground=BORDER)
        self.desc_entry.pack(fill="x", pady=(4, 0), ipady=8)
        self.desc_entry.bind("<Return>", lambda e: self.amount_entry.focus())

        row2 = tk.Frame(inp, bg=SURFACE)
        row2.pack(fill="x", padx=16, pady=(8, 14))

        # Amount
        amt_col = tk.Frame(row2, bg=SURFACE)
        amt_col.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(amt_col, text="Amount (₦)", font=FONT_SM,
                 bg=SURFACE, fg=MUTED).pack(anchor="w")
        self.amount_entry = tk.Entry(amt_col, font=FONT_MAIN, bg=SURFACE2, fg=TEXT,
                                     insertbackground=ACCENT, relief="flat",
                                     highlightthickness=1, highlightbackground=BORDER)
        self.amount_entry.pack(fill="x", pady=(4, 0), ipady=8)
        self.amount_entry.bind("<Return>", lambda e: self.add_expense())

        # Category
        cat_col = tk.Frame(row2, bg=SURFACE)
        cat_col.pack(side="left", padx=(0, 10))
        tk.Label(cat_col, text="Category", font=FONT_SM,
                 bg=SURFACE, fg=MUTED).pack(anchor="w")

        self.cat_var = tk.StringVar(value="Food")
        cat_menu = tk.OptionMenu(cat_col, self.cat_var, *CATEGORIES)
        cat_menu.config(font=FONT_SM, bg=SURFACE2, fg=TEXT, relief="flat",
                        highlightthickness=0, activebackground=SURFACE,
                        activeforeground=ACCENT, bd=0, padx=10, pady=8)
        cat_menu["menu"].config(bg=SURFACE2, fg=TEXT, font=FONT_SM,
                                activebackground=BORDER, activeforeground=ACCENT)
        cat_menu.pack(pady=(4, 0))

        # Add button
        add_btn = tk.Button(row2, text="+ Add", font=FONT_BOLD,
                            bg=ACCENT, fg=BG, relief="flat", bd=0,
                            padx=20, pady=10, cursor="hand2",
                            activebackground="#d48a10", activeforeground=BG,
                            command=self.add_expense)
        add_btn.pack(side="left", anchor="s", pady=(4, 0))

        # ── Filter bar ──
        fbar = tk.Frame(self.root, bg=BG)
        fbar.pack(fill="x", padx=28, pady=(0, 12))

        tk.Label(fbar, text="Filter:", font=FONT_SM,
                 bg=BG, fg=MUTED).pack(side="left", padx=(0, 8))

        self.filter_btns = {}
        for cat in ["All"] + CATEGORIES:
            btn = tk.Button(fbar, text=cat, font=FONT_SM,
                            bg=SURFACE, fg=MUTED, relief="flat", bd=0,
                            padx=10, pady=5, cursor="hand2",
                            activebackground=SURFACE2, activeforeground=ACCENT,
                            command=lambda c=cat: self.set_filter(c))
            btn.pack(side="left", padx=(0, 5))
            self.filter_btns[cat] = btn

        # ── Expense list ──
        list_outer = tk.Frame(self.root, bg=BG)
        list_outer.pack(fill="both", expand=True, padx=28)

        canvas = tk.Canvas(list_outer, bg=BG, highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(list_outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.exp_frame = tk.Frame(canvas, bg=BG)
        self.canvas_win = canvas.create_window((0, 0), window=self.exp_frame, anchor="nw")

        self.exp_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
            lambda e: canvas.itemconfig(self.canvas_win, width=e.width))
        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))
        self.canvas = canvas

        # ── Footer ──
        foot = tk.Frame(self.root, bg=BG)
        foot.pack(fill="x", padx=28, pady=(10, 20))

        tk.Button(foot, text="Clear all expenses", font=FONT_SM,
                  bg=SURFACE, fg=MUTED, relief="flat", bd=0,
                  padx=12, pady=6, cursor="hand2",
                  activebackground=SURFACE2, activeforeground=RED,
                  command=self.clear_all).pack(side="right")

    def _card(self, parent, label, value, color):
        frame = tk.Frame(parent, bg=SURFACE, highlightthickness=1,
                         highlightbackground=BORDER)
        frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(frame, text=label, font=FONT_SM,
                 bg=SURFACE, fg=MUTED).pack(anchor="w", padx=14, pady=(12, 0))
        val_lbl = tk.Label(frame, text=value, font=("Courier New", 15, "bold"),
                           bg=SURFACE, fg=color)
        val_lbl.pack(anchor="w", padx=14, pady=(2, 12))
        return val_lbl

    # ── Logic ─────────────────────────────────────────────────
    def add_expense(self):
        desc = self.desc_entry.get().strip()
        amt  = self.amount_entry.get().strip()
        cat  = self.cat_var.get()

        if not desc:
            self._flash(self.desc_entry); return
        try:
            amount = float(amt)
            if amount <= 0: raise ValueError
        except ValueError:
            self._flash(self.amount_entry); return

        self.expenses.insert(0, {
            "id":       int(datetime.now().timestamp() * 1000),
            "desc":     desc,
            "amount":   round(amount, 2),
            "category": cat,
            "date":     datetime.now().strftime("%b %d, %H:%M")
        })
        self.desc_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        save_expenses(self.expenses)
        self.refresh()
        self.toast(f"₦{amount:,.2f} added under {cat}")

    def delete_expense(self, eid):
        self.expenses = [e for e in self.expenses if e["id"] != eid]
        save_expenses(self.expenses)
        self.refresh()
        self.toast("Expense removed")

    def clear_all(self):
        if not self.expenses:
            self.toast("Nothing to clear"); return
        if messagebox.askyesno("Clear All", "Delete all expenses? This cannot be undone."):
            self.expenses = []
            save_expenses(self.expenses)
            self.refresh()
            self.toast("All expenses cleared")

    def set_filter(self, cat):
        self.filter_cat = cat
        self.refresh()

    def filtered(self):
        if self.filter_cat == "All":
            return self.expenses
        return [e for e in self.expenses if e["category"] == self.filter_cat]

    # ── Render ────────────────────────────────────────────────
    def refresh(self):
        total = sum(e["amount"] for e in self.expenses)
        count = len(self.expenses)
        high  = max((e["amount"] for e in self.expenses), default=0)
        avg   = total / count if count else 0

        self.total_lbl.config(text=f"₦{total:,.2f}")
        self.highest_lbl.config(text=f"₦{high:,.2f}")
        self.count_lbl.config(text=str(count))
        self.avg_lbl.config(text=f"₦{avg:,.2f}")

        # Filter buttons
        for cat, btn in self.filter_btns.items():
            if cat == self.filter_cat:
                color = CAT_COLORS.get(cat, ACCENT) if cat != "All" else ACCENT
                btn.config(fg=color, bg=SURFACE2)
            else:
                btn.config(fg=MUTED, bg=SURFACE)

        # Clear list
        for w in self.exp_frame.winfo_children():
            w.destroy()

        data = self.filtered()

        if not data:
            msg = "No expenses yet — add one above!" if self.filter_cat == "All" \
                  else f"No expenses under '{self.filter_cat}'."
            tk.Label(self.exp_frame, text=msg, font=FONT_SM,
                     bg=BG, fg=MUTED, pady=40).pack()
            return

        for exp in data:
            self._expense_row(exp)

    def _expense_row(self, exp):
        color = CAT_COLORS.get(exp["category"], MUTED)

        row = tk.Frame(self.exp_frame, bg=SURFACE, highlightthickness=1,
                       highlightbackground=BORDER)
        row.pack(fill="x", pady=(0, 8))

        inner = tk.Frame(row, bg=SURFACE)
        inner.pack(fill="x", padx=14, pady=12)

        # Category dot
        tk.Label(inner, text="●", font=FONT_SM, bg=SURFACE,
                 fg=color).pack(side="left", padx=(0, 10))

        # Info
        info = tk.Frame(inner, bg=SURFACE)
        info.pack(side="left", fill="x", expand=True)

        tk.Label(info, text=exp["desc"], font=FONT_BOLD,
                 bg=SURFACE, fg=TEXT, anchor="w").pack(fill="x")

        meta = tk.Frame(info, bg=SURFACE)
        meta.pack(fill="x")

        tk.Label(meta, text=exp["category"], font=FONT_SM,
                 bg=SURFACE, fg=color).pack(side="left")
        tk.Label(meta, text=f"  ·  {exp['date']}", font=FONT_SM,
                 bg=SURFACE, fg=MUTED).pack(side="left")

        # Amount + delete
        right = tk.Frame(inner, bg=SURFACE)
        right.pack(side="right")

        tk.Label(right, text=f"₦{exp['amount']:,.2f}",
                 font=("Courier New", 13, "bold"),
                 bg=SURFACE, fg=ACCENT).pack(side="left", padx=(0, 14))

        tk.Button(right, text="✕", font=FONT_SM,
                  bg=SURFACE, fg=MUTED, relief="flat", bd=0,
                  cursor="hand2",
                  activebackground=SURFACE, activeforeground=RED,
                  command=lambda eid=exp["id"]: self.delete_expense(eid)).pack(side="left")

        # Hover
        def on_enter(e, r=row, i=inner):
            r.config(highlightbackground=color)
        def on_leave(e, r=row):
            r.config(highlightbackground=BORDER)

        for w in [row, inner]:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)

    # ── Helpers ───────────────────────────────────────────────
    def _flash(self, widget):
        widget.config(highlightbackground=RED)
        self.root.after(600, lambda: widget.config(highlightbackground=BORDER))

    def toast(self, msg):
        if hasattr(self, "_toast") and self._toast.winfo_exists():
            self._toast.destroy()
        tw = tk.Toplevel(self.root)
        tw.overrideredirect(True)
        tw.attributes("-topmost", True)
        tw.configure(bg=SURFACE2)
        tk.Label(tw, text=f"  {msg}  ", font=FONT_SM,
                 bg=SURFACE2, fg=TEXT, pady=10).pack()
        self.root.update_idletasks()
        rx = self.root.winfo_x() + self.root.winfo_width() // 2
        ry = self.root.winfo_y() + self.root.winfo_height() - 60
        tw.geometry(f"+{rx - 100}+{ry}")
        self._toast = tw
        self.root.after(2200, tw.destroy)


# ── Entry point ───────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = ExpenseFlowApp(root)
    root.mainloop()