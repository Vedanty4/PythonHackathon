
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
import json
import csv
import calendar
import os

DATA_FILE = "subscriptions.json"


# ---------------- DATE AND COST FUNCTIONS ----------------

def normalize(value):
    return " ".join(value.casefold().split())


def add_months(d, months):
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def next_renewal(start_date, cycle):
    intervals = {
        "Monthly": 1,
        "Quarterly": 3,
        "Annual": 12
    }

    months = intervals[cycle]
    renewal = start_date
    today = date.today()

    while renewal <= today:
        renewal = add_months(renewal, months)

    return renewal


def monthly_cost(cost, cycle):
    if cost is None:
        return 0.0

    if cycle == "Monthly":
        return cost
    elif cycle == "Quarterly":
        return cost / 3
    elif cycle == "Annual":
        return cost / 12

    return 0.0


# ---------------- MAIN APPLICATION ----------------

class SubscriptionTracker:

    def __init__(self, root):
        self.root = root
        self.root.title("Subscription Renewal and Reminder Tracker")
        self.root.geometry("1150x720")
        self.root.minsize(950, 600)

        self.subscriptions = []
        self.load_data()

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure(
            "Treeview",
            rowheight=28,
            font=("Arial", 10)
        )
        self.style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )

        self.create_header()
        self.create_dashboard()
        self.create_tabs()

        self.refresh_all()

    # ---------------- DATA STORAGE ----------------

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as file:
                    self.subscriptions = json.load(file)
            except (json.JSONDecodeError, OSError):
                self.subscriptions = []

    def save_data(self):
        with open(DATA_FILE, "w") as file:
            json.dump(self.subscriptions, file, indent=4)

    # ---------------- HEADER ----------------

    def create_header(self):
        header = tk.Frame(self.root, bg="#1e293b", height=75)
        header.pack(fill="x")

        tk.Label(
            header,
            text="SUBSCRIPTION TRACKER",
            bg="#1e293b",
            fg="white",
            font=("Arial", 20, "bold")
        ).pack(pady=18)

    # ---------------- DASHBOARD ----------------

    def create_dashboard(self):
        dashboard = tk.Frame(self.root, padx=10, pady=10)
        dashboard.pack(fill="x")

        self.total_label = self.create_stat(
            dashboard, "Total Subscriptions"
        )
        self.monthly_label = self.create_stat(
            dashboard, "Monthly Expense"
        )
        self.annual_label = self.create_stat(
            dashboard, "Annual Expense"
        )
        self.upcoming_label = self.create_stat(
            dashboard, "Upcoming Renewals"
        )

    def create_stat(self, parent, title):
        frame = tk.Frame(
            parent,
            bg="#e2e8f0",
            padx=15,
            pady=12
        )
        frame.pack(side="left", expand=True, fill="x", padx=5)

        tk.Label(
            frame,
            text=title,
            bg="#e2e8f0",
            font=("Arial", 10)
        ).pack()

        value = tk.Label(
            frame,
            text="0",
            bg="#e2e8f0",
            fg="#1e293b",
            font=("Arial", 17, "bold")
        )
        value.pack()

        return value

    # ---------------- TABS ----------------

    def create_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)

        self.add_tab = ttk.Frame(self.tabs)
        self.all_tab = ttk.Frame(self.tabs)
        self.reminder_tab = ttk.Frame(self.tabs)
        self.summary_tab = ttk.Frame(self.tabs)

        self.tabs.add(self.add_tab, text="Add Subscription")
        self.tabs.add(self.all_tab, text="All Subscriptions")
        self.tabs.add(self.reminder_tab, text="Renewal Reminders")
        self.tabs.add(self.summary_tab, text="Spending Summary")

        self.create_add_form()
        self.create_all_table()
        self.create_reminders()
        self.create_summary()

    # ---------------- ADD SUBSCRIPTION ----------------

    def create_add_form(self):
        frame = ttk.LabelFrame(
            self.add_tab,
            text="Subscription Details",
            padding=25
        )
        frame.pack(padx=30, pady=30, fill="x")

        self.name_var = tk.StringVar()
        self.owner_var = tk.StringVar()
        self.cost_var = tk.StringVar()
        self.cycle_var = tk.StringVar(value="Monthly")
        self.date_var = tk.StringVar(value=date.today().isoformat())

        fields = [
            ("Subscription Name", self.name_var),
            ("Owner Name", self.owner_var),
            ("Cost (INR)", self.cost_var),
            ("Renewal Date (YYYY-MM-DD)", self.date_var)
        ]

        for i, (label, variable) in enumerate(fields):
            ttk.Label(frame, text=label).grid(
                row=i, column=0, sticky="w", pady=10
            )
            ttk.Entry(
                frame,
                textvariable=variable,
                width=35
            ).grid(row=i, column=1, pady=10, padx=15)

        ttk.Label(
            frame, text="Billing Cycle"
        ).grid(row=4, column=0, sticky="w", pady=10)

        ttk.Combobox(
            frame,
            textvariable=self.cycle_var,
            values=["Monthly", "Quarterly", "Annual"],
            state="readonly",
            width=32
        ).grid(row=4, column=1, padx=15, pady=10)

        ttk.Button(
            frame,
            text="Add Subscription",
            command=self.add_subscription
        ).grid(row=5, column=1, pady=20, sticky="w")

        ttk.Button(
            frame,
            text="Clear Form",
            command=self.clear_form
        ).grid(row=5, column=1, pady=20, padx=145, sticky="w")

        self.form_title = ttk.Label(
            frame, text="", foreground="green"
        )
        self.form_title.grid(row=6, column=1, sticky="w")

        self.editing_id = None

    def clear_form(self):
        self.name_var.set("")
        self.owner_var.set("")
        self.cost_var.set("")
        self.cycle_var.set("Monthly")
        self.date_var.set(date.today().isoformat())
        self.editing_id = None
        self.form_title.config(text="")

    # ---------------- VALIDATION ----------------

    def validate_form(self):
        name = self.name_var.get().strip()
        owner = self.owner_var.get().strip()
        cost_text = self.cost_var.get().strip()
        date_text = self.date_var.get().strip()
        cycle = self.cycle_var.get()

        if not name or not owner:
            messagebox.showerror(
                "Validation Error",
                "Subscription name and owner are required."
            )
            return None

        try:
            renewal = datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()

            if renewal.isoformat() != date_text:
                raise ValueError()

        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Enter date in YYYY-MM-DD format."
            )
            return None

        if cost_text:
            try:
                cost = float(cost_text)
                if cost < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror(
                    "Invalid Cost",
                    "Enter a valid non-negative cost."
                )
                return None
        else:
            cost = None

        return {
            "name": name,
            "owner": owner,
            "cost": cost,
            "cycle": cycle,
            "renewal_date": renewal.isoformat()
        }

    # ---------------- DUPLICATE CHECK ----------------

    def is_duplicate(self, name, owner):
        for item in self.subscriptions:
            if item.get("id") == self.editing_id:
                continue

            same_name = (
                normalize(item["name"]) == normalize(name)
            )
            same_owner = (
                normalize(item["owner"]) == normalize(owner)
            )

            if same_name and same_owner:
                return True

        return False

    # ---------------- ADD / UPDATE ----------------

    def add_subscription(self):
        data = self.validate_form()

        if data is None:
            return

        if self.is_duplicate(data["name"], data["owner"]):
            messagebox.showwarning(
                "Duplicate Subscription",
                "This subscription already exists for this owner."
            )
            return

        if self.editing_id is not None:
            for item in self.subscriptions:
                if item.get("id") == self.editing_id:
                    item.update(data)
                    break

            messagebox.showinfo(
                "Updated", "Subscription updated successfully."
            )
        else:
            data["id"] = max(
                [item.get("id", 0) for item in self.subscriptions],
                default=0
            ) + 1

            self.subscriptions.append(data)

            messagebox.showinfo(
                "Success", "Subscription added successfully."
            )

        self.save_data()
        self.clear_form()
        self.refresh_all()

    # ---------------- ALL SUBSCRIPTIONS ----------------

    def create_all_table(self):
        frame = ttk.Frame(self.all_tab)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = (
            "ID", "Name", "Owner", "Cost",
            "Cycle", "Original Date", "Next Renewal"
        )

        self.tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame, orient="vertical",
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        buttons = ttk.Frame(self.all_tab)
        buttons.pack(pady=10)

        ttk.Button(
            buttons,
            text="Edit Selected",
            command=self.edit_subscription
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Delete Selected",
            command=self.delete_subscription
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Export CSV",
            command=self.export_csv
        ).pack(side="left", padx=5)

    def get_next_date(self, item):
        original = date.fromisoformat(item["renewal_date"])
        return next_renewal(original, item["cycle"])

    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())

        for item in self.subscriptions:
            next_date = self.get_next_date(item)

            self.tree.insert(
                "",
                "end",
                iid=str(item["id"]),
                values=(
                    item["id"],
                    item["name"],
                    item["owner"],
                    "N/A" if item["cost"] is None else f"₹{item['cost']:.2f}",
                    item["cycle"],
                    item["renewal_date"],
                    next_date.isoformat()
                )
            )

    # ---------------- EDIT ----------------

    def edit_subscription(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select", "Select a subscription first."
            )
            return

        item_id = int(selected[0])

        item = next(
            (x for x in self.subscriptions
             if x["id"] == item_id), None
        )

        if not item:
            return

        self.editing_id = item_id

        self.name_var.set(item["name"])
        self.owner_var.set(item["owner"])
        self.cost_var.set(
            "" if item["cost"] is None else str(item["cost"])
        )
        self.cycle_var.set(item["cycle"])
        self.date_var.set(item["renewal_date"])

        self.form_title.config(
            text="Editing subscription ID: " + str(item_id)
        )

        self.tabs.select(self.add_tab)

    # ---------------- DELETE ----------------

    def delete_subscription(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select", "Select a subscription first."
            )
            return

        if not messagebox.askyesno(
            "Confirm", "Delete selected subscription?"
        ):
            return

        item_id = int(selected[0])

        self.subscriptions = [
            x for x in self.subscriptions
            if x["id"] != item_id
        ]

        self.save_data()
        self.refresh_all()

    # ---------------- REMINDERS ----------------

    def create_reminders(self):
        frame = ttk.Frame(self.reminder_tab, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame, text="Reminder window (days):"
        ).pack(side="left")

        self.reminder_days = tk.IntVar(value=7)

        ttk.Spinbox(
            frame,
            from_=0,
            to=365,
            textvariable=self.reminder_days,
            width=8
        ).pack(side="left", padx=10)

        ttk.Button(
            frame,
            text="Refresh Reminders",
            command=self.refresh_reminders
        ).pack(side="left")

        columns = (
            "Name", "Owner", "Next Renewal", "Days Remaining"
        )

        self.reminder_tree = ttk.Treeview(
            self.reminder_tab,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.reminder_tree.heading(col, text=col)
            self.reminder_tree.column(
                col, width=200, anchor="center"
            )

        self.reminder_tree.pack(
            fill="both", expand=True, padx=15, pady=15
        )

    def refresh_reminders(self):
        self.reminder_tree.delete(
            *self.reminder_tree.get_children()
        )

        today = date.today()

        try:
            days = self.reminder_days.get()
            if days < 0:
                raise ValueError()
        except (ValueError, tk.TclError):
            messagebox.showerror(
                "Invalid", "Enter reminder days from 0 to 365."
            )
            return

        for item in self.subscriptions:
            renewal = self.get_next_date(item)
            remaining = (renewal - today).days

            if remaining <= days:
                self.reminder_tree.insert(
                    "",
                    "end",
                    values=(
                        item["name"],
                        item["owner"],
                        renewal.isoformat(),
                        remaining
                    ),
                    tags=("due",)
                )

        self.reminder_tree.tag_configure(
            "due", foreground="red"
        )

    # ---------------- SPENDING SUMMARY ----------------

    def create_summary(self):
        frame = ttk.Frame(self.summary_tab, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text="Monthly Spending by Owner",
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        self.summary_tree = ttk.Treeview(
            frame,
            columns=("Owner", "Monthly Cost"),
            show="headings"
        )

        self.summary_tree.heading("Owner", text="Owner")
        self.summary_tree.heading(
            "Monthly Cost", text="Monthly Cost (INR)"
        )

        self.summary_tree.column("Owner", width=250)
        self.summary_tree.column(
            "Monthly Cost", width=250, anchor="center"
        )

        self.summary_tree.pack(
            fill="both", expand=True
        )

    def refresh_summary(self):
        self.summary_tree.delete(
            *self.summary_tree.get_children()
        )

        totals = {}

        for item in self.subscriptions:
            owner = item["owner"]
            cost = item["cost"]

            if cost is None:
                continue

            owner_key = normalize(owner)

            if owner_key not in totals:
                totals[owner_key] = {
                    "name": owner,
                    "cost": 0.0
                }

            totals[owner_key]["cost"] += monthly_cost(
                cost, item["cycle"]
            )

        for value in totals.values():
            self.summary_tree.insert(
                "",
                "end",
                values=(
                    value["name"],
                    f"₹{value['cost']:.2f}"
                )
            )

    # ---------------- CSV EXPORT ----------------

    def export_csv(self):
        if not self.subscriptions:
            messagebox.showwarning(
                "Empty", "No subscriptions to export."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "ID", "Name", "Owner", "Cost",
                    "Cycle", "Original Renewal Date",
                    "Next Renewal Date", "Monthly Cost"
                ])

                for item in self.subscriptions:
                    writer.writerow([
                        item["id"],
                        item["name"],
                        item["owner"],
                        item["cost"],
                        item["cycle"],
                        item["renewal_date"],
                        self.get_next_date(item),
                        monthly_cost(
                            item["cost"], item["cycle"]
                        )
                    ])

            messagebox.showinfo(
                "Exported", "CSV exported successfully."
            )

        except OSError as error:
            messagebox.showerror("Export Error", str(error))

    # ---------------- REFRESH ALL ----------------

    def refresh_all(self):
        self.refresh_table()
        self.refresh_reminders()
        self.refresh_summary()

        today = date.today()

        total = len(self.subscriptions)

        monthly = sum(
            monthly_cost(item["cost"], item["cycle"])
            for item in self.subscriptions
            if item["cost"] is not None
        )

        upcoming = sum(
            1 for item in self.subscriptions
            if (self.get_next_date(item) - today).days <= 7
        )

        self.total_label.config(text=str(total))
        self.monthly_label.config(text=f"₹{monthly:.2f}")
        self.annual_label.config(text=f"₹{monthly * 12:.2f}")
        self.upcoming_label.config(text=str(upcoming))


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = SubscriptionTracker(root)
    root.mainloop()
