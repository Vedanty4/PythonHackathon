
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date, timedelta
from decimal import Decimal, InvalidOperation
import json
import csv
import os


FILE_NAME = "subscriptions.json"


class SubscriptionTracker:

    def __init__(self, root):
        self.root = root
        self.root.title("Subscription Renewal and Reminder Tracker")
        self.root.geometry("1100x720")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f1f5f9")

        self.subscriptions = []
        self.load_data()

        self.create_styles()
        self.create_header()
        self.create_dashboard()
        self.create_tabs()

        self.refresh_all()

    # ---------------- STYLES ----------------

    def create_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#1e293b",
            rowheight=30,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#dbeafe",
            foreground="#172554",
            font=("Arial", 10, "bold")
        )

        style.configure(
            "TNotebook.Tab",
            padding=[18, 10],
            font=("Arial", 10, "bold")
        )

    # ---------------- DATA STORAGE ----------------

    def load_data(self):
        if os.path.exists(FILE_NAME):
            try:
                with open(FILE_NAME, "r") as file:
                    data = json.load(file)
                    if isinstance(data, list):
                        self.subscriptions = data
            except (json.JSONDecodeError, OSError):
                messagebox.showwarning(
                    "Warning",
                    "Could not load subscription data."
                )

    def save_data(self):
        try:
            with open(FILE_NAME, "w") as file:
                json.dump(self.subscriptions, file, indent=4)
        except OSError as e:
            messagebox.showerror("Save Error", str(e))

    # ---------------- HEADER ----------------

    def create_header(self):
        header = tk.Frame(
            self.root,
            bg="#172554",
            height=90
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="SUBSCRIPTION RENEWAL TRACKER",
            font=("Arial", 21, "bold"),
            bg="#172554",
            fg="white"
        ).pack(pady=(17, 3))

        tk.Label(
            header,
            text="Manage subscriptions, renewals and spending",
            font=("Arial", 10),
            bg="#172554",
            fg="#bfdbfe"
        ).pack()

    # ---------------- DASHBOARD ----------------

    def create_dashboard(self):
        frame = tk.Frame(self.root, bg="#f1f5f9")
        frame.pack(fill="x", padx=20, pady=15)

        self.total_label = self.create_stat_card(
            frame, "Total Subscriptions", "0", "#2563eb"
        )

        self.upcoming_label = self.create_stat_card(
            frame, "Upcoming Renewals", "0", "#ea580c"
        )

        self.monthly_label = self.create_stat_card(
            frame, "Monthly Spending", "₹0.00", "#059669"
        )

        self.annual_label = self.create_stat_card(
            frame, "Annual Spending", "₹0.00", "#7c3aed"
        )

    def create_stat_card(self, parent, title, value, color):
        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#e2e8f0",
            highlightthickness=1
        )
        card.pack(side="left", fill="both", expand=True, padx=6)

        tk.Label(
            card,
            text=title,
            font=("Arial", 10),
            bg="white",
            fg="#64748b"
        ).pack(pady=(13, 5))

        label = tk.Label(
            card,
            text=value,
            font=("Arial", 17, "bold"),
            bg="white",
            fg=color
        )
        label.pack(pady=(0, 13))

        return label

    # ---------------- TABS ----------------

    def create_tabs(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.add_tab = tk.Frame(self.notebook, bg="white")
        self.view_tab = tk.Frame(self.notebook, bg="white")
        self.reminder_tab = tk.Frame(self.notebook, bg="white")
        self.summary_tab = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.add_tab, text="Add Subscription")
        self.notebook.add(self.view_tab, text="All Subscriptions")
        self.notebook.add(self.reminder_tab, text="Renewal Reminders")
        self.notebook.add(self.summary_tab, text="Spending Summary")

        self.create_add_form()
        self.create_subscription_table()
        self.create_reminder_tab()
        self.create_summary_tab()

    # ---------------- ADD SUBSCRIPTION ----------------

    def create_add_form(self):
        tk.Label(
            self.add_tab,
            text="Register New Subscription",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#172554"
        ).pack(pady=20)

        form = tk.Frame(self.add_tab, bg="white")
        form.pack(pady=10)

        self.name_var = tk.StringVar()
        self.owner_var = tk.StringVar()
        self.cost_var = tk.StringVar()
        self.cycle_var = tk.StringVar(value="Monthly")
        self.date_var = tk.StringVar()

        fields = [
            ("Subscription Name", self.name_var),
            ("Owner Name", self.owner_var),
            ("Cost (₹) - Optional", self.cost_var),
            ("Renewal Date (YYYY-MM-DD)", self.date_var)
        ]

        for i, (label, variable) in enumerate(fields):
            tk.Label(
                form,
                text=label,
                font=("Arial", 11, "bold"),
                bg="white"
            ).grid(
                row=i, column=0, padx=20, pady=13, sticky="w"
            )

            tk.Entry(
                form,
                textvariable=variable,
                width=32,
                font=("Arial", 11),
                relief="solid",
                bd=1
            ).grid(
                row=i, column=1, padx=20, pady=13
            )

        tk.Label(
            form,
            text="Billing Cycle",
            font=("Arial", 11, "bold"),
            bg="white"
        ).grid(row=4, column=0, padx=20, pady=13, sticky="w")

        ttk.Combobox(
            form,
            textvariable=self.cycle_var,
            values=["Monthly", "Annual"],
            state="readonly",
            width=29
        ).grid(row=4, column=1, padx=20, pady=13)

        tk.Button(
            self.add_tab,
            text=" + ADD SUBSCRIPTION",
            bg="#2563eb",
            fg="white",
            font=("Arial", 11, "bold"),
            width=25,
            pady=10,
            cursor="hand2",
            command=self.add_subscription
        ).pack(pady=25)

    def add_subscription(self):
        name = self.name_var.get().strip()
        owner = self.owner_var.get().strip()
        cost_input = self.cost_var.get().strip()
        cycle = self.cycle_var.get()
        date_input = self.date_var.get().strip()

        if not name or not owner:
            messagebox.showerror(
                "Input Error",
                "Subscription name and owner are required!"
            )
            return

        # Validate billing cycle
        if cycle not in ["Monthly", "Annual"]:
            messagebox.showerror(
                "Input Error", "Select a valid billing cycle."
            )
            return

        # Validate cost
        if cost_input == "":
            cost = None
        else:
            try:
                amount = Decimal(cost_input)

                if not amount.is_finite() or amount < 0:
                    raise InvalidOperation

                cost = str(amount)

            except InvalidOperation:
                messagebox.showerror(
                    "Invalid Cost",
                    "Enter a valid non-negative cost."
                )
                return

        # Validate date
        try:
            renewal = datetime.strptime(
                date_input, "%Y-%m-%d"
            ).date()
        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Enter a valid date in YYYY-MM-DD format."
            )
            return

        # Duplicate detection
        for s in self.subscriptions:
            if (
                s["name"].strip().casefold() == name.casefold()
                and s["owner"].strip().casefold() == owner.casefold()
            ):
                messagebox.showwarning(
                    "Duplicate Subscription",
                    "This subscription already exists for this owner!"
                )
                return

        subscription = {
            "name": name,
            "owner": owner,
            "cost": cost,
            "cycle": cycle.lower(),
            "renewal_date": renewal.isoformat()
        }

        self.subscriptions.append(subscription)
        self.save_data()
        self.refresh_all()

        messagebox.showinfo(
            "Success",
            "Subscription registered successfully!"
        )

        self.name_var.set("")
        self.owner_var.set("")
        self.cost_var.set("")
        self.cycle_var.set("Monthly")
        self.date_var.set("")

    # ---------------- SUBSCRIPTION TABLE ----------------

    def create_subscription_table(self):
        tk.Label(
            self.view_tab,
            text="All Registered Subscriptions",
            font=("Arial", 17, "bold"),
            bg="white",
            fg="#172554"
        ).pack(pady=15)

        columns = (
            "Name", "Owner", "Cost",
            "Cycle", "Renewal Date"
        )

        container = tk.Frame(self.view_tab, bg="white")
        container.pack(fill="both", expand=True, padx=15, pady=10)

        self.tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Button(
            self.view_tab,
            text="DELETE SELECTED",
            bg="#dc2626",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.delete_subscription
        ).pack(pady=12)

        tk.Button(
            self.view_tab,
            text="EXPORT RENEWAL CALENDAR (CSV)",
            bg="#059669",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.export_calendar
        ).pack(pady=(0, 15))

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        sorted_items = sorted(
            enumerate(self.subscriptions),
            key=lambda x: x[1]["renewal_date"]
        )

        for original_index, s in sorted_items:
            cost = (
                f"₹{s['cost']}" if s["cost"] is not None
                else "Unknown"
            )

            self.tree.insert(
                "",
                "end",
                iid=str(original_index),
                values=(
                    s["name"],
                    s["owner"],
                    cost,
                    s["cycle"].capitalize(),
                    s["renewal_date"]
                )
            )

    def delete_subscription(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Record",
                "Please select a subscription to delete."
            )
            return

        index = int(selected[0])

        if messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this subscription?"
        ):
            self.subscriptions.pop(index)
            self.save_data()
            self.refresh_all()

            messagebox.showinfo(
                "Deleted",
                "Subscription deleted successfully!"
            )

    # ---------------- RENEWAL REMINDERS ----------------

    def create_reminder_tab(self):
        tk.Label(
            self.reminder_tab,
            text="Upcoming Renewal Reminders",
            font=("Arial", 17, "bold"),
            bg="white",
            fg="#172554"
        ).pack(pady=20)

        control = tk.Frame(self.reminder_tab, bg="white")
        control.pack(pady=10)

        tk.Label(
            control,
            text="Reminder period (days):",
            font=("Arial", 11),
            bg="white"
        ).pack(side="left", padx=10)

        self.days_var = tk.StringVar(value="30")

        tk.Entry(
            control,
            textvariable=self.days_var,
            width=10
        ).pack(side="left", padx=10)

        tk.Button(
            control,
            text="CHECK RENEWALS",
            bg="#ea580c",
            fg="white",
            command=self.show_reminders
        ).pack(side="left", padx=10)

        self.reminder_list = tk.Listbox(
            self.reminder_tab,
            font=("Arial", 11),
            height=13,
            width=100,
            relief="solid",
            bd=1
        )
        self.reminder_list.pack(
            fill="both", expand=True, padx=20, pady=20
        )

    def show_reminders(self):
        try:
            days = int(self.days_var.get())

            if days < 0 or days > 3650:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Enter a number between 0 and 3650."
            )
            return

        self.reminder_list.delete(0, tk.END)

        today = date.today()
        deadline = today + timedelta(days=days)

        found = False

        for s in sorted(
            self.subscriptions,
            key=lambda x: x["renewal_date"]
        ):
            renewal = date.fromisoformat(s["renewal_date"])

            if today <= renewal <= deadline:
                found = True
                remaining = (renewal - today).days

                if remaining == 0:
                    status = "RENEWAL TODAY!"
                else:
                    status = f"{remaining} days remaining"

                self.reminder_list.insert(
                    tk.END,
                    f"{s['name']} | Owner: {s['owner']} | "
                    f"Renewal: {renewal} | {status}"
                )

        if not found:
            self.reminder_list.insert(
                tk.END,
                "No upcoming renewals found."
            )

    # ---------------- SPENDING SUMMARY ----------------

    def create_summary_tab(self):
        tk.Label(
            self.summary_tab,
            text="Subscription Spending Summary",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#172554"
        ).pack(pady=20)

        self.summary_text = tk.Text(
            self.summary_tab,
            height=20,
            width=90,
            font=("Consolas", 11),
            relief="solid",
            bd=1
        )
        self.summary_text.pack(
            fill="both", expand=True, padx=25, pady=15
        )
        self.summary_text.config(state="disabled")

    def calculate_costs(self):
        monthly = Decimal("0")
        annual = Decimal("0")
        unknown = 0

        details = []

        for s in self.subscriptions:

            if s["cost"] is None:
                unknown += 1
                continue

            cost = Decimal(str(s["cost"]))

            if s["cycle"] == "monthly":
                monthly_cost = cost
                annual_cost = cost * 12
            else:
                monthly_cost = cost / 12
                annual_cost = cost

            monthly += monthly_cost
            annual += annual_cost

            details.append(
                f"{s['name']} ({s['owner']})\n"
                f"  Monthly: ₹{monthly_cost:.2f} | "
                f"Annual: ₹{annual_cost:.2f}\n"
            )

        return monthly, annual, unknown, details

    def refresh_summary(self):
        monthly, annual, unknown, details = self.calculate_costs()

        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", tk.END)

        self.summary_text.insert(
            tk.END, "SUBSCRIPTION SPENDING REPORT\n"
        )
        self.summary_text.insert(tk.END, "=" * 65 + "\n\n")

        for detail in details:
            self.summary_text.insert(tk.END, detail + "\n")

        self.summary_text.insert(
            tk.END,
            "\n" + "=" * 65 + "\n"
        )
        self.summary_text.insert(
            tk.END,
            f"Total Monthly Spending: ₹{monthly:.2f}\n"
        )
        self.summary_text.insert(
            tk.END,
            f"Total Annual Spending: ₹{annual:.2f}\n"
        )
        self.summary_text.insert(
            tk.END,
            f"Subscriptions with unknown cost: {unknown}\n"
        )

        self.summary_text.config(state="disabled")

    # ---------------- DUPLICATE CHECK ----------------

    def find_duplicates(self):
        seen = set()
        duplicates = []

        for s in self.subscriptions:
            key = (
                s["name"].strip().casefold(),
                s["owner"].strip().casefold()
            )

            if key in seen:
                duplicates.append(
                    f"{s['name']} - Owner: {s['owner']}"
                )
            else:
                seen.add(key)

        if duplicates:
            messagebox.showwarning(
                "Duplicate Subscriptions",
                "\n".join(duplicates)
            )
        else:
            messagebox.showinfo(
                "Duplicate Check",
                "No duplicate subscriptions found!"
            )

    # ---------------- CSV EXPORT ----------------

    def export_calendar(self):
        if not self.subscriptions:
            messagebox.showwarning(
                "No Data",
                "There are no subscriptions to export."
            )
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="renewal_calendar.csv"
        )

        if not filename:
            return

        try:
            with open(
                filename, "w", newline="", encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Subscription Name",
                    "Owner",
                    "Cost",
                    "Billing Cycle",
                    "Renewal Date"
                ])

                for s in sorted(
                    self.subscriptions,
                    key=lambda x: x["renewal_date"]
                ):
                    writer.writerow([
                        s["name"],
                        s["owner"],
                        s["cost"] if s["cost"] is not None
                        else "Unknown",
                        s["cycle"],
                        s["renewal_date"]
                    ])

            messagebox.showinfo(
                "Export Successful",
                "Renewal calendar exported successfully!"
            )

        except OSError as e:
            messagebox.showerror("Export Error", str(e))

    # ---------------- REFRESH DASHBOARD ----------------

    def refresh_all(self):
        today = date.today()
        deadline = today + timedelta(days=30)

        upcoming = sum(
            1 for s in self.subscriptions
            if today <= date.fromisoformat(s["renewal_date"]) <= deadline
        )

        monthly, annual, unknown, details = self.calculate_costs()

        self.total_label.config(
            text=str(len(self.subscriptions))
        )
        self.upcoming_label.config(text=str(upcoming))
        self.monthly_label.config(
            text=f"₹{monthly:.2f}"
        )
        self.annual_label.config(
            text=f"₹{annual:.2f}"
        )

        self.refresh_table()
        self.refresh_summary()
        self.show_reminders()


# ---------------- MAIN PROGRAM ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = SubscriptionTracker(root)
    root.mainloop()
