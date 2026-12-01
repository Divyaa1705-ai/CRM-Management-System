
import tkinter as tk
from tkinter import ttk, messagebox

from database.db_connection import get_connection

from modules.customers import show_customers
from modules.employees import show_employees
from modules.products import show_products
from modules.sales import show_sales
from modules.interactions import show_interactions
from modules.tasks import show_tasks
from modules.reports import show_reports


def get_dashboard_data():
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
            "sales": "SELECT COUNT(*) FROM sales"
        }

        data = {}

        for key, query in queries.items():
            cursor.execute(query)
            data[key] = cursor.fetchone()[0]

        return data

    except Exception as error:
        messagebox.showerror("Dashboard Error", str(error))
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def show_dashboard(root, username, logout_callback):
    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM Management System")
    root.geometry("1100x700")

    header = tk.Frame(root, bg="#5B2C83", height=100)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="CRM MANAGEMENT SYSTEM",
        font=("Arial", 22, "bold"),
        bg="#5B2C83",
        fg="white"
    ).pack(pady=(15, 5))

    tk.Label(
        header,
        text=f"Welcome, {username}",
        font=("Arial", 11),
        bg="#5B2C83",
        fg="white"
    ).pack()

    stats_frame = tk.Frame(root)
    stats_frame.pack(pady=25)

    dashboard_data = get_dashboard_data()

    if dashboard_data:
        stats = [
            ("Total Customers", dashboard_data["customers"]),
            ("Total Employees", dashboard_data["employees"]),
            ("Total Products", dashboard_data["products"]),
            ("Total Sales", dashboard_data["sales"])
        ]

        for index, (label, value) in enumerate(stats):
            card = tk.Frame(
                stats_frame,
                bg="#F0EAF5",
                padx=25,
                pady=15,
                relief="ridge",
                bd=1
            )
            card.grid(row=0, column=index, padx=12)

            tk.Label(
                card,
                text=str(value),
                font=("Arial", 22, "bold"),
                bg="#F0EAF5",
                fg="#5B2C83"
            ).pack()

            tk.Label(
                card,
                text=label,
                font=("Arial", 10),
                bg="#F0EAF5"
            ).pack()

    tk.Label(
        root,
        text="CRM Modules",
        font=("Arial", 18, "bold"),
        fg="#333333"
    ).pack(pady=10)

    modules_frame = tk.Frame(root)
    modules_frame.pack(pady=10)

    def open_module(module_function):
        module_function(
            root,
            username,
            lambda: show_dashboard(root, username, logout_callback)
        )

    modules = [
        ("Customers", show_customers),
        ("Employees", show_employees),
        ("Products", show_products),
        ("Sales", show_sales),
        ("Interactions", show_interactions),
        ("Tasks", show_tasks),
        ("Reports", show_reports)
    ]

    for index, (module_name, module_function) in enumerate(modules):
        row = index // 3
        column = index % 3

        tk.Button(
            modules_frame,
            text=module_name,
            font=("Arial", 13, "bold"),
            width=22,
            height=3,
            bg="#5B2C83",
            fg="white",
            activebackground="#7D3C98",
            activeforeground="white",
            command=lambda function=module_function:
                open_module(function)
        ).grid(row=row, column=column, padx=18, pady=12)

    tk.Button(
        root,
        text="Logout",
        font=("Arial", 11, "bold"),
        width=15,
        bg="#C0392B",
        fg="white",
        command=logout_callback
    ).pack(pady=15)
