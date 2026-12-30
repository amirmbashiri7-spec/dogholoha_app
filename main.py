import os
import sqlite3
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, ListProperty

KV = """
BoxLayout:
    orientation: "vertical"
    padding: 12
    spacing: 8

    canvas.before:
        Color:
            rgba: 0.06, 0.06, 0.06, 1
        Rectangle:
            pos: self.pos
            size: self.size

    Label:
        text: "سمبوسه دوقلوها"
        font_size: "24sp"
        bold: True
        color: 1, 0.75, 0, 1
        size_hint_y: None
        height: 55

    TextInput:
        id: name
        hint_text: "نام و نام خانوادگی پرسنل"
        multiline: False
        size_hint_y: None
        height: 45

    Spinner:
        id: kind
        text: "ساعتی"
        values: ["ساعتی", "روزانه"]
        size_hint_y: None
        height: 45

    TextInput:
        id: rate1
        hint_text: "حقوق شیفت اول یا حقوق روزانه"
        input_filter: "int"
        multiline: False
        size_hint_y: None
        height: 45

    TextInput:
        id: rate2
        hint_text: "حقوق ساعتی شیفت دوم"
        input_filter: "int"
        multiline: False
        size_hint_y: None
        height: 45

    Button:
        text: "ثبت پرسنل"
        size_hint_y: None
        height: 48
        background_color: 0.95, 0.68, 0.08, 1
        color: 0, 0, 0
        on_release: app.add_staff()

    Spinner:
        id: person
        text: "انتخاب پرسنل"
        values: app.people
        size_hint_y: None
        height: 45

    TextInput:
        id: date
        hint_text: "تاریخ (مثلاً 1405/10/08)"
        multiline: False
        size_hint_y: None
        height: 45

    Spinner:
        id: shift
        text: "شیفت اول"
        values: ["شیفت اول", "شیفت دوم"]
        size_hint_y: None
        height: 45

    TextInput:
        id: hours
        hint_text: "ساعت کار یا تعداد روز"
        input_filter: "float"
        multiline: False
        size_hint_y: None
        height: 45

    Button:
        text: "ثبت کارکرد"
        size_hint_y: None
        height: 48
        background_color: 0.95, 0.68, 0.08, 1
        color: 0, 0, 0
        on_release: app.add_work()

    TextInput:
        id: amount
        hint_text: "مبلغ تومان"
        input_filter: "int"
        multiline: False
        size_hint_y: None
        height: 45

    Spinner:
        id: item
        text: "برداشت صندوق"
        values: ["برداشت صندوق", "مساعده", "پاداش", "جریمه"]
        size_hint_y: None
        height: 45

    Button:
        text: "ثبت مبلغ"
        size_hint_y: None
        height: 48
        background_color: 0.95, 0.68, 0.08, 1
        color: 0, 0, 0
        on_release: app.add_item()

    Button:
        text: "گزارش حقوق ماهانه"
        size_hint_y: None
        height: 48
        background_color: 0.95, 0.68, 0.08, 1
        color: 0, 0, 0
        on_release: app.report()

    Label:
        id: result
        text: "اطلاعات برنامه ذخیره می‌شود."
        color: 1, 1, 1, 1
"""


class PayrollApp(App):
    people = ListProperty([])

    def build(self):
        self.db = sqlite3.connect(
            os.path.join(self.user_data_dir, "payroll.db")
        )

        self.db.execute("""
        CREATE TABLE IF NOT EXISTS staff(
            id INTEGER PRIMARY KEY,
            name TEXT,
            kind TEXT,
            rate1 INTEGER,
            rate2 INTEGER
        )
        """)

        self.db.execute("""
        CREATE TABLE IF NOT EXISTS work(
            staff INTEGER,
            date TEXT,
            shift TEXT,
            units REAL
        )
        """)

        self.db.execute("""
        CREATE TABLE IF NOT EXISTS items(
            staff INTEGER,
            date TEXT,
            kind TEXT,
            amount INTEGER
        )
        """)

        self.db.commit()
        self.refresh()
        return Builder.load_string(KV)

    def refresh(self):
        rows = self.db.execute(
            "SELECT name FROM staff ORDER BY name"
        ).fetchall()
        self.people = [r[0] for r in rows]def selected(self):
        name = self.root.ids.person.text
        row = self.db.execute(
            "SELECT id FROM staff WHERE name=? LIMIT 1",
            (name,)
        ).fetchone()
        return row[0] if row else None

    def add_staff(self):
        try:
            name = self.root.ids.name.text.strip()
            kind = self.root.ids.kind.text
            r1 = int(self.root.ids.rate1.text)
            r2 = int(self.root.ids.rate2.text or 0)

            if not name or r1 <= 0:
                raise ValueError

            if kind == "ساعتی" and r2 <= 0:
                raise ValueError

            self.db.execute(
                "INSERT INTO staff(name,kind,rate1,rate2) VALUES(?,?,?,?)",
                (name, kind, r1, r2)
            )
            self.db.commit()
            self.refresh()
            self.root.ids.result.text = "پرسنل ثبت شد."

        except ValueError:
            self.root.ids.result.text = "اطلاعات حقوق را درست وارد کن."

    def add_work(self):
        try:
            sid = self.selected()
            date = self.root.ids.date.text
            shift = self.root.ids.shift.text
            units = float(self.root.ids.hours.text)

            if not sid or not date or units <= 0:
                raise ValueError

            self.db.execute(
                "INSERT INTO work VALUES(?,?,?,?)",
                (sid, date, shift, units)
            )
            self.db.commit()
            self.root.ids.result.text = "کارکرد ثبت شد."

        except ValueError:
            self.root.ids.result.text = "اطلاعات کارکرد ناقص است."

    def add_item(self):
        try:
            sid = self.selected()
            date = self.root.ids.date.text
            kind = self.root.ids.item.text
            amount = int(self.root.ids.amount.text)

            if not sid or not date or amount <= 0:
                raise ValueError

            self.db.execute(
                "INSERT INTO items VALUES(?,?,?,?)",
                (sid, date, kind, amount)
            )
            self.db.commit()
            self.root.ids.result.text = "مبلغ ثبت شد."

        except ValueError:
            self.root.ids.result.text = "مبلغ یا پرسنل معتبر نیست."

    def report(self):
        sid = self.selected()

        if not sid:
            self.root.ids.result.text = "ابتدا پرسنل را انتخاب کن."
            return

        month = self.root.ids.date.text[:7]

        person = self.db.execute(
            "SELECT name,kind,rate1,rate2 FROM staff WHERE id=?",
            (sid,)
        ).fetchone()

        name, kind, r1, r2 = person
        works = self.db.execute(
            "SELECT shift,units FROM work WHERE staff=? AND substr(date,1,7)=?",
            (sid, month)
        ).fetchall()

        gross = 0
        meal = 0

        for shift, units in works:
            if kind == "ساعتی":
                rate = r1 if shift == "شیفت اول" else r2
                gross += units * rate
                meal += units / (8 if shift == "شیفت اول" else 6)
            else:
                gross += units * r1
                meal += units

        totals = {
            "برداشت صندوق": 0,
            "مساعده": 0,
            "پاداش": 0,
            "جریمه": 0
        }

        rows = self.db.execute(
            "SELECT kind,amount FROM items WHERE staff=? AND substr(date,1,7)=?",
            (sid, month)
        ).fetchall()

        for k, amount in rows:
            totals[k] += amount

        meal *= 150000

        net = (
            gross + totals["پاداش"]
            - totals["جریمه"]
            - meal
            - totals["مساعده"]
            - totals["برداشت صندوق"]
        )

        self.root.ids.result.text = (
            f"{name}\n"
            f"حقوق: {gross:,.0f}\n"
            f"بن غذا: {meal:,.0f}\n"
            f"برداشت: {totals['برداشت صندوق']:,.0f}\n"
            f"مساعده: {totals['مساعده']:,.0f}\n"
            f"پاداش: {totals['پاداش']:,.0f}\n"
            f"جریمه: {totals['جریمه']:,.0f}\n"
            f"خالص پرداختی: {net:,.0f} تومان"
        )


if name == "main":
    PayrollApp().run()