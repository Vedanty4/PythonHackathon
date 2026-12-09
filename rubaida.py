import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import calendar
import csv

subscriptions = []


# Normalize subscription name
def normalize_name(name):
    return "".join(name.lower().split())


# Add months to a date
def add_months(original_date, months):

    month = original_date.month - 1 + months
    year = original_date.year + month // 12
    month = month % 12 + 1

    day = min(
        original_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day)


# Calculate next renewal date
def calculate_next_renewal(renewal_date, cycle):

    if cycle == "Monthly":
        months = 1

    elif cycle == "Quarterly":
        months = 3

    else:
        months = 12

    today = date.today()
    next_date = renewal_date

    while next_date < today:
        next_date = add_months(next_date, months)

    return next_date


# Register subscription
def register_subscription():

    name = name_entry.get().strip()
    owner = owner_entry.get().strip()
    cost_input = cost_entry.get().strip()
    cycle = cycle_combo.get()
    renewal_input = date_entry.get().strip()

    if not name or not owner or not cost_input or not cycle or not renewal_input:
        messagebox.showerror("Error", "Please fill all fields!")
        return

    try:
        cost = float(cost_input)

        if cost < 0:
            messagebox.showerror("Error", "Cost cannot be negative!")
            return

    except ValueError:
        messagebox.showerror("Error", "Enter a valid cost!")
        return

    try:
        renewal_date = datetime.strptime(
            renewal_input, "%d-%m-%Y"
        ).date()

    except ValueError:
        messagebox.showerror(
            "Error",
            "Invalid date! Use DD-MM-YYYY."
        )
        return

    # Check duplicates using normalized name and owner
    normalized_name = normalize_name(name)
    normalized_owner = normalize_name(owner)

    for sub in subscriptions:

        if (
            normalize_name(sub["name"]) == normalized_name
            and normalize_name(sub["owner"]) == normalized_owner
        ):

            messagebox.showwarning(
                "Duplicate",
                "This subscription already exists for this owner!"
            )
            return

    # Calculate next renewal date
    next_renewal = calculate_next_renewal(
        renewal_date, cycle
    )

    subscription = {
        "name": name,
        "owner": owner,
        "cost": cost,
        "cycle": cycle,
        "renewal_date": renewal_date,
        "next_renewal": next_renewal
    }

    subscriptions.append(subscription)

    messagebox.showinfo(
        "Success",
        "Subscription registered successfully!"
    )

    clear_fields()
    display_subscriptions()


# Clear input fields
def clear_fields():

    name_entry.delete(0, tk.END)
    owner_entry.delete(0, tk.END)
    cost_entry.delete(0, tk.END)
    cycle_combo.set("")
    date_entry.delete(0, tk.END)


# Display subscriptions
def display_subscriptions():

    for item in table.get_children():
        table.delete(item)

    for sub in subscriptions:

        table.insert(
            "",
            tk.END,
            values=(
                sub["name"],
                sub["owner"],
                sub["cost"],
                sub["cycle"],
                sub["renewal_date"],
                sub["next_renewal"]
            )
        )


# Check upcoming renewals
def renewal_reminders():

    try:
        days = int(days_entry.get())

        if days < 0:
            messagebox.showerror(
                "Error",
                "Days cannot be negative!"
            )
            return

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter a valid number of days!"
        )
        return

    today = date.today()
    upcoming = []

    for sub in subscriptions:

        remaining = (
            sub["next_renewal"] - today
        ).days

        if 0 <= remaining <= days:

            upcoming.append(
                f'{sub["name"]} - Owner: {sub["owner"]}\n'
                f'Renewal Date: {sub["next_renewal"]}\n'
                f'Days Remaining: {remaining}\n'
            )

    if upcoming:

        messagebox.showinfo(
            "Upcoming Renewals",
            "\n".join(upcoming)
        )

    else:

        messagebox.showinfo(
            "Reminders",
            "No upcoming renewals found."
        )


# Calculate monthly and annual costs
def calculate_costs():

    monthly_total = 0
    annual_total = 0

    owner_costs = {}

    for sub in subscriptions:

        if sub["cycle"] == "Monthly":
            monthly_cost = sub["cost"]

        elif sub["cycle"] == "Quarterly":
            monthly_cost = sub["cost"] / 3

        else:
            monthly_cost = sub["cost"] / 12

        annual_cost = monthly_cost * 12

        monthly_total += monthly_cost
        annual_total += annual_cost

        owner = sub["owner"]

        if owner not in owner_costs:
            owner_costs[owner] = 0

        owner_costs[owner] += monthly_cost

    result = (
        f"Total Monthly Cost: ₹{monthly_total:.2f}\n"
        f"Total Annual Cost: ₹{annual_total:.2f}\n\n"
        "MONTHLY COST BY OWNER:\n"
    )

    for owner, cost in owner_costs.items():

        result += f"\n{owner}: ₹{cost:.2f}"

    messagebox.showinfo(
        "Spending Summary",
        result
    )


# Export renewal calendar
def export_calendar():

    if not subscriptions:

        messagebox.showwarning(
            "Warning",
            "No subscriptions to export!"
        )
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not file_path:
        return

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Subscription Name",
            "Owner",
            "Cost",
            "Billing Cycle",
            "Original Renewal Date",
            "Next Renewal Date"
        ])

        for sub in subscriptions:

            writer.writerow([
                sub["name"],
                sub["owner"],
                sub["cost"],
                sub["cycle"],
                sub["renewal_date"],
                sub["next_renewal"]
            ])

    messagebox.showinfo(
        "Success",
        "Renewal calendar exported successfully!"
    )


# Main Window
root = tk.Tk()

root.title(
    "Subscription Renewal and Reminder Tracker"
)

root.geometry("1100x700")

root.configure(bg="#f0f4f8")


# Heading
heading = tk.Label(
    root,
    text="Subscription Renewal and Reminder Tracker",
    font=("Arial", 20, "bold"),
    bg="#f0f4f8",
    fg="#243b55"
)

heading.pack(pady=15)


# Input Frame
input_frame = tk.LabelFrame(
    root,
    text="Register Subscription",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    padx=20,
    pady=15
)

input_frame.pack(
    padx=20,
    pady=10,
    fill="x"
)


# Subscription Name
tk.Label(
    input_frame,
    text="Subscription Name:",
    bg="#f0f4f8"
).grid(row=0, column=0, padx=10, pady=8)

name_entry = tk.Entry(
    input_frame,
    width=25
)

name_entry.grid(
    row=0,
    column=1,
    padx=10,
    pady=8
)


# Owner
tk.Label(
    input_frame,
    text="Owner:",
    bg="#f0f4f8"
).grid(row=0, column=2, padx=10, pady=8)

owner_entry = tk.Entry(
    input_frame,
    width=25
)

owner_entry.grid(
    row=0,
    column=3,
    padx=10,
    pady=8
)


# Cost
tk.Label(
    input_frame,
    text="Cost (₹):",
    bg="#f0f4f8"
).grid(row=1, column=0, padx=10, pady=8)

cost_entry = tk.Entry(
    input_frame,
    width=25
)

cost_entry.grid(
    row=1,
    column=1,
    padx=10,
    pady=8
)


# Billing Cycle
tk.Label(
    input_frame,
    text="Billing Cycle:",
    bg="#f0f4f8"
).grid(row=1, column=2, padx=10, pady=8)

cycle_combo = ttk.Combobox(
    input_frame,
    values=["Monthly", "Quarterly", "Annual"],
    width=22,
    state="readonly"
)

cycle_combo.grid(
    row=1,
    column=3,
    padx=10,
    pady=8
)


# Renewal Date
tk.Label(
    input_frame,
    text="Renewal Date (DD-MM-YYYY):",
    bg="#f0f4f8"
).grid(row=2, column=0, padx=10, pady=8)

date_entry = tk.Entry(
    input_frame,
    width=25
)

date_entry.grid(
    row=2,
    column=1,
    padx=10,
    pady=8
)


# Register Button
tk.Button(
    input_frame,
    text="Register Subscription",
    command=register_subscription,
    bg="#243b55",
    fg="white",
    width=22
).grid(
    row=2,
    column=3,
    padx=10,
    pady=10
)


# Subscription Table
table_frame = tk.LabelFrame(
    root,
    text="Registered Subscriptions",
    font=("Arial", 12, "bold"),
    bg="#f0f4f8",
    padx=10,
    pady=10
)

table_frame.pack(
    padx=20,
    pady=10,
    fill="both",
    expand=True
)


columns = (
    "Name",
    "Owner",
    "Cost",
    "Cycle",
    "Renewal Date",
    "Next Renewal"
)

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=10
)

for col in columns:

    table.heading(
        col,
        text=col
    )

    table.column(
        col,
        width=155,
        anchor="center"
    )

table.pack(
    fill="both",
    expand=True
)


# Action Frame
action_frame = tk.Frame(
    root,
    bg="#f0f4f8"
)

action_frame.pack(pady=15)


# Reminder Days
tk.Label(
    action_frame,
    text="Reminder Days:",
    bg="#f0f4f8"
).grid(row=0, column=0, padx=5)

days_entry = tk.Entry(
    action_frame,
    width=10
)

days_entry.grid(
    row=0,
    column=1,
    padx=5
)


# Renewal Button
tk.Button(
    action_frame,
    text="Check Renewals",
    command=renewal_reminders,
    bg="#e09f3e",
    fg="white",
    width=16
).grid(
    row=0,
    column=2,
    padx=8
)


# Calculate Button
tk.Button(
    action_frame,
    text="Calculate Costs",
    command=calculate_costs,
    bg="#2a9d8f",
    fg="white",
    width=16
).grid(
    row=0,
    column=3,
    padx=8
)


# Export Button
tk.Button(
    action_frame,
    text="Export Calendar",
    command=export_calendar,
    bg="#457b9d",
    fg="white",
    width=16
).grid(
    row=0,
    column=4,
    padx=8
)


# Clear Button
tk.Button(
    action_frame,
    text="Clear Fields",
    command=clear_fields,
    bg="#6c757d",
    fg="white",
    width=12
).grid(
    row=0,
    column=5,
    padx=8
)


# Run Application
root.mainloop()