
import tkinter as tk
from tkinter import ttk, messagebox

from database.db_connection import get_connection


def get_report_data():
    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        queries = {
            "customers": "SELECT COUNT(*) FROM customers",
            "employees": "SELECT COUNT(*) FROM employees",
            "products": "SELECT COUNT(*) FROM products",
            "sales": "SELECT COUNT(*) FROM sales",
            "revenue": "SELECT COALESCE(SUM(total_amount), 0) FROM sales",
            "interactions": "SELECT COUNT(*) FROM interactions",
            "pending_tasks": """
                SELECT COUNT(*) FROM tasks
                WHERE status IN ('Pending', 'In Progress')
            """,
            "completed_tasks": """
                SELECT COUNT(*) FROM tasks
                WHERE status = 'Completed'
            """
        }

        data = {}

        for key, query in queries.items():
            cursor.execute(query)
            data[key] = cursor.fetchone()[0]

        return data

    except Exception as error:
        messagebox.showerror("Reports Error", str(error))
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def show_reports(root, username, back_callback):
    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Reports")
    root.geometry("1100x700")

    header = tk.Frame(root, bg="#5B2C83", height=90)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="CRM REPORTS",
        font=("Arial", 22, "bold"),
        bg="#5B2C83",
        fg="white"
    ).pack(pady=25)

    tk.Label(
        root,
        text=f"Business Overview | Welcome, {username}",
        font=("Arial", 13),
        fg="#444444"
    ).pack(pady=20)

    data = get_report_data()

    if data is None:
        tk.Label(
            root,
            text="Unable to load reports. Please check your database connection.",
            font=("Arial", 12),
            fg="red"
        ).pack(pady=30)

    else:
        reports_frame = tk.Frame(root)
        reports_frame.pack(pady=20)

        report_items = [
            ("Total Customers", data["customers"]),
            ("Total Employees", data["employees"]),
            ("Total Products", data["products"]),
            ("Total Sales", data["sales"]),
            ("Total Revenue", f"₹ {float(data['revenue']):,.2f}"),
            ("Total Interactions", data["interactions"]),
            ("Pending / In Progress Tasks", data["pending_tasks"]),
            ("Completed Tasks", data["completed_tasks"])
        ]

        for index, (label, value) in enumerate(report_items):
            row = index // 4
            column = index % 4

            card = tk.Frame(
                reports_frame,
                bg="#F0EAF5",
                padx=20,
                pady=25,
                relief="ridge",
                bd=1,
                width=230,
                height=120
            )
            card.grid(row=row, column=column, padx=10, pady=12)
            card.pack_propagate(False)

            tk.Label(
                card,
                text=str(value),
                font=("Arial", 19, "bold"),
                bg="#F0EAF5",
                fg="#5B2C83"
            ).pack(pady=(10, 8))

            tk.Label(
                card,
                text=label,
                font=("Arial", 10, "bold"),
                bg="#F0EAF5",
                fg="#333333",
                wraplength=190
            ).pack()

    tk.Button(
        root,
        text="Refresh Reports",
        font=("Arial", 11, "bold"),
        width=18,
        bg="#5B2C83",
        fg="white",
        command=lambda: show_reports(root, username, back_callback)
    ).pack(pady=15)

    tk.Button(
        root,
        text="Back to Dashboard",
        font=("Arial", 11, "bold"),
        width=20,
        bg="#777777",
        fg="white",
        command=back_callback
    ).pack(pady=10)
