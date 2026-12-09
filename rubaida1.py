import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date, timedelta, time, timezone
from zoneinfo import ZoneInfo
import calendar
import csv
import json
import os
import uuid

DATA_FILE = "subscriptions.json"

subscriptions = []
plan_changes = []
notified = set()


# ---------------- DATA STORAGE ----------------

def save_data():
    data = {
        "subscriptions": subscriptions,
        "plan_changes": plan_changes
    }

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def load_data():
    global subscriptions, plan_changes

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)

            subscriptions = data.get("subscriptions", [])
            plan_changes = data.get("plan_changes", [])

        except (json.JSONDecodeError, OSError):
            messagebox.showerror("Error", "Could not load saved data.")


# ---------------- RECURRENCE ENGINE ----------------

def normalize_name(name):
    return "".join(name.lower().split())


def cycle_months(cycle):
    return {
        "Monthly": 1,
        "Quarterly": 3,
        "Annual": 12
    }[cycle]


def add_months(original_date, months):
    month_index = original_date.month - 1 + months

    year = original_date.year + month_index // 12
    month = month_index % 12 + 1

    last_day = calendar.monthrange(year, month)[1]

    # Preserve month-end recurrence
    if original_date.day == calendar.monthrange(
        original_date.year, original_date.month
    )[1]:
        day = last_day
    else:
        day = min(original_date.day, last_day)

    return date(year, month, day)


def next_renewal(start_date, cycle):
    months = cycle_months(cycle)

    today = date.today()
    renewal = start_date

    while renewal < today:
        renewal = add_months(renewal, months)

    return renewal


def recurrence_dates(start_date, cycle, end_date):
    dates = []
    current = start_date
    months = cycle_months(cycle)

    while current <= end_date:
        dates.append(current)
        current = add_months(current, months)

    return dates


# ---------------- TIME ZONE ----------------

def get_local_time(renewal_date, timezone_name):

    zone = ZoneInfo(timezone_name)

    local_datetime = datetime.combine(
        renewal_date,
        time(9, 0)
    ).replace(tzinfo=zone)

    return local_datetime


# ---------------- REGISTER SUBSCRIPTION ----------------

def register_subscription():

    name = name_entry.get().strip()
    owner = owner_entry.get().strip()
    cost_text = cost_entry.get().strip()
    cycle = cycle_combo.get()
    renewal_text = date_entry.get().strip()
    timezone_name = timezone_entry.get().strip()

    trial_text = trial_entry.get().strip()

    if not all([
        name, owner, cost_text, cycle,
        renewal_text, timezone_name
    ]):
        messagebox.showerror("Error", "Fill all required fields.")
        return

    try:
        cost = float(cost_text)

        if cost <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror("Error", "Enter a valid positive cost.")
        return

    try:
        renewal_date = datetime.strptime(
            renewal_text, "%d-%m-%Y"
        ).date()

        ZoneInfo(timezone_name)

    except Exception:
        messagebox.showerror(
            "Error",
            "Invalid date or time zone."
        )
        return

    # Trial-to-paid conversion
    if trial_text:
        try:
            trial_end = datetime.strptime(
                trial_text, "%d-%m-%Y"
            ).date()

        except ValueError:
            messagebox.showerror(
                "Error",
                "Invalid trial end date."
            )
            return

        if trial_end < renewal_date:
            messagebox.showerror(
                "Error",
                "Trial end date cannot be before the initial date."
            )
            return

        paid_start = trial_end + timedelta(days=1)

    else:
        trial_end = None
        paid_start = renewal_date

    # Duplicate detection
    for sub in subscriptions:

        if (
            normalize_name(sub["name"]) == normalize_name(name)
            and normalize_name(sub["owner"]) == normalize_name(owner)
        ):
            messagebox.showwarning(
                "Duplicate",
                "This subscription already exists for this owner."
            )
            return

    subscription = {
        "id": str(uuid.uuid4()),
        "name": name,
        "owner": owner,
        "cost": cost,
        "cycle": cycle,
        "renewal_date": renewal_date.isoformat(),
        "trial_end": trial_end.isoformat() if trial_end else None,
        "paid_start": paid_start.isoformat(),
        "timezone": timezone_name
    }

    subscriptions.append(subscription)

    save_data()
    display_subscriptions()
    clear_fields()

    messagebox.showinfo(
        "Success",
        "Subscription registered successfully!"
    )


# ---------------- DISPLAY SUBSCRIPTIONS ----------------

def display_subscriptions():

    for item in table.get_children():
        table.delete(item)

    for sub in subscriptions:

        start = date.fromisoformat(sub["paid_start"])

        renewal = next_renewal(start, sub["cycle"])

        status = "Trial" if sub["trial_end"] else "Paid"

        table.insert(
            "",
            tk.END,
            values=(
                sub["name"],
                sub["owner"],
                sub["cost"],
                sub["cycle"],
                renewal,
                status,
                sub["timezone"]
            )
        )


def clear_fields():

    for entry in [
        name_entry,
        owner_entry,
        cost_entry,
        date_entry,
        trial_entry
    ]:
        entry.delete(0, tk.END)

    cycle_combo.set("")


# ---------------- REMINDER SCHEDULER ----------------

def check_reminders():

    today = date.today()

    try:
        reminder_days = int(days_entry.get())
    except ValueError:
        reminder_days = 7

    for sub in subscriptions:

        renewal = next_renewal(
            date.fromisoformat(sub["paid_start"]),
            sub["cycle"]
        )

        remaining = (renewal - today).days

        if 0 <= remaining <= reminder_days:

            key = f'{sub["id"]}_{renewal}'

            if key not in notified:

                notified.add(key)

                messagebox.showinfo(
                    "Subscription Reminder",
                    f'Subscription: {sub["name"]}\n'
                    f'Owner: {sub["owner"]}\n'
                    f'Renewal: {renewal}\n'
                    f'Days remaining: {remaining}'
                )

    root.after(60000, check_reminders)


def manual_reminders():

    try:
        days = int(days_entry.get())

        if days < 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter a valid non-negative number of days."
        )
        return

    today = date.today()
    results = []

    for sub in subscriptions:

        renewal = next_renewal(
            date.fromisoformat(sub["paid_start"]),
            sub["cycle"]
        )

        remaining = (renewal - today).days

        if 0 <= remaining <= days:

            results.append(
                f'{sub["name"]} ({sub["owner"]})\n'
                f'Renewal: {renewal}\n'
                f'Days remaining: {remaining}'
            )

    if results:
        messagebox.showinfo(
            "Upcoming Renewals",
            "\n\n".join(results)
        )
    else:
        messagebox.showinfo(
            "Reminders",
            "No upcoming renewals."
        )


# ---------------- MONTHLY COST ----------------

def monthly_cost(sub):

    cost = sub["cost"]

    if sub["cycle"] == "Monthly":
        return cost

    elif sub["cycle"] == "Quarterly":
        return cost / 3

    return cost / 12


# ---------------- COST SUMMARY ----------------

def calculate_costs():

    owner_costs = {}
    total_monthly = 0

    for sub in subscriptions:

        amount = monthly_cost(sub)

        owner = sub["owner"]

        owner_costs[owner] = (
            owner_costs.get(owner, 0) + amount
        )

        total_monthly += amount

    result = "MONTHLY COST BY OWNER\n\n"

    for owner, amount in owner_costs.items():

        result += f"{owner}: ₹{amount:.2f}\n"

    result += (
        f"\nTotal Monthly Cost: ₹{total_monthly:.2f}"
        f"\nAnnualized Cost: ₹{total_monthly * 12:.2f}"
    )

    messagebox.showinfo("Cost Summary", result)


# ---------------- TRIAL CONVERSION ----------------

def convert_trial():

    name = name_entry.get().strip()
    owner = owner_entry.get().strip()

    for sub in subscriptions:

        if (
            normalize_name(sub["name"]) == normalize_name(name)
            and normalize_name(sub["owner"]) == normalize_name(owner)
        ):

            if not sub["trial_end"]:
                messagebox.showwarning(
                    "Warning",
                    "This subscription is not a trial."
                )
                return

            sub["paid_start"] = (
                date.fromisoformat(sub["trial_end"])
                + timedelta(days=1)
            ).isoformat()

            save_data()
            display_subscriptions()

            messagebox.showinfo(
                "Success",
                "Trial converted to paid subscription."
            )
            return

    messagebox.showerror(
        "Error",
        "Subscription not found."
    )


# ---------------- MID-CYCLE PLAN CHANGE ----------------

def change_plan():

    name = change_name_entry.get().strip()
    owner = change_owner_entry.get().strip()

    try:
        new_cost = float(change_cost_entry.get())
        effective_date = datetime.strptime(
            change_date_entry.get(), "%d-%m-%Y"
        ).date()

        if new_cost <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter valid cost and date."
        )
        return

    new_cycle = change_cycle_combo.get()

    if not new_cycle:
        messagebox.showerror(
            "Error",
            "Select a new billing cycle."
        )
        return

    for sub in subscriptions:

        if (
            normalize_name(sub["name"]) == normalize_name(name)
            and normalize_name(sub["owner"]) == normalize_name(owner)
        ):

            old_cost = sub["cost"]
            old_cycle = sub["cycle"]

            old_start = date.fromisoformat(sub["paid_start"])

            old_end = next_renewal(
                old_start, old_cycle
            )

            if not (old_start < effective_date < old_end):
                messagebox.showerror(
                    "Error",
                    "Plan change date must be inside the current billing cycle."
                )
                return

            total_days = (old_end - old_start).days
            remaining_days = (old_end - effective_date).days

            old_daily = old_cost / total_days

            new_period_days = (
                add_months(
                    effective_date,
                    cycle_months(new_cycle)
                ) - effective_date
            ).days

            new_daily = new_cost / new_period_days

            # Proration: unused old-plan credit versus new-plan charge
            adjustment = (
                new_daily - old_daily
            ) * remaining_days

            plan_changes.append({
                "subscription_id": sub["id"],
                "date": effective_date.isoformat(),
                "adjustment": round(adjustment, 2)
            })

            sub["cost"] = new_cost
            sub["cycle"] = new_cycle
            sub["paid_start"] = effective_date.isoformat()

            save_data()
            display_subscriptions()

            messagebox.showinfo(
                "Plan Changed",
                f"Old Plan: {old_cycle}\n"
                f"New Plan: {new_cycle}\n"
                f"Proration Adjustment: ₹{adjustment:.2f}\n\n"
                "Positive amount = additional charge.\n"
                "Negative amount = credit."
            )
            return

    messagebox.showerror(
        "Error",
        "Subscription not found."
    )


# ---------------- 24 MONTH FORECAST ----------------

def forecast_costs():

    today = date.today()

    forecast = []

    for i in range(24):

        month_date = add_months(
            date(today.year, today.month, 1), i
        )

        month_start = month_date

        month_end = add_months(month_start, 1)

        total = 0

        for sub in subscriptions:

            cycle = sub["cycle"]
            cost = sub["cost"]

            start = date.fromisoformat(sub["paid_start"])

            renewal_dates = recurrence_dates(
                start,
                cycle,
                month_end
            )

            for renewal in renewal_dates:

                if month_start <= renewal < month_end:
                    total += cost

        # Add plan-change proration adjustments
        for change in plan_changes:

            change_date = date.fromisoformat(change["date"])

            if month_start <= change_date < month_end:
                total += change["adjustment"]

        forecast.append(
            (month_start.strftime("%B %Y"), total)
        )

    result = "24-MONTH COST FORECAST\n\n"

    for month, amount in forecast:
        result += f"{month}: ₹{amount:.2f}\n"

    grand_total = sum(amount for _, amount in forecast)

    result += f"\n24-Month Total: ₹{grand_total:.2f}"

    messagebox.showinfo(
        "Cost Forecast",
        result
    )


# ---------------- ICS EXPORT ----------------

def export_ics():

    if not subscriptions:
        messagebox.showwarning(
            "Warning",
            "No subscriptions available."
        )
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".ics",
        filetypes=[("Calendar Files", "*.ics")]
    )

    if not path:
        return

    today = date.today()
    end_date = add_months(today, 24)

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Subscription Tracker//EN",
        "CALSCALE:GREGORIAN"
    ]

    expected_events = 0

    for sub in subscriptions:

        start = date.fromisoformat(sub["paid_start"])

        dates = recurrence_dates(
            start,
            sub["cycle"],
            end_date
        )

        for renewal in dates:

            if renewal < today:
                continue

            local_dt = get_local_time(
                renewal,
                sub["timezone"]
            )

            utc_dt = local_dt.astimezone(
                timezone.utc
            )

            uid = str(uuid.uuid4())

            event = [
                "BEGIN:VEVENT",
                f"UID:{uid}",
                f"DTSTAMP:{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
                f"DTSTART:{utc_dt.strftime('%Y%m%dT%H%M%SZ')}",
                f"SUMMARY:{sub['name']} Renewal",
                f"DESCRIPTION:Owner - {sub['owner']} | Cost - {sub['cost']}",
                "END:VEVENT"
            ]

            lines.extend(event)
            expected_events += 1

    lines.append("END:VCALENDAR")

    with open(path, "w", encoding="utf-8", newline="\r\n") as file:
        file.write("\r\n".join(lines) + "\r\n")

    # Re-parse exported calendar and validate
    try:

        with open(path, "r", encoding="utf-8") as file:
            content = file.read()

        parsed_events = content.count("BEGIN:VEVENT")
        parsed_end_events = content.count("END:VEVENT")

        if (
            "BEGIN:VCALENDAR" not in content
            or "END:VCALENDAR" not in content
            or parsed_events != expected_events
            or parsed_end_events != expected_events
        ):
            raise ValueError("Calendar validation failed.")

        # Validate each event's required fields
        event_blocks = content.split("BEGIN:VEVENT")[1:]

        for block in event_blocks:

            if (
                "UID:" not in block
                or "DTSTART:" not in block
                or "SUMMARY:" not in block
                or "END:VEVENT" not in block
            ):
                raise ValueError("Invalid calendar event.")

            start_line = next(
                line for line in block.splitlines()
                if line.startswith("DTSTART:")
            )

            datetime.strptime(
                start_line.split(":", 1)[1].strip(),
                "%Y%m%dT%H%M%SZ"
            )

        messagebox.showinfo(
            "ICS Export Successful",
            f"Calendar exported and validated!\n"
            f"Total events: {parsed_events}"
        )

    except Exception as error:

        messagebox.showerror(
            "Validation Error",
            str(error)
        )


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()

root.title("Advanced Subscription Renewal Tracker")
root.geometry("1150x850")
root.configure(bg="#f0f4f8")


heading = tk.Label(
    root,
    text="Subscription Renewal and Reminder Tracker",
    font=("Arial", 20, "bold"),
    bg="#f0f4f8",
    fg="#243b55"
)

heading.pack(pady=15)


# Registration frame

input_frame = tk.LabelFrame(
    root,
    text="Register Subscription",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    padx=15,
    pady=12
)

input_frame.pack(fill="x", padx=20, pady=10)


def add_field(label, row, column):

    tk.Label(
        input_frame,
        text=label,
        bg="#f0f4f8"
    ).grid(row=row, column=column, padx=8, pady=6, sticky="w")


add_field("Subscription Name:", 0, 0)
name_entry = tk.Entry(input_frame, width=23)
name_entry.grid(row=0, column=1)

add_field("Owner:", 0, 2)
owner_entry = tk.Entry(input_frame, width=23)
owner_entry.grid(row=0, column=3)

add_field("Cost (₹):", 1, 0)
cost_entry = tk.Entry(input_frame, width=23)
cost_entry.grid(row=1, column=1)

add_field("Billing Cycle:", 1, 2)
cycle_combo = ttk.Combobox(
    input_frame,
    values=["Monthly", "Quarterly", "Annual"],
    state="readonly",
    width=20
)
cycle_combo.grid(row=1, column=3)

add_field("Renewal Date (DD-MM-YYYY):", 2, 0)
date_entry = tk.Entry(input_frame, width=23)
date_entry.grid(row=2, column=1)

add_field("Time Zone:", 2, 2)
timezone_entry = tk.Entry(input_frame, width=23)
timezone_entry.insert(0, "Asia/Kolkata")
timezone_entry.grid(row=2, column=3)

add_field("Trial End Date (Optional):", 3, 0)
trial_entry = tk.Entry(input_frame, width=23)
trial_entry.grid(row=3, column=1)


tk.Button(
    input_frame,
    text="Register Subscription",
    command=register_subscription,
    bg="#243b55",
    fg="white",
    width=22
).grid(row=3, column=3, pady=8)


# Subscription table

table_frame = tk.LabelFrame(
    root,
    text="Subscription Details",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    padx=10,
    pady=10
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)


columns = (
    "Name",
    "Owner",
    "Cost",
    "Cycle",
    "Next Renewal",
    "Status",
    "Time Zone"
)

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=8
)

for col in columns:

    table.heading(col, text=col)
    table.column(col, width=140, anchor="center")

table.pack(fill="both", expand=True)


# Reminder frame

reminder_frame = tk.Frame(
    root,
    bg="#f0f4f8"
)

reminder_frame.pack(pady=8)

tk.Label(
    reminder_frame,
    text="Reminder Days:",
    bg="#f0f4f8"
).grid(row=0, column=0, padx=5)

days_entry = tk.Entry(reminder_frame, width=8)
days_entry.insert(0, "7")
days_entry.grid(row=0, column=1, padx=5)


tk.Button(
    reminder_frame,
    text="Check Reminders",
    command=manual_reminders,
    bg="#e09f3e",
    fg="white"
).grid(row=0, column=2, padx=5)

tk.Button(
    reminder_frame,
    text="Calculate Costs",
    command=calculate_costs,
    bg="#2a9d8f",
    fg="white"
).grid(row=0, column=3, padx=5)

tk.Button(
    reminder_frame,
    text="24-Month Forecast",
    command=forecast_costs,
    bg="#457b9d",
    fg="white"
).grid(row=0, column=4, padx=5)

tk.Button(
    reminder_frame,
    text="Export ICS",
    command=export_ics,
    bg="#6a4c93",
    fg="white"
).grid(row=0, column=5, padx=5)


# Plan change frame

change_frame = tk.LabelFrame(
    root,
    text="Mid-Cycle Plan Change",
    font=("Arial", 11, "bold"),
    bg="#f0f4f8",
    padx=10,
    pady=10
)

change_frame.pack(fill="x", padx=20, pady=8)


tk.Label(
    change_frame,
    text="Subscription:",
    bg="#f0f4f8"
).grid(row=0, column=0, padx=5)

change_name_entry = tk.Entry(change_frame, width=16)
change_name_entry.grid(row=0, column=1)

tk.Label(
    change_frame,
    text="Owner:",
    bg="#f0f4f8"
).grid(row=0, column=2, padx=5)

change_owner_entry = tk.Entry(change_frame, width=16)
change_owner_entry.grid(row=0, column=3)

tk.Label(
    change_frame,
    text="New Cost:",
    bg="#f0f4f8"
).grid(row=1, column=0, padx=5)

change_cost_entry = tk.Entry(change_frame, width=16)
change_cost_entry.grid(row=1, column=1)

tk.Label(
    change_frame,
    text="New Cycle:",
    bg="#f0f4f8"
).grid(row=1, column=2, padx=5)

change_cycle_combo = ttk.Combobox(
    change_frame,
    values=["Monthly", "Quarterly", "Annual"],
    state="readonly",
    width=13
)

change_cycle_combo.grid(row=1, column=3)

tk.Label(
    change_frame,
    text="Effective Date (DD-MM-YYYY):",
    bg="#f0f4f8"
).grid(row=2, column=0, padx=5)

change_date_entry = tk.Entry(change_frame, width=16)
change_date_entry.grid(row=2, column=1)


tk.Button(
    change_frame,
    text="Apply Plan Change",
    command=change_plan,
    bg="#e76f51",
    fg="white"
).grid(row=2, column=3, padx=5)


# Trial conversion button

tk.Button(
    root,
    text="Convert Trial to Paid",
    command=convert_trial,
    bg="#588157",
    fg="white",
    width=25
).pack(pady=5)


# Other buttons

bottom_frame = tk.Frame(
    root,
    bg="#f0f4f8"
)

bottom_frame.pack(pady=5)

tk.Button(
    bottom_frame,
    text="Clear Registration Fields",
    command=clear_fields,
    width=25
).pack(side="left", padx=10)


# Start application

load_data()
display_subscriptions()

root.after(1000, check_reminders)

root.mainloop()