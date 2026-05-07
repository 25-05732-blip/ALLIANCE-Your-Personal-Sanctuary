import tkinter as tk
from tkinter import ttk, messagebox, PhotoImage
import datetime
import json
import os


# ── Path to the save file (same folder as this script) ──────────────
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alliance_data.json")


class AllianceApp:
    def __init__(self, master):
        self.master = master
        master.iconbitmap("logo.ico")
        master.title(" ALLIANCE Your Personal Sanctuary")
        master.geometry("980x740")
        master.resizable(True, True)
        
        self.colors = {                         #pastel palette
            "primary_bg":   "#FDF6F0",
            "secondary_bg": "#FFFFFF",
            "card_bg":      "#FFF0F5",
            "accent_rose":  "#E8829A",
            "accent_soft":  "#F4B8C8",
            "accent_lilac": "#C9A7D4",
            "accent_mint":  "#A8D8B9",
            "accent_peach": "#FFCBA4",
            "accent_gold":  "#F5C6A0",
            "text_dark":    "#5C3D4E",
            "text_mid":     "#9B6B7E",
            "text_light":   "#FFFFFF",
            "border":       "#F2C4D0",
            "header_bg":    "#E8829A",
            "tab_active":   "#E8829A",
            "tab_inactive": "#F4B8C8",
            "btn_hover":    "#D4607A",
            "shadow":       "#F7DCE5",
            "danger":       "#E07070",
            "done_green":   "#7EC8A0",
        }

        master.configure(bg=self.colors["primary_bg"])

                                     #datas
        self.journal_entries = []
        self.tasks           = []
        self.habits          = {}   # {name: [bool * 7]}  — 7-day tracker
        self.goals           = []   # {title, desc, progress(0-100), linked_habit}
        self.reflections     = []   # {date, answers: [str*4]}
        self.reminders       = []   # {title, date_str, time_str, repeat}
        self.events          = []   # FIX: initialise BEFORE _load_data so schedule saves/loads correctly

                           
        self._load_data()      #load data from json if exists

        self._build_styles()
        self._build_ui()
        self._tick_reminders()   # start reminder polling
        
        master.protocol("WM_DELETE_WINDOW", self._on_close)    #save on close

                              #json load/save methods
    def _load_data(self):
        """Load all data from alliance_data.json if it exists."""
        if not os.path.exists(DATA_FILE):
            return  # First run — nothing to load
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.journal_entries = data.get("journal_entries", [])
            self.tasks           = data.get("tasks", [])
            self.habits          = data.get("habits", {})
            self.goals           = data.get("goals", [])
            self.reflections     = data.get("reflections", [])
            self.reminders       = data.get("reminders", [])
            self.events          = data.get("events", [])   # FIX: load events from JSON
        except (json.JSONDecodeError, OSError):
            # Corrupted or unreadable file — start fresh silently
            pass

    def _save_data(self):
        """Save all data to alliance_data.json."""
        data = {
            "journal_entries": self.journal_entries,
            "tasks":           self.tasks,
            "habits":          self.habits,
            "goals":           self.goals,
            "reflections":     self.reflections,
            "reminders":       self.reminders,
            "events":          self.events,   # FIX: include events in save
        }
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except OSError as e:
            messagebox.showerror("Save Error",
                f"Couldn't save data:\n{e}\n\nCheck that the folder is writable.")

    def _on_close(self):
        """Save before exiting."""
        self._save_data()
        self.master.destroy()

    def _build_styles(self):             #styles for ttk widgets
        s = ttk.Style()
        s.theme_use("clam")

        s.configure("TNotebook",
                    background=self.colors["primary_bg"], borderwidth=0,
                    tabmargins=[4, 6, 0, 0])
        s.configure("TNotebook.Tab",
                    background=self.colors["tab_inactive"],
                    foreground=self.colors["text_dark"],
                    font=("Georgia", 10, "bold"), padding=[13, 6], borderwidth=0)
        s.map("TNotebook.Tab",
              background=[("selected", self.colors["tab_active"])],
              foreground=[("selected", self.colors["text_light"])])

        s.configure("TFrame",     background=self.colors["secondary_bg"])
        s.configure("Card.TFrame",background=self.colors["card_bg"])
        s.configure("Bg.TFrame",  background=self.colors["primary_bg"])

        s.configure("TButton",
                    background=self.colors["accent_rose"],
                    foreground=self.colors["text_light"],
                    font=("Georgia", 10, "bold"),
                    padding=[12, 6], borderwidth=0, relief="flat")
        s.map("TButton", background=[("active", self.colors["btn_hover"]),
                                     ("pressed", self.colors["btn_hover"])])

        for name, bg, fg, hover in [
            ("Mint",   self.colors["accent_mint"],  self.colors["text_dark"], "#82C49A"),
            ("Lilac",  self.colors["accent_lilac"], self.colors["text_light"],"#B08FC0"),
            ("Peach",  self.colors["accent_peach"], self.colors["text_dark"], "#FFAB7A"),
            ("Gold",   self.colors["accent_gold"],  self.colors["text_dark"], "#E0A870"),
            ("Danger", self.colors["danger"],        self.colors["text_light"],"#C05050"),
        ]:
            s.configure(f"{name}.TButton",
                        background=bg, foreground=fg,
                        font=("Georgia", 9, "bold"), padding=[10, 5])
            s.map(f"{name}.TButton", background=[("active", hover)])

        s.configure("TLabel",
                    background=self.colors["secondary_bg"],
                    foreground=self.colors["text_dark"], font=("Georgia", 10))
        s.configure("TProgressbar",
                    troughcolor=self.colors["card_bg"],
                    background=self.colors["accent_rose"],
                    thickness=14)
        s.configure("TCombobox", font=("Georgia", 10))


    def _build_ui(self):                   #main UI layout
        tk.Frame(self.master, bg=self.colors["accent_soft"], height=4).pack(fill="x")

        hdr = tk.Frame(self.master, bg=self.colors["header_bg"], pady=13)
        hdr.pack(fill="x")
        tk.Label(hdr, text="ALLIANCE:  Your Personal Sanctuary",
                 font=("Georgia", 20, "bold italic"),
                 bg=self.colors["header_bg"], fg=self.colors["text_light"]).pack()
        tk.Label(hdr, text="✧･ﾟ: *✧･ﾟ:*  A cozy space to nurture your mind, heart, and soul.  ✧･ﾟ: *✧･ﾟ:*",
                 font=("Georgia", 9, "italic"),
                 bg=self.colors["header_bg"], fg="#FFE4EE").pack()

        tk.Frame(self.master, bg=self.colors["accent_gold"], height=3).pack(fill="x")

        # ── FIX: Build reminder bar BEFORE the notebook so it anchors to bottom ──
        # Pack the bottom bar first using side="bottom" so it's always visible
        self.rem_bar = tk.Frame(self.master, bg=self.colors["shadow"], pady=6)
        self.rem_bar.pack(side="bottom", fill="x", padx=18, pady=(0, 8))

        self.rem_label = tk.Label(self.rem_bar,
                                  text="✿  No upcoming reminders ~",
                                  bg=self.colors["shadow"], fg=self.colors["text_mid"],
                                  font=("Georgia", 9, "italic"))
        self.rem_label.pack(side="left", padx=10)

        ttk.Button(self.rem_bar, text="Manage Reminders ✦",
                   command=self.manage_reminders).pack(side="right", padx=10)

        tk.Frame(self.master, bg=self.colors["accent_soft"], height=4).pack(side="bottom", fill="x")

        # ── Main notebook fills the remaining space ──
        main = ttk.Frame(self.master, style="Bg.TFrame")
        main.pack(fill="both", expand=True, padx=18, pady=12)

        self.notebook = ttk.Notebook(main)
        self.notebook.pack(fill="both", expand=True)

        for label, builder in [
            ("✦ Journal",    self._build_journal_tab),
            ("✓ Tasks",      self._build_tasks_tab),
            ("◷ Schedule",   self._build_schedule_tab),
            ("♡ Habits",     self._build_habits_tab),
            ("★ Goals",      self._build_goals_tab),
            ("✿ Reflection", self._build_reflection_tab),
        ]:
            frm = ttk.Frame(self.notebook, style="TFrame")
            self.notebook.add(frm, text=label)
            builder(frm)


    def _build_journal_tab(self, parent):       #JOURNAL TAB
        self._tab_header(parent, "✦ Journal Entries", self.colors["accent_rose"])
        ttk.Button(parent, text="+ New Entry ✦",
                   command=self.open_add_journal_dialog).pack(pady=8)
        

        sf = tk.Frame(parent, bg=self.colors["secondary_bg"])
        sf.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        sb = tk.Scrollbar(sf); sb.pack(side="right", fill="y")
        self.journal_text = tk.Text(sf, font=("Georgia", 10),
                                    bg=self.colors["card_bg"], fg=self.colors["text_dark"],
                                    relief="flat", borderwidth=0, padx=14, pady=10,
                                    wrap="word", state="disabled",
                                    yscrollcommand=sb.set, cursor="arrow")
        self.journal_text.pack(fill="both", expand=True)
        sb.config(command=self.journal_text.yview)
        self._update_journal_display()

    def _update_journal_display(self):
        self.journal_text.config(state="normal")
        self.journal_text.delete("1.0", tk.END)
        if not self.journal_entries:
            self.journal_text.insert(tk.END, "\n  ✿  No entries yet — write your first one! ✦\n")
        else:
            for i, e in enumerate(self.journal_entries, 1):
                self.journal_text.insert(tk.END,
                    f"  ✿  Entry {i}  ·  {e['date']}\n"
                    + (f"  「{e['title']}」\n" if e['title'] else "")
                    + f"\n  {e['content']}\n  {'─'*55}\n\n")
        self.journal_text.config(state="disabled")

    def open_add_journal_dialog(self):
        dlg = self._make_dialog("✿ New Journal Entry", "500x420")
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)
        self._dlg_label(frm, "Title (optional) ✿")
        tv = tk.StringVar()
        self._styled_entry(frm, tv).pack(fill="x", pady=(0, 12))
        self._dlg_label(frm, "Your thoughts ✦")
        cb = tk.Text(frm, height=10, font=("Georgia", 10),
                     bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                     insertbackground=self.colors["accent_rose"],
                     relief="flat", borderwidth=0, padx=10, pady=8, wrap="word")
        cb.pack(fill="both", expand=True, pady=(0, 12))

        def save():
            content = cb.get("1.0", tk.END).strip()
            if content:
                self.journal_entries.append({
                    "date": datetime.datetime.now().strftime("%b %d, %Y  %H:%M"),
                    "title": tv.get().strip(), "content": content})
                self._update_journal_display()
                self._save_data()
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Please write something first ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)
        dlg.wait_window(dlg)


    def _build_tasks_tab(self, parent):           #TASKS TAB
        self._tab_header(parent, "✓ Task Management", self.colors["accent_lilac"])
        ttk.Button(parent, text="+ Add Task ✦", style="Lilac.TButton",
                   command=self._add_task_dialog).pack(pady=8)
        self.tasks_frame_inner = tk.Frame(parent, bg=self.colors["card_bg"])
        self.tasks_frame_inner.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self._refresh_tasks()

    def _add_task_dialog(self):
        dlg = self._make_dialog("✓ New Task", "420x300")
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)
        self._dlg_label(frm, "Task name ✿")
        tv = tk.StringVar(); self._styled_entry(frm, tv).pack(fill="x", pady=(0, 10))
        self._dlg_label(frm, "Priority")
        pv = tk.StringVar(value="Medium ♡")
        ttk.Combobox(frm, textvariable=pv,
                     values=["High ✦", "Medium ♡", "Low ✿"],
                     state="readonly", font=("Georgia", 10)).pack(fill="x", pady=(0, 10))
        self._dlg_label(frm, "Due date (optional)")
        dv = tk.StringVar(); self._styled_entry(frm, dv).pack(fill="x", pady=(0, 12))

        def save():
            name = tv.get().strip()
            if name:
                self.tasks.append({"name": name, "priority": pv.get(),
                                   "due": dv.get(), "done": False})
                self._refresh_tasks()
                self._save_data()
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Task name can't be empty ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)

    def _refresh_tasks(self):
        for w in self.tasks_frame_inner.winfo_children():
            w.destroy()
        if not self.tasks:
            tk.Label(self.tasks_frame_inner,
                     text="\n  ✓  No tasks yet — add one to get started! ✿\n",
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 10, "italic")).pack(pady=20)
            return
        for i, t in enumerate(self.tasks):
            row = tk.Frame(self.tasks_frame_inner,
                           bg=self.colors["done_green"] if t["done"] else self.colors["secondary_bg"],
                           pady=6, padx=12, relief="flat")
            row.pack(fill="x", padx=10, pady=3)
            name_txt = ("✓  " if t["done"] else "○  ") + t["name"]
            tk.Label(row, text=name_txt,
                     bg=row["bg"], fg=self.colors["text_light"] if t["done"] else self.colors["text_dark"],
                     font=("Georgia", 10, "bold" if not t["done"] else "italic")).pack(side="left")
            tk.Label(row, text=f"{t['priority']}  {'· due ' + t['due'] if t['due'] else ''}",
                     bg=row["bg"], fg=self.colors["text_light"] if t["done"] else self.colors["text_mid"],
                     font=("Georgia", 9, "italic")).pack(side="right", padx=(0, 8))

            def toggle(idx=i):
                self.tasks[idx]["done"] = not self.tasks[idx]["done"]
                self._refresh_tasks()
                self._save_data()

            def delete(idx=i):
                self.tasks.pop(idx)
                self._refresh_tasks()
                self._save_data()

            tk.Button(row, text="✓", font=("Georgia", 8, "bold"),
                      bg=self.colors["accent_mint"], fg=self.colors["text_dark"],
                      relief="flat", padx=4, command=toggle).pack(side="right", padx=2)
            tk.Button(row, text="✕", font=("Georgia", 8, "bold"),
                      bg=self.colors["danger"], fg=self.colors["text_light"],
                      relief="flat", padx=4, command=delete).pack(side="right", padx=2)

    
    def _build_schedule_tab(self, parent):             #SCHEDULE & EVENTS TAB
        self._tab_header(parent, "◷ Schedule & Events", self.colors["accent_peach"])

        top = tk.Frame(parent, bg=self.colors["secondary_bg"])
        top.pack(fill="x", padx=16, pady=8)
        ttk.Button(top, text="+ Add Event ✦", style="Peach.TButton",
                   command=self._add_event_dialog).pack(side="left")
        tk.Label(top, text="Your upcoming events ✿",
                 bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                 font=("Georgia", 9, "italic")).pack(side="left", padx=14)

        # FIX: self.events is already initialised in __init__ and loaded by _load_data
        # No need for a hasattr check anymore — it's always available

        self.schedule_frame_inner = tk.Frame(parent, bg=self.colors["card_bg"])
        self.schedule_frame_inner.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self._refresh_schedule()

    def _add_event_dialog(self):
        dlg = self._make_dialog("◷ New Event", "460x380")
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)

        self._dlg_label(frm, "Event title ✿")
        tv = tk.StringVar(); self._styled_entry(frm, tv).pack(fill="x", pady=(0, 10))

        row2 = tk.Frame(frm, bg=self.colors["card_bg"]); row2.pack(fill="x", pady=(0, 10))
        lf = tk.Frame(row2, bg=self.colors["card_bg"]); lf.pack(side="left", fill="x", expand=True, padx=(0, 8))
        rf = tk.Frame(row2, bg=self.colors["card_bg"]); rf.pack(side="left", fill="x", expand=True)
        self._dlg_label(lf, "Date (e.g. Jun 10, 2025)")
        dv = tk.StringVar(); self._styled_entry(lf, dv).pack(fill="x")
        self._dlg_label(rf, "Time (e.g. 3:00 PM)")
        timev = tk.StringVar(); self._styled_entry(rf, timev).pack(fill="x")

        self._dlg_label(frm, "Category")
        catv = tk.StringVar(value="Personal ✿")
        ttk.Combobox(frm, textvariable=catv,
                     values=["Personal ✿", "Work ✦", "Health ♡", "Social ✿", "Other ◷"],
                     state="readonly", font=("Georgia", 10)).pack(fill="x", pady=(0, 10))

        self._dlg_label(frm, "Note (optional)")
        nv = tk.StringVar(); self._styled_entry(frm, nv).pack(fill="x", pady=(0, 12))

        def save():
            title = tv.get().strip()
            if title:
                self.events.append({"title": title, "date": dv.get().strip(),
                                    "time": timev.get().strip(),
                                    "category": catv.get(), "note": nv.get().strip()})
                self._refresh_schedule()
                self._save_data()
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Event title can't be empty ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)

    def _refresh_schedule(self):
        for w in self.schedule_frame_inner.winfo_children():
            w.destroy()
        if not self.events:
            tk.Label(self.schedule_frame_inner,
                     text="\n  ◷  No events yet — plan something fun! ✿\n",
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 10, "italic")).pack(pady=20)
            return

        cat_colors = {
            "Personal ✿": self.colors["accent_rose"],
            "Work ✦":     self.colors["accent_lilac"],
            "Health ♡":   self.colors["accent_mint"],
            "Social ✿":  self.colors["accent_peach"],
            "Other ◷":    self.colors["accent_gold"],
        }

        for i, ev in enumerate(self.events):
            dot_color = cat_colors.get(ev["category"], self.colors["accent_rose"])
            card = tk.Frame(self.schedule_frame_inner, bg=self.colors["secondary_bg"],
                            pady=8, padx=14, relief="flat")
            card.pack(fill="x", padx=10, pady=4)

            tk.Frame(card, bg=dot_color, width=5).pack(side="left", fill="y", padx=(0, 10))

            info = tk.Frame(card, bg=self.colors["secondary_bg"])
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=ev["title"],
                     bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                     font=("Georgia", 11, "bold")).pack(anchor="w")
            detail = f"{ev['date']}  {ev['time']}  ·  {ev['category']}"
            if ev["note"]: detail += f"  —  {ev['note']}"
            tk.Label(info, text=detail,
                     bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 9, "italic")).pack(anchor="w")

            def delete_event(idx=i):
                self.events.pop(idx)
                self._refresh_schedule()
                self._save_data()

            tk.Button(card, text="✕", font=("Georgia", 8),
                      bg=self.colors["danger"], fg="white", relief="flat", padx=4,
                      command=delete_event).pack(side="right")

  
    def _build_habits_tab(self, parent):            #HABITS TAB
        self._tab_header(parent, "♡ Habit Tracking", self.colors["accent_mint"])

        top = tk.Frame(parent, bg=self.colors["secondary_bg"])
        top.pack(fill="x", padx=16, pady=8)
        ttk.Button(top, text="+ New Habit ✦", style="Mint.TButton",
                   command=self._add_habit_dialog).pack(side="left")
        tk.Label(top, text="Check off each day to keep your streak! ✿",
                 bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                 font=("Georgia", 9, "italic")).pack(side="left", padx=14)

        # Day column headers
        hdr_row = tk.Frame(parent, bg=self.colors["card_bg"])
        hdr_row.pack(fill="x", padx=16)
        tk.Label(hdr_row, text="Habit", width=22, anchor="w",
                 bg=self.colors["card_bg"], fg=self.colors["accent_rose"],
                 font=("Georgia", 9, "bold")).grid(row=0, column=0, padx=(10, 0))
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for j, d in enumerate(days):
            tk.Label(hdr_row, text=d, width=5, anchor="center",
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 9, "bold")).grid(row=0, column=j+1, padx=2)
        tk.Label(hdr_row, text="Streak", width=7,
                 bg=self.colors["card_bg"], fg=self.colors["accent_rose"],
                 font=("Georgia", 9, "bold")).grid(row=0, column=8, padx=(4, 10))

        self.habits_frame_inner = tk.Frame(parent, bg=self.colors["card_bg"])
        self.habits_frame_inner.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self._refresh_habits()

    def _add_habit_dialog(self):
        dlg = self._make_dialog("♡ New Habit", "380x220")
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)
        self._dlg_label(frm, "Habit name ✿")
        hv = tk.StringVar(); self._styled_entry(frm, hv).pack(fill="x", pady=(0, 10))
        self._dlg_label(frm, "Emoji (optional, e.g. 💧)")
        ev = tk.StringVar(value="✿"); self._styled_entry(frm, ev).pack(fill="x", pady=(0, 14))

        def save():
            name = hv.get().strip()
            if name:
                emoji = ev.get().strip() or "✿"
                key = f"{emoji} {name}"
                if key not in self.habits:
                    self.habits[key] = [False] * 7
                self._refresh_habits()
                self._save_data()
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Habit name can't be empty ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)

    def _refresh_habits(self):
        for w in self.habits_frame_inner.winfo_children():
            w.destroy()
        if not self.habits:
            tk.Label(self.habits_frame_inner,
                     text="\n  ♡  No habits yet — build one! ✿\n",
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 10, "italic")).pack(pady=20)
            return
        for habit_name, days in list(self.habits.items()):
            row = tk.Frame(self.habits_frame_inner, bg=self.colors["secondary_bg"],
                           pady=6, padx=6, relief="flat")
            row.pack(fill="x", pady=3, padx=4)

            tk.Label(row, text=habit_name, width=22, anchor="w",
                     bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                     font=("Georgia", 10, "bold")).grid(row=0, column=0, padx=(6, 0))

            for j in range(7):
                checked = days[j]
                btn_bg = self.colors["accent_mint"] if checked else self.colors["card_bg"]

                def toggle_day(h=habit_name, d=j):
                    self.habits[h][d] = not self.habits[h][d]
                    self._refresh_habits()
                    self._save_data()

                tk.Button(row, text="♡" if not checked else "♥",
                          width=3, font=("Georgia", 11),
                          bg=btn_bg, fg=self.colors["accent_rose"],
                          relief="flat", command=toggle_day).grid(row=0, column=j+1, padx=2)

            streak = sum(days)
            tk.Label(row, text=f"🔥 {streak}/7", width=7,
                     bg=self.colors["secondary_bg"],
                     fg=self.colors["accent_rose"] if streak >= 5 else self.colors["text_mid"],
                     font=("Georgia", 9, "bold")).grid(row=0, column=8, padx=(4, 4))

            def delete_habit(h=habit_name):
                del self.habits[h]
                self._refresh_habits()
                self._save_data()

            tk.Button(row, text="✕", font=("Georgia", 8),
                      bg=self.colors["danger"], fg="white", relief="flat", padx=3,
                      command=delete_habit).grid(row=0, column=9, padx=(2, 6))


    def _build_goals_tab(self, parent):         #GOALS TAB
        self._tab_header(parent, "★ Goal Setting", self.colors["accent_gold"])

        top = tk.Frame(parent, bg=self.colors["secondary_bg"])
        top.pack(fill="x", padx=16, pady=8)
        ttk.Button(top, text="+ New Goal ✦", style="Gold.TButton",
                   command=self._add_goal_dialog).pack(side="left")
        tk.Label(top, text="Dream big, take it one step at a time ✿",
                 bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                 font=("Georgia", 9, "italic")).pack(side="left", padx=14)

        sf = tk.Frame(parent, bg=self.colors["secondary_bg"])
        sf.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        sb = tk.Scrollbar(sf); sb.pack(side="right", fill="y")
        self.goals_canvas = tk.Canvas(sf, bg=self.colors["card_bg"],
                                      highlightthickness=0,
                                      yscrollcommand=sb.set)
        self.goals_canvas.pack(fill="both", expand=True)
        sb.config(command=self.goals_canvas.yview)
        self.goals_inner = tk.Frame(self.goals_canvas, bg=self.colors["card_bg"])
        self.goals_canvas.create_window((0, 0), window=self.goals_inner, anchor="nw")
        self.goals_inner.bind("<Configure>",
            lambda e: self.goals_canvas.configure(
                scrollregion=self.goals_canvas.bbox("all")))
        self._refresh_goals()

    def _add_goal_dialog(self):
        dlg = self._make_dialog("★ New Goal", "460x380")
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)

        self._dlg_label(frm, "Goal title ★")
        tv = tk.StringVar(); self._styled_entry(frm, tv).pack(fill="x", pady=(0, 10))
        self._dlg_label(frm, "Description / Why this matters to you ✿")
        desc_box = tk.Text(frm, height=4, font=("Georgia", 10),
                           bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                           insertbackground=self.colors["accent_rose"],
                           relief="flat", padx=8, pady=6, wrap="word")
        desc_box.pack(fill="x", pady=(0, 10))

        self._dlg_label(frm, "Initial progress (0–100%)")
        pv = tk.IntVar(value=0)
        prog_scale = tk.Scale(frm, from_=0, to=100, orient="horizontal",
                              variable=pv, bg=self.colors["card_bg"],
                              fg=self.colors["text_dark"],
                              troughcolor=self.colors["secondary_bg"],
                              highlightthickness=0, font=("Georgia", 9))
        prog_scale.pack(fill="x", pady=(0, 10))

        self._dlg_label(frm, "Linked habit (optional)")
        hv = tk.StringVar(value="None")
        habit_choices = ["None"] + list(self.habits.keys())
        ttk.Combobox(frm, textvariable=hv, values=habit_choices,
                     state="readonly", font=("Georgia", 10)).pack(fill="x", pady=(0, 12))

        def save():
            title = tv.get().strip()
            if title:
                self.goals.append({
                    "title": title,
                    "desc": desc_box.get("1.0", tk.END).strip(),
                    "progress": pv.get(),
                    "habit": hv.get()
                })
                self._refresh_goals()
                self._save_data()
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Goal title can't be empty ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)

    def _refresh_goals(self):
        for w in self.goals_inner.winfo_children():
            w.destroy()
        if not self.goals:
            tk.Label(self.goals_inner,
                     text="\n  ★  No goals yet — dream something up! ✿\n",
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 10, "italic")).pack(pady=20)
            return

        for i, g in enumerate(self.goals):
            card = tk.Frame(self.goals_inner, bg=self.colors["secondary_bg"],
                            padx=16, pady=12, relief="flat")
            card.pack(fill="x", padx=10, pady=5)

            top_row = tk.Frame(card, bg=self.colors["secondary_bg"])
            top_row.pack(fill="x")
            tk.Label(top_row, text=f"★  {g['title']}",
                     bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                     font=("Georgia", 12, "bold")).pack(side="left")

            def delete_goal(idx=i):
                self.goals.pop(idx)
                self._refresh_goals()
                self._save_data()

            tk.Button(top_row, text="✕", font=("Georgia", 8),
                      bg=self.colors["danger"], fg="white", relief="flat", padx=4,
                      command=delete_goal).pack(side="right")

            if g["desc"]:
                tk.Label(card, text=g["desc"], wraplength=680, justify="left",
                         bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                         font=("Georgia", 9, "italic")).pack(anchor="w", pady=(4, 0))

            # Progress bar
            prog_row = tk.Frame(card, bg=self.colors["secondary_bg"])
            prog_row.pack(fill="x", pady=(8, 0))
            tk.Label(prog_row, text="Progress:",
                     bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 9)).pack(side="left")

            prog_var = tk.IntVar(value=g["progress"])
            bar = ttk.Progressbar(prog_row, variable=prog_var,
                                  maximum=100, length=400, style="TProgressbar")
            bar.pack(side="left", padx=8)
            tk.Label(prog_row, text=f"{g['progress']}%",
                     bg=self.colors["secondary_bg"], fg=self.colors["accent_rose"],
                     font=("Georgia", 9, "bold")).pack(side="left")

            def update_progress(idx=i, delta=10):
                self.goals[idx]["progress"] = max(0, min(100, self.goals[idx]["progress"] + delta))
                self._refresh_goals()
                self._save_data()

            tk.Button(prog_row, text="+10%", font=("Georgia", 8, "bold"),
                      bg=self.colors["accent_mint"], fg=self.colors["text_dark"],
                      relief="flat", padx=5,
                      command=lambda idx=i: update_progress(idx, 10)).pack(side="left", padx=2)
            tk.Button(prog_row, text="-10%", font=("Georgia", 8),
                      bg=self.colors["accent_gold"], fg=self.colors["text_dark"],
                      relief="flat", padx=5,
                      command=lambda idx=i: update_progress(idx, -10)).pack(side="left")

            if g["habit"] != "None":
                tk.Label(card, text=f"♡  Linked habit: {g['habit']}",
                         bg=self.colors["secondary_bg"], fg=self.colors["accent_lilac"],
                         font=("Georgia", 9, "italic")).pack(anchor="w", pady=(4, 0))

            if g["progress"] >= 100:
                tk.Label(card, text="🎉  Goal completed! You're amazing! ✿",
                         bg=self.colors["secondary_bg"], fg=self.colors["accent_mint"],
                         font=("Georgia", 10, "bold")).pack(anchor="w", pady=(4, 0))


    REFLECTION_PROMPTS = [          #REFLECTION TAB PROMPTS
        "✿  What are three things I'm grateful for today?",
        "✦   What's one thing I'm proud of this week?",
        "♡   What's something I'd like to improve or let go of?",
        "✿   How am I feeling right now, truly?",
    ]

    def _build_reflection_tab(self, parent):
        self._tab_header(parent, "✿ Self-Reflection", self.colors["accent_lilac"])

        pf = tk.Frame(parent, bg=self.colors["card_bg"], padx=16, pady=12)
        pf.pack(fill="x", padx=16, pady=(8, 4))
        tk.Label(pf, text="Today's Prompts ✿",
                 bg=self.colors["card_bg"], fg=self.colors["accent_rose"],
                 font=("Georgia", 11, "bold italic")).pack(anchor="w", pady=(0, 6))
        for p in self.REFLECTION_PROMPTS:
            tk.Label(pf, text=p,
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 10, "italic"), anchor="w").pack(fill="x", pady=2)

        ttk.Button(parent, text="Start Guided Reflection ✿",
                   style="Lilac.TButton",
                   command=self._start_reflection_dialog).pack(pady=8)

        tk.Label(parent, text="Past Reflections",
                 bg=self.colors["secondary_bg"], fg=self.colors["accent_lilac"],
                 font=("Georgia", 11, "bold italic")).pack(anchor="w", padx=18)

        sf = tk.Frame(parent, bg=self.colors["secondary_bg"])
        sf.pack(fill="both", expand=True, padx=16, pady=(4, 12))
        sb = tk.Scrollbar(sf); sb.pack(side="right", fill="y")
        self.reflection_text = tk.Text(sf, font=("Georgia", 10),
                                       bg=self.colors["card_bg"], fg=self.colors["text_dark"],
                                       relief="flat", borderwidth=0, padx=14, pady=10,
                                       wrap="word", state="disabled",
                                       yscrollcommand=sb.set, cursor="arrow")
        self.reflection_text.pack(fill="both", expand=True)
        sb.config(command=self.reflection_text.yview)
        self._update_reflection_display()

    def _start_reflection_dialog(self):
        dlg = self._make_dialog("✿ Guided Reflection", "520x560")
        dlg.resizable(False, True)
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text=f"✿  Reflection  ·  {datetime.datetime.now().strftime('%b %d, %Y')}",
                 bg=self.colors["card_bg"], fg=self.colors["accent_rose"],
                 font=("Georgia", 12, "bold italic")).pack(anchor="w", pady=(0, 12))

        answer_boxes = []
        for prompt in self.REFLECTION_PROMPTS:
            tk.Label(frm, text=prompt, bg=self.colors["card_bg"],
                     fg=self.colors["text_mid"], font=("Georgia", 10, "italic"),
                     wraplength=460, justify="left").pack(anchor="w", pady=(6, 2))
            box = tk.Text(frm, height=3, font=("Georgia", 10),
                          bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                          insertbackground=self.colors["accent_rose"],
                          relief="flat", padx=8, pady=6, wrap="word")
            box.pack(fill="x", pady=(0, 4))
            answer_boxes.append(box)

        def save():
            answers = [b.get("1.0", tk.END).strip() for b in answer_boxes]
            if any(answers):
                self.reflections.append({
                    "date": datetime.datetime.now().strftime("%b %d, %Y  %H:%M"),
                    "answers": answers
                })
                self._update_reflection_display()
                self._save_data()
                messagebox.showinfo("✿ Saved!", "Reflection saved! Be proud of yourself ✿", parent=dlg)
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Answer at least one prompt ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)

    def _update_reflection_display(self):
        self.reflection_text.config(state="normal")
        self.reflection_text.delete("1.0", tk.END)
        if not self.reflections:
            self.reflection_text.insert(tk.END,
                "\n  ✿  No reflections yet — your first one awaits! ✿\n")
        else:
            for r in reversed(self.reflections):
                self.reflection_text.insert(tk.END, f"  ✿  {r['date']}\n")
                for prompt, answer in zip(self.REFLECTION_PROMPTS, r["answers"]):
                    if answer:
                        self.reflection_text.insert(tk.END,
                            f"  {prompt}\n  → {answer}\n\n")
                self.reflection_text.insert(tk.END, f"  {'─'*55}\n\n")
        self.reflection_text.config(state="disabled")


    def manage_reminders(self):             #REMINDERS TAB
        dlg = tk.Toplevel(self.master)
        dlg.title("✦ Manage Reminders")
        dlg.geometry("620x520")
        dlg.configure(bg=self.colors["card_bg"])
        dlg.transient(self.master)
        dlg.grab_set()

        tk.Frame(dlg, bg=self.colors["accent_rose"], height=4).pack(fill="x")
        tk.Label(dlg, text="✦  Reminders  ✦",
                 bg=self.colors["accent_rose"], fg=self.colors["text_light"],
                 font=("Georgia", 14, "bold italic"), pady=8).pack(fill="x")

        top = tk.Frame(dlg, bg=self.colors["card_bg"], pady=8)
        top.pack(fill="x", padx=16)
        ttk.Button(top, text="+ Add Reminder ✦",
                   command=lambda: self._add_reminder_dialog(dlg, rem_list_frame)).pack(side="left")

        rem_list_frame = tk.Frame(dlg, bg=self.colors["card_bg"])
        rem_list_frame.pack(fill="both", expand=True, padx=16, pady=8)
        self._refresh_reminders_list(rem_list_frame)

        ttk.Button(dlg, text="Close", style="Lilac.TButton",
                   command=dlg.destroy).pack(pady=10)

    def _add_reminder_dialog(self, parent_dlg, list_frame):
        dlg = self._make_dialog("+ New Reminder", "420x340")
        frm = tk.Frame(dlg, bg=self.colors["card_bg"], padx=20, pady=16)
        frm.pack(fill="both", expand=True)

        self._dlg_label(frm, "Reminder title ✿")
        tv = tk.StringVar(); self._styled_entry(frm, tv).pack(fill="x", pady=(0, 10))

        row2 = tk.Frame(frm, bg=self.colors["card_bg"]); row2.pack(fill="x", pady=(0, 10))
        lf = tk.Frame(row2, bg=self.colors["card_bg"]); lf.pack(side="left", fill="x", expand=True, padx=(0, 8))
        rf = tk.Frame(row2, bg=self.colors["card_bg"]); rf.pack(side="left", fill="x", expand=True)
        self._dlg_label(lf, "Date (e.g. Jun 10, 2025)")
        dv = tk.StringVar(); self._styled_entry(lf, dv).pack(fill="x")
        self._dlg_label(rf, "Time (e.g. 9:00 AM)")
        timev = tk.StringVar(); self._styled_entry(rf, timev).pack(fill="x")

        self._dlg_label(frm, "Repeat")
        rv = tk.StringVar(value="None")
        ttk.Combobox(frm, textvariable=rv,
                     values=["None", "Daily", "Weekly", "Monthly"],
                     state="readonly", font=("Georgia", 10)).pack(fill="x", pady=(0, 10))

        self._dlg_label(frm, "Note (optional)")
        nv = tk.StringVar(); self._styled_entry(frm, nv).pack(fill="x", pady=(0, 12))

        def save():
            title = tv.get().strip()
            if title:
                self.reminders.append({
                    "title": title, "date": dv.get().strip(),
                    "time": timev.get().strip(),
                    "repeat": rv.get(), "note": nv.get().strip()
                })
                self._refresh_reminders_list(list_frame)
                self._update_reminder_bar()
                self._save_data()
                dlg.destroy()
            else:
                messagebox.showwarning("Oops~", "Title can't be empty ✿", parent=dlg)

        self._dlg_buttons(frm, save, dlg.destroy)

    def _refresh_reminders_list(self, frame):
        for w in frame.winfo_children():
            w.destroy()
        if not self.reminders:
            tk.Label(frame, text="\n  ✦  No reminders yet — add one! ✿\n",
                     bg=self.colors["card_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 10, "italic")).pack(pady=20)
            return
        for i, r in enumerate(self.reminders):
            card = tk.Frame(frame, bg=self.colors["secondary_bg"],
                            padx=14, pady=8, relief="flat")
            card.pack(fill="x", pady=3)

            info = tk.Frame(card, bg=self.colors["secondary_bg"])
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=f"🔔  {r['title']}",
                     bg=self.colors["secondary_bg"], fg=self.colors["text_dark"],
                     font=("Georgia", 10, "bold")).pack(anchor="w")
            detail = f"{r['date']}  {r['time']}"
            if r["repeat"] != "None": detail += f"  ·  {r['repeat']}"
            if r["note"]: detail += f"  —  {r['note']}"
            tk.Label(info, text=detail,
                     bg=self.colors["secondary_bg"], fg=self.colors["text_mid"],
                     font=("Georgia", 9, "italic")).pack(anchor="w")

            def delete_rem(idx=i, f=frame):
                self.reminders.pop(idx)
                self._refresh_reminders_list(f)
                self._update_reminder_bar()
                self._save_data()

            tk.Button(card, text="✕", font=("Georgia", 8),
                      bg=self.colors["danger"], fg="white", relief="flat", padx=4,
                      command=delete_rem).pack(side="right")

    def _update_reminder_bar(self):
        if not self.reminders:
            self.rem_label.config(text="✿  No upcoming reminders ~")
        else:
            next_r = self.reminders[0]
            text = f"🔔  Next: {next_r['title']}"
            if next_r["date"]: text += f"  ·  {next_r['date']}"
            if next_r["time"]: text += f"  {next_r['time']}"
            self.rem_label.config(text=text)

    def _tick_reminders(self):
        """Refresh reminder bar every 60 seconds."""
        self._update_reminder_bar()
        self.master.after(60000, self._tick_reminders)

 
    def _tab_header(self, parent, text, color):            #TAB HEADER BUILDER
        bar = tk.Frame(parent, bg=color, pady=8)
        bar.pack(fill="x")
        tk.Label(bar, text=text, font=("Georgia", 14, "bold italic"),
                 bg=color, fg=self.colors["text_light"]).pack()

    def _make_dialog(self, title, size):
        dlg = tk.Toplevel(self.master)
        dlg.title(title)
        dlg.geometry(size)
        dlg.configure(bg=self.colors["card_bg"])
        dlg.transient(self.master)
        dlg.grab_set()
        dlg.resizable(False, False)
        return dlg

    def _dlg_label(self, parent, text):
        tk.Label(parent, text=text, bg=self.colors["card_bg"],
                 fg=self.colors["text_mid"],
                 font=("Georgia", 9, "italic")).pack(anchor="w", pady=(0, 3))

    def _styled_entry(self, parent, textvariable):
        return tk.Entry(parent, textvariable=textvariable,
                        font=("Georgia", 10),
                        bg=self.colors["secondary_bg"],
                        fg=self.colors["text_dark"],
                        insertbackground=self.colors["accent_rose"],
                        relief="flat", borderwidth=0)

    def _dlg_buttons(self, parent, save_cmd, cancel_cmd):
        row = tk.Frame(parent, bg=self.colors["card_bg"])
        row.pack(fill="x", pady=(6, 0))
        ttk.Button(row, text="Save ✿", command=save_cmd).pack(side="left", padx=(0, 6))
        ttk.Button(row, text="Cancel", style="Lilac.TButton",
                   command=cancel_cmd).pack(side="left")


if __name__ == "__main__":
    root = tk.Tk()
    app = AllianceApp(root)
    root.mainloop()