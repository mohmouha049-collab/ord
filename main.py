from datetime import date
import json
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


DATA_DIR = Path("data")
DATA_FILE = DATA_DIR / "appointments.json"


def load_records():
    if not DATA_FILE.exists():
        return []

    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        messagebox.showwarning("ملف بيانات غير صالح", "تعذّر قراءة ملف البيانات، سيتم بدء ملف جديد.")
        return []


def save_records(records):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")


class AppointmentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("دفتر مواعيد العيادة - بدون إنترنت")
        self.root.geometry("880x520")

        self.records = load_records()

        self._build_header()
        self._build_form()
        self._build_table()
        self._build_actions()
        self._refresh_table()

    def _build_header(self):
        header = ttk.Label(
            self.root,
            text="إدارة مواعيد وملحوظات المرضى (محلي بالكامل)",
            font=("Arial", 14, "bold")
        )
        header.pack(pady=10)

    def _build_form(self):
        form = ttk.Frame(self.root)
        form.pack(fill="x", padx=14, pady=6)

        self.name_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.note_var = tk.StringVar()

        ttk.Label(form, text="اسم المريض").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        ttk.Entry(form, textvariable=self.name_var, width=24).grid(row=1, column=0, sticky="we", padx=6)

        ttk.Label(form, text="التاريخ (YYYY-MM-DD)").grid(row=0, column=1, sticky="w", padx=6, pady=4)
        ttk.Entry(form, textvariable=self.date_var, width=18).grid(row=1, column=1, sticky="we", padx=6)

        ttk.Label(form, text="الملحوظة").grid(row=0, column=2, sticky="w", padx=6, pady=4)
        ttk.Entry(form, textvariable=self.note_var, width=48).grid(row=1, column=2, sticky="we", padx=6)

        form.columnconfigure(2, weight=1)

    def _build_table(self):
        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True, padx=14, pady=8)

        columns = ("name", "date", "note", "status")
        self.table = ttk.Treeview(container, columns=columns, show="headings", height=12)
        self.table.heading("name", text="المريض")
        self.table.heading("date", text="التاريخ")
        self.table.heading("note", text="الملحوظة")
        self.table.heading("status", text="الحالة")

        self.table.column("name", width=180)
        self.table.column("date", width=120, anchor="center")
        self.table.column("note", width=380)
        self.table.column("status", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.table.yview)
        self.table.configure(yscroll=scrollbar.set)

        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

    def _build_actions(self):
        actions = ttk.Frame(self.root)
        actions.pack(fill="x", padx=14, pady=10)

        ttk.Button(actions, text="إضافة الموعد", command=self.add_record).pack(side="left", padx=6)
        ttk.Button(actions, text="تأشير كمكتمل", command=self.mark_completed).pack(side="left", padx=6)
        ttk.Button(actions, text="حذف السجل", command=self.delete_record).pack(side="left", padx=6)

    def add_record(self):
        name = self.name_var.get().strip()
        when = self.date_var.get().strip()
        note = self.note_var.get().strip() or "—"

        if not name:
            messagebox.showinfo("بيانات ناقصة", "الرجاء إدخال اسم المريض.")
            return

        if not when:
            messagebox.showinfo("بيانات ناقصة", "الرجاء إدخال التاريخ.")
            return

        record = {
            "name": name,
            "date": when,
            "note": note,
            "status": "قيد الانتظار"
        }

        self.records.append(record)
        save_records(self.records)
        self._refresh_table()
        self.note_var.set("")

    def mark_completed(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("لم يتم التحديد", "اختر سجلاً من الجدول أولاً.")
            return

        index = self.table.index(selected[0])
        self.records[index]["status"] = "تمّت الزيارة"
        save_records(self.records)
        self._refresh_table()

    def delete_record(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("لم يتم التحديد", "اختر سجلاً من الجدول لحذفه.")
            return

        index = self.table.index(selected[0])
        del self.records[index]
        save_records(self.records)
        self._refresh_table()

    def _refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

        for record in self.records:
            self.table.insert("", "end", values=(
                record.get("name", ""),
                record.get("date", ""),
                record.get("note", ""),
                record.get("status", "")
            ))


def main():
    root = tk.Tk()
    AppointmentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
