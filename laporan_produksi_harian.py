import csv
import os
import sqlite3
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "Laporan Produksi Harian"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "laporan_produksi.db")

COLORS = {
    "navy": "#102A43",
    "navy_dark": "#0B1F33",
    "teal": "#0E7490",
    "teal_light": "#E6F6F8",
    "blue": "#2563EB",
    "green": "#0F9D75",
    "green_light": "#E8F7F2",
    "orange": "#D97706",
    "orange_light": "#FFF4E5",
    "red": "#C2414D",
    "red_light": "#FDECEF",
    "ink": "#243B53",
    "muted": "#627D98",
    "line": "#D9E2EC",
    "surface": "#FFFFFF",
    "background": "#F4F7FA",
}


class ProductionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1280x800")
        self.minsize(1080, 700)
        self.configure(bg=COLORS["background"])
        self.selected_id = None
        self.vars = {
            "tanggal": tk.StringVar(value=date.today().strftime("%Y-%m-%d")),
            "target": tk.StringVar(),
            "hasil": tk.StringVar(),
            "reject": tk.StringVar(value="0"),
            "operator": tk.StringVar(),
            "mesin": tk.StringVar(),
            "jam": tk.StringVar(),
        }
        self.status_var = tk.StringVar(value="Siap menerima laporan produksi baru")
        self.init_database()
        self.setup_styles()
        self.build_layout()
        self.refresh_all()
        self.center_and_show_window()

    def center_and_show_window(self):
        self.update_idletasks()
        width = 1280
        height = 800
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        left = max(0, (screen_width - width) // 2)
        top = max(0, (screen_height - height) // 2)
        self.geometry(f"{width}x{height}+{left}+{top}")
        self.deiconify()
        self.lift()
        self.focus_force()

    def init_database(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS production_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal TEXT NOT NULL,
                target REAL NOT NULL,
                hasil REAL NOT NULL,
                reject REAL NOT NULL DEFAULT 0,
                operator TEXT NOT NULL,
                mesin TEXT NOT NULL,
                jam_produksi REAL NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        self.conn.commit()

    def setup_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("App.TFrame", background=COLORS["background"])
        style.configure("Card.TFrame", background=COLORS["surface"])
        style.configure("Sidebar.TFrame", background=COLORS["navy_dark"])
        style.configure("Title.TLabel", background=COLORS["surface"], foreground=COLORS["navy"], font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=COLORS["surface"], foreground=COLORS["muted"], font=("Segoe UI", 10))
        style.configure("CardValue.TLabel", background=COLORS["surface"], foreground=COLORS["navy"], font=("Segoe UI", 20, "bold"))
        style.configure("CardCaption.TLabel", background=COLORS["surface"], foreground=COLORS["muted"], font=("Segoe UI", 9))
        style.configure("FieldLabel.TLabel", background=COLORS["surface"], foreground=COLORS["ink"], font=("Segoe UI", 9, "bold"))
        style.configure("Primary.TButton", background=COLORS["teal"], foreground="white", borderwidth=0, padding=(14, 8), font=("Segoe UI", 9, "bold"))
        style.map("Primary.TButton", background=[("active", COLORS["navy"])])
        style.configure("Secondary.TButton", background="#EEF2F6", foreground=COLORS["ink"], borderwidth=0, padding=(12, 8), font=("Segoe UI", 9, "bold"))
        style.map("Secondary.TButton", background=[("active", "#D9E2EC")])
        style.configure("Danger.TButton", background=COLORS["red"], foreground="white", borderwidth=0, padding=(12, 8), font=("Segoe UI", 9, "bold"))
        style.map("Danger.TButton", background=[("active", "#9F303C")])
        style.configure("Treeview", background="white", fieldbackground="white", foreground=COLORS["ink"], rowheight=34, font=("Segoe UI", 9), borderwidth=0)
        style.configure("Treeview.Heading", background="#EAF0F5", foreground=COLORS["navy"], font=("Segoe UI", 9, "bold"), padding=8)
        style.map("Treeview", background=[("selected", "#DDF3F5")], foreground=[("selected", COLORS["navy"])])
        style.configure("TEntry", padding=7, font=("Segoe UI", 10))
        style.configure("TCombobox", padding=6, font=("Segoe UI", 10))

    def build_layout(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=230)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.rowconfigure(5, weight=1)

        brand = tk.Frame(sidebar, bg=COLORS["navy_dark"])
        brand.grid(row=0, column=0, padx=24, pady=(30, 38), sticky="w")
        tk.Label(brand, text="LPH", bg=COLORS["teal"], fg="white", font=("Segoe UI", 14, "bold"), width=4, height=2).pack(side="left")
        text = tk.Frame(brand, bg=COLORS["navy_dark"])
        text.pack(side="left", padx=10)
        tk.Label(text, text="Laporan", bg=COLORS["navy_dark"], fg="white", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(text, text="Produksi Harian", bg=COLORS["navy_dark"], fg="#B7C9D6", font=("Segoe UI", 9)).pack(anchor="w")

        self.nav_item(sidebar, 1, "▦", "Dashboard", True)
        self.nav_item(sidebar, 2, "＋", "Input Laporan", False)
        self.nav_item(sidebar, 3, "▤", "Riwayat Laporan", False)

        help_frame = tk.Frame(sidebar, bg="#153B58")
        help_frame.grid(row=6, column=0, padx=18, pady=22, sticky="ew")
        tk.Label(help_frame, text="TIPS", bg="#153B58", fg="#7CD8DE", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(12, 4))
        tk.Label(help_frame, text="Catat laporan setiap selesai\nshift untuk menjaga data\nproduksi tetap akurat.", justify="left", bg="#153B58", fg="#D6E4EC", font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(0, 13))

        main = ttk.Frame(self, style="App.TFrame", padding=(30, 26, 30, 22))
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        header = ttk.Frame(main, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 22))
        header.columnconfigure(0, weight=1)
        title_block = ttk.Frame(header, style="App.TFrame")
        title_block.grid(row=0, column=0, sticky="w")
        tk.Label(title_block, text="Dashboard Produksi", bg=COLORS["background"], fg=COLORS["navy"], font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(title_block, text="Pantau pencapaian produksi harian secara ringkas dan terukur.", bg=COLORS["background"], fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 0))
        today_block = tk.Frame(header, bg=COLORS["background"])
        today_block.grid(row=0, column=1, sticky="e")
        tk.Label(today_block, text="HARI INI", bg=COLORS["background"], fg=COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="e")
        tk.Label(today_block, text=datetime.now().strftime("%d %B %Y"), bg=COLORS["background"], fg=COLORS["navy"], font=("Segoe UI", 11, "bold")).pack(anchor="e")

        self.cards_frame = ttk.Frame(main, style="App.TFrame")
        self.cards_frame.grid(row=1, column=0, sticky="ew", pady=(0, 22))
        for i in range(5):
            self.cards_frame.columnconfigure(i, weight=1)
        self.cards = []
        card_specs = [
            ("Total Laporan", "0", "laporan tersimpan", COLORS["blue"]),
            ("Total Target", "0", "unit produksi", COLORS["teal"]),
            ("Total Hasil", "0", "unit produksi", COLORS["green"]),
            ("Pencapaian", "0%", "rata-rata target", COLORS["orange"]),
            ("Total Reject", "0", "unit reject", COLORS["red"]),
        ]
        for i, spec in enumerate(card_specs):
            self.cards.append(self.create_card(self.cards_frame, i, *spec))

        content = ttk.Frame(main, style="App.TFrame")
        content.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        self.form_card = self.create_form(content)
        self.insight_card = self.create_insight(content)

        history = ttk.Frame(main, style="Card.TFrame", padding=18)
        history.grid(row=3, column=0, sticky="nsew")
        history.columnconfigure(0, weight=1)
        history.rowconfigure(2, weight=1)
        tk.Label(history, text="Riwayat Laporan", bg=COLORS["surface"], fg=COLORS["navy"], font=("Segoe UI", 13, "bold")).grid(row=0, column=0, sticky="w")
        tools = tk.Frame(history, bg=COLORS["surface"])
        tools.grid(row=0, column=1, sticky="e")
        ttk.Button(tools, text="Export CSV", style="Secondary.TButton", command=self.export_csv).pack(side="left", padx=(0, 8))
        ttk.Button(tools, text="Hapus Terpilih", style="Danger.TButton", command=self.delete_selected).pack(side="left")
        tk.Label(history, text="Klik salah satu baris untuk mengedit laporan.", bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 12))

        table_frame = ttk.Frame(history, style="Card.TFrame")
        table_frame.grid(row=2, column=0, columnspan=2, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        columns = ("id", "tanggal", "operator", "mesin", "target", "hasil", "reject", "jam", "pencapaian")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = {"id": "ID", "tanggal": "Tanggal", "operator": "Operator", "mesin": "Mesin", "target": "Target", "hasil": "Hasil", "reject": "Reject", "jam": "Jam", "pencapaian": "Pencapaian"}
        widths = {"id": 45, "tanggal": 105, "operator": 150, "mesin": 110, "target": 90, "hasil": 90, "reject": 85, "jam": 75, "pencapaian": 105}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center", stretch=col in ("operator", "mesin"))
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.load_selected)

        status = tk.Label(self, textvariable=self.status_var, bg=COLORS["navy_dark"], fg="#D6E4EC", font=("Segoe UI", 9), anchor="w", padx=18)
        status.grid(row=1, column=0, columnspan=2, sticky="ew")

    def nav_item(self, parent, row, icon, label, active):
        bg = COLORS["teal"] if active else COLORS["navy_dark"]
        frame = tk.Frame(parent, bg=bg, height=42)
        frame.grid(row=row, column=0, padx=12, pady=3, sticky="ew")
        frame.grid_propagate(False)
        tk.Label(frame, text=icon, bg=bg, fg="white", font=("Segoe UI", 15), width=3).pack(side="left")
        tk.Label(frame, text=label, bg=bg, fg="white" if active else "#D6E4EC", font=("Segoe UI", 10, "bold" if active else "normal")).pack(side="left")

    def create_card(self, parent, col, title, value, caption, accent):
        card = tk.Frame(parent, bg=COLORS["surface"], highlightbackground=COLORS["line"], highlightthickness=1)
        card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 6, 6 if col < 4 else 0))
        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        tk.Label(card, text=title, bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(13, 2))
        value_label = tk.Label(card, text=value, bg=COLORS["surface"], fg=COLORS["navy"], font=("Segoe UI", 20, "bold"))
        value_label.pack(anchor="w", padx=14)
        tk.Label(card, text=caption, bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 8)).pack(anchor="w", padx=14, pady=(0, 13))
        return value_label

    def create_form(self, parent):
        card = ttk.Frame(parent, style="Card.TFrame", padding=18)
        card.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)
        tk.Label(card, text="Input Laporan", bg=COLORS["surface"], fg=COLORS["navy"], font=("Segoe UI", 13, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        tk.Label(card, text="Masukkan data produksi per shift atau per hari.", bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 9)).grid(row=1, column=0, columnspan=2, sticky="w", pady=(3, 14))

        fields = [("Tanggal", "tanggal", 2, 0), ("Operator", "operator", 2, 1), ("Target Produksi", "target", 4, 0), ("Hasil Produksi", "hasil", 4, 1), ("Produk Reject", "reject", 6, 0), ("Mesin", "mesin", 6, 1), ("Jam Produksi", "jam", 8, 0)]
        for label, key, row, col in fields:
            wrapper = tk.Frame(card, bg=COLORS["surface"])
            wrapper.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else 8, 8 if col == 0 else 0), pady=(0, 10))
            wrapper.columnconfigure(0, weight=1)
            ttk.Label(wrapper, text=label, style="FieldLabel.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 5))
            entry = ttk.Entry(wrapper, textvariable=self.vars[key])
            entry.grid(row=1, column=0, sticky="ew")
            if key in ("target", "hasil", "reject", "jam"):
                entry.bind("<KeyRelease>", lambda e: self.update_preview())

        preview = tk.Frame(card, bg=COLORS["teal_light"])
        preview.grid(row=8, column=1, sticky="nsew", padx=(8, 0), pady=(0, 10))
        tk.Label(preview, text="PENCAPAIAN TARGET", bg=COLORS["teal_light"], fg=COLORS["teal"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(8, 0))
        self.preview_value = tk.Label(preview, text="0%", bg=COLORS["teal_light"], fg=COLORS["navy"], font=("Segoe UI", 18, "bold"))
        self.preview_value.pack(anchor="w", padx=12)
        self.preview_detail = tk.Label(preview, text="Isi target dan hasil produksi", bg=COLORS["teal_light"], fg=COLORS["muted"], font=("Segoe UI", 8))
        self.preview_detail.pack(anchor="w", padx=12, pady=(0, 8))

        buttons = tk.Frame(card, bg=COLORS["surface"])
        buttons.grid(row=9, column=0, columnspan=2, sticky="e", pady=(2, 0))
        ttk.Button(buttons, text="Bersihkan", style="Secondary.TButton", command=self.reset_form).pack(side="left", padx=(0, 8))
        self.save_button = ttk.Button(buttons, text="Simpan Laporan", style="Primary.TButton", command=self.save_report)
        self.save_button.pack(side="left")
        return card

    def create_insight(self, parent):
        card = tk.Frame(parent, bg=COLORS["navy"], padx=20, pady=18)
        card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(card, text="Ringkasan Kinerja", bg=COLORS["navy"], fg="white", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(card, text="Indikator utama dari seluruh laporan tersimpan.", bg=COLORS["navy"], fg="#B7C9D6", font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 18))
        self.insight_labels = {}
        for key, label in [("good", "Produk baik"), ("reject_rate", "Rasio reject"), ("hours", "Total jam produksi")]:
            row = tk.Frame(card, bg=COLORS["navy"])
            row.pack(fill="x", pady=7)
            tk.Label(row, text=label, bg=COLORS["navy"], fg="#B7C9D6", font=("Segoe UI", 9)).pack(side="left")
            value = tk.Label(row, text="0", bg=COLORS["navy"], fg="white", font=("Segoe UI", 11, "bold"))
            value.pack(side="right")
            self.insight_labels[key] = value
        separator = tk.Frame(card, bg="#31506A", height=1)
        separator.pack(fill="x", pady=(15, 13))
        self.performance_text = tk.Label(card, text="Belum ada data produksi.", bg=COLORS["navy"], fg="#D6E4EC", font=("Segoe UI", 9), justify="left", wraplength=280)
        self.performance_text.pack(anchor="w")
        return card

    def parse_number(self, value, field_name):
        cleaned = value.strip().replace(",", ".")
        if not cleaned:
            raise ValueError(f"{field_name} wajib diisi.")
        number = float(cleaned)
        if number < 0:
            raise ValueError(f"{field_name} tidak boleh negatif.")
        return number

    def update_preview(self):
        try:
            target = self.parse_number(self.vars["target"].get(), "Target")
            hasil = self.parse_number(self.vars["hasil"].get(), "Hasil")
            if target == 0:
                raise ValueError
            percent = hasil / target * 100
            self.preview_value.config(text=f"{percent:.1f}%")
            if percent >= 100:
                detail = "Target tercapai atau terlampaui"
            elif percent >= 80:
                detail = "Mendekati target produksi"
            else:
                detail = "Masih di bawah target"
            self.preview_detail.config(text=detail)
        except (ValueError, TypeError):
            self.preview_value.config(text="0%")
            self.preview_detail.config(text="Isi target dan hasil produksi")

    def save_report(self):
        try:
            tanggal = self.vars["tanggal"].get().strip()
            datetime.strptime(tanggal, "%Y-%m-%d")
            target = self.parse_number(self.vars["target"].get(), "Target produksi")
            hasil = self.parse_number(self.vars["hasil"].get(), "Hasil produksi")
            reject = self.parse_number(self.vars["reject"].get() or "0", "Produk reject")
            jam = self.parse_number(self.vars["jam"].get(), "Jam produksi")
            operator = self.vars["operator"].get().strip()
            mesin = self.vars["mesin"].get().strip()
            if not operator or not mesin:
                raise ValueError("Operator dan mesin wajib diisi.")
            if target == 0:
                raise ValueError("Target produksi harus lebih besar dari 0.")
            if reject > hasil:
                raise ValueError("Produk reject tidak boleh lebih besar dari hasil produksi.")
        except ValueError as exc:
            messagebox.showwarning("Data belum valid", str(exc))
            return

        values = (tanggal, target, hasil, reject, operator, mesin, jam)
        if self.selected_id:
            self.conn.execute("UPDATE production_reports SET tanggal=?, target=?, hasil=?, reject=?, operator=?, mesin=?, jam_produksi=? WHERE id=?", values + (self.selected_id,))
            action = "diperbarui"
        else:
            self.conn.execute("INSERT INTO production_reports (tanggal, target, hasil, reject, operator, mesin, jam_produksi, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", values + (datetime.now().isoformat(timespec="seconds"),))
            action = "disimpan"
        self.conn.commit()
        self.reset_form()
        self.refresh_all()
        self.status_var.set(f"Laporan berhasil {action} pada {datetime.now().strftime('%H:%M:%S')}")

    def reset_form(self):
        self.selected_id = None
        self.vars["tanggal"].set(date.today().strftime("%Y-%m-%d"))
        self.vars["target"].set("")
        self.vars["hasil"].set("")
        self.vars["reject"].set("0")
        self.vars["operator"].set("")
        self.vars["mesin"].set("")
        self.vars["jam"].set("")
        self.preview_value.config(text="0%")
        self.preview_detail.config(text="Isi target dan hasil produksi")
        self.save_button.config(text="Simpan Laporan")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def load_selected(self, _event=None):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        report_id = item["values"][0]
        row = self.conn.execute("SELECT * FROM production_reports WHERE id=?", (report_id,)).fetchone()
        if row:
            self.selected_id = row["id"]
            for key in ("tanggal", "operator", "mesin"):
                self.vars[key].set(row[key])
            for key in ("target", "hasil", "reject", "jam_produksi"):
                map_key = "jam" if key == "jam_produksi" else key
                self.vars[map_key].set(str(row[key]).rstrip("0").rstrip(".") if isinstance(row[key], float) else row[key])
            self.save_button.config(text="Perbarui Laporan")
            self.update_preview()
            self.status_var.set(f"Laporan ID {report_id} sedang diedit")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Pilih laporan", "Pilih salah satu laporan pada tabel terlebih dahulu.")
            return
        report_id = self.tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Hapus laporan", "Yakin ingin menghapus laporan yang dipilih?"):
            return
        self.conn.execute("DELETE FROM production_reports WHERE id=?", (report_id,))
        self.conn.commit()
        self.reset_form()
        self.refresh_all()
        self.status_var.set(f"Laporan ID {report_id} berhasil dihapus")

    def refresh_all(self):
        self.refresh_table()
        self.refresh_summary()

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        rows = self.conn.execute("SELECT * FROM production_reports ORDER BY tanggal DESC, id DESC").fetchall()
        for row in rows:
            achievement = row["hasil"] / row["target"] * 100 if row["target"] else 0
            self.tree.insert("", "end", values=(row["id"], row["tanggal"], row["operator"], row["mesin"], self.format_num(row["target"]), self.format_num(row["hasil"]), self.format_num(row["reject"]), self.format_num(row["jam_produksi"]), f"{achievement:.1f}%"))

    def refresh_summary(self):
        row = self.conn.execute("SELECT COUNT(*) AS count, COALESCE(SUM(target),0) AS target, COALESCE(SUM(hasil),0) AS hasil, COALESCE(SUM(reject),0) AS reject, COALESCE(SUM(jam_produksi),0) AS hours FROM production_reports").fetchone()
        count, target, hasil, reject, hours = row["count"], row["target"], row["hasil"], row["reject"], row["hours"]
        achievement = (hasil / target * 100) if target else 0
        good = hasil - reject
        reject_rate = reject / hasil * 100 if hasil else 0
        self.cards[0].config(text=str(count))
        self.cards[1].config(text=self.format_num(target))
        self.cards[2].config(text=self.format_num(hasil))
        self.cards[3].config(text=f"{achievement:.1f}%")
        self.cards[4].config(text=self.format_num(reject))
        self.insight_labels["good"].config(text=f"{self.format_num(good)} unit")
        self.insight_labels["reject_rate"].config(text=f"{reject_rate:.1f}%")
        self.insight_labels["hours"].config(text=f"{self.format_num(hours)} jam")
        if count == 0:
            self.performance_text.config(text="Belum ada data produksi.\nTambahkan laporan pertama melalui formulir di sebelah kiri.")
        elif achievement >= 100:
            self.performance_text.config(text=f"Performa sangat baik. Rata-rata pencapaian\nberada di {achievement:.1f}% dari total target.")
        elif achievement >= 80:
            self.performance_text.config(text=f"Performa cukup baik. Rata-rata pencapaian\nberada di {achievement:.1f}% dan masih dapat ditingkatkan.")
        else:
            self.performance_text.config(text=f"Perlu perhatian. Rata-rata pencapaian\nbaru {achievement:.1f}% dari total target.")

    @staticmethod
    def format_num(value):
        if float(value).is_integer():
            return f"{int(value):,}".replace(",", ".")
        return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def export_csv(self):
        rows = self.conn.execute("SELECT * FROM production_reports ORDER BY tanggal DESC, id DESC").fetchall()
        if not rows:
            messagebox.showinfo("Belum ada data", "Belum ada laporan yang dapat diekspor.")
            return
        path = filedialog.asksaveasfilename(title="Simpan laporan CSV", defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile=f"laporan-produksi-{date.today().isoformat()}.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(["ID", "Tanggal", "Target Produksi", "Hasil Produksi", "Produk Reject", "Operator", "Mesin", "Jam Produksi", "Pencapaian Target (%)"])
            for row in rows:
                achievement = row["hasil"] / row["target"] * 100 if row["target"] else 0
                writer.writerow([row["id"], row["tanggal"], row["target"], row["hasil"], row["reject"], row["operator"], row["mesin"], row["jam_produksi"], f"{achievement:.1f}"])
        self.status_var.set(f"Data berhasil diekspor ke {os.path.basename(path)}")
        messagebox.showinfo("Export selesai", "Laporan berhasil diekspor ke file CSV.")

    def close_app(self):
        self.conn.close()
        self.destroy()


if __name__ == "__main__":
    app = ProductionApp()
    app.protocol("WM_DELETE_WINDOW", app.close_app)
    app.mainloop()
