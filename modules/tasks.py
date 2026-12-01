import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database.db_connection import get_connection


def show_tasks(root, username, back_callback):
    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Task Management")
    root.geometry("1100x700")

    selected_task_id = None
    customer_map = {}
    employee_map = {}

    title_label = tk.Label(
        root,
        text="Task Management",
        font=("Arial", 22, "bold"),
        fg="#5B2C83"
    )
    title_label.pack(pady=12)

    form_frame = tk.LabelFrame(
        root,
        text="Task Details",
        font=("Arial", 11, "bold"),
        padx=15,
        pady=12
    )
    form_frame.pack(fill="x", padx=20, pady=8)

    tk.Label(form_frame, text="Customer:").grid(
        row=0, column=0, padx=8, pady=7, sticky="w"
    )
    customer_combo = ttk.Combobox(
        form_frame, width=27, state="readonly"
    )
    customer_combo.grid(row=0, column=1, padx=8, pady=7)

    tk.Label(form_frame, text="Employee:").grid(
        row=0, column=2, padx=8, pady=7, sticky="w"
    )
    employee_combo = ttk.Combobox(
        form_frame, width=27, state="readonly"
    )
    employee_combo.grid(row=0, column=3, padx=8, pady=7)

    tk.Label(form_frame, text="Task Title:").grid(
        row=1, column=0, padx=8, pady=7, sticky="w"
    )
    title_entry = tk.Entry(form_frame, width=30)
    title_entry.grid(row=1, column=1, padx=8, pady=7)

    tk.Label(form_frame, text="Due Date (YYYY-MM-DD):").grid(
        row=1, column=2, padx=8, pady=7, sticky="w"
    )
    due_date_entry = tk.Entry(form_frame, width=30)
    due_date_entry.grid(row=1, column=3, padx=8, pady=7)

    tk.Label(form_frame, text="Description:").grid(
        row=2, column=0, padx=8, pady=7, sticky="nw"
    )
    description_text = tk.Text(form_frame, width=30, height=4)
    description_text.grid(row=2, column=1, padx=8, pady=7)

    tk.Label(form_frame, text="Status:").grid(
        row=2, column=2, padx=8, pady=7, sticky="w"
    )
    status_combo = ttk.Combobox(
        form_frame,
        values=["Pending", "In Progress", "Completed"],
        width=27,
        state="readonly"
    )
    status_combo.grid(row=2, column=3, padx=8, pady=7)
    status_combo.set("Pending")

    def load_dropdowns():
        nonlocal customer_map, employee_map

        connection = get_connection()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to the database."
            )
            return

        try:
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT customer_id, customer_name "
                "FROM customers ORDER BY customer_name"
            )
            customers = cursor.fetchall()

            customer_map = {
                f"{row['customer_id']} - {row['customer_name']}":
                    row["customer_id"]
                for row in customers
            }
            customer_combo["values"] = [""] + list(customer_map.keys())

            cursor.execute(
                "SELECT employee_id, employee_name "
                "FROM employees ORDER BY employee_name"
            )
            employees = cursor.fetchall()

            employee_map = {
                f"{row['employee_id']} - {row['employee_name']}":
                    row["employee_id"]
                for row in employees
            }
            employee_combo["values"] = [""] + list(employee_map.keys())

            customer_combo.set("")
            employee_combo.set("")

        except Exception as error:
            messagebox.showerror("Error", str(error))
        finally:
            cursor.close()
            connection.close()

    def clear_fields():
        nonlocal selected_task_id
        selected_task_id = None

        customer_combo.set("")
        employee_combo.set("")
        title_entry.delete(0, tk.END)
        due_date_entry.delete(0, tk.END)
        description_text.delete("1.0", tk.END)
        status_combo.set("Pending")

        for item in task_table.selection():
            task_table.selection_remove(item)

    def refresh_tasks():
        for item in task_table.get_children():
            task_table.delete(item)

        connection = get_connection()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to the database."
            )
            return

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    t.task_id,
                    t.customer_id,
                    t.employee_id,
                    c.customer_name,
                    e.employee_name,
                    t.task_title,
                    t.description,
                    t.due_date,
                    t.status
                FROM tasks t
                LEFT JOIN customers c
                    ON t.customer_id = c.customer_id
                LEFT JOIN employees e
                    ON t.employee_id = e.employee_id
                ORDER BY t.task_id DESC
            """
            cursor.execute(query)

            for row in cursor.fetchall():
                due_date = (
                    row["due_date"].strftime("%Y-%m-%d")
                    if row["due_date"] else ""
                )

                task_table.insert(
                    "",
                    tk.END,
                    values=(
                        row["task_id"],
                        row["customer_name"] or "",
                        row["employee_name"] or "",
                        row["task_title"],
                        row["description"] or "",
                        due_date,
                        row["status"]
                    )
                )

        except Exception as error:
            messagebox.showerror("Error", str(error))
        finally:
            cursor.close()
            connection.close()

    def add_task():
        task_title = title_entry.get().strip()
        due_date = due_date_entry.get().strip()
        description = description_text.get("1.0", tk.END).strip()
        status = status_combo.get()

        if not task_title:
            messagebox.showwarning(
                "Validation", "Please enter a task title."
            )
            return

        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Enter the due date in YYYY-MM-DD format."
                )
                return

        customer_id = customer_map.get(customer_combo.get())
        employee_id = employee_map.get(employee_combo.get())

        connection = get_connection()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to the database."
            )
            return

        cursor = None
        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO tasks
                (customer_id, employee_id, task_title,
                 description, due_date, status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                query,
                (
                    customer_id,
                    employee_id,
                    task_title,
                    description or None,
                    due_date or None,
                    status
                )
            )

            connection.commit()
            messagebox.showinfo("Success", "Task added successfully.")
            clear_fields()
            refresh_tasks()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Error", str(error))
        finally:
            if cursor:
                cursor.close()
            connection.close()

    def update_task():
        if selected_task_id is None:
            messagebox.showwarning(
                "Select Task", "Please select a task to update."
            )
            return

        task_title = title_entry.get().strip()
        due_date = due_date_entry.get().strip()
        description = description_text.get("1.0", tk.END).strip()
        status = status_combo.get()

        if not task_title:
            messagebox.showwarning(
                "Validation", "Please enter a task title."
            )
            return

        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Enter the due date in YYYY-MM-DD format."
                )
                return

        customer_id = customer_map.get(customer_combo.get())
        employee_id = employee_map.get(employee_combo.get())

        connection = get_connection()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to the database."
            )
            return

        cursor = None
        try:
            cursor = connection.cursor()

            query = """
                UPDATE tasks
                SET customer_id = %s,
                    employee_id = %s,
                    task_title = %s,
                    description = %s,
                    due_date = %s,
                    status = %s
                WHERE task_id = %s
            """
            cursor.execute(
                query,
                (
                    customer_id,
                    employee_id,
                    task_title,
                    description or None,
                    due_date or None,
                    status,
                    selected_task_id
                )
            )

            connection.commit()
            messagebox.showinfo("Success", "Task updated successfully.")
            clear_fields()
            refresh_tasks()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Error", str(error))
        finally:
            if cursor:
                cursor.close()
            connection.close()

    def delete_task():
        if selected_task_id is None:
            messagebox.showwarning(
                "Select Task", "Please select a task to delete."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete", "Are you sure you want to delete this task?"
        )
        if not confirm:
            return

        connection = get_connection()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to the database."
            )
            return

        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM tasks WHERE task_id = %s",
                (selected_task_id,)
            )
            connection.commit()

            messagebox.showinfo("Success", "Task deleted successfully.")
            clear_fields()
            refresh_tasks()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Error", str(error))
        finally:
            if cursor:
                cursor.close()
            connection.close()

    def select_task(event):
        nonlocal selected_task_id

        selected = task_table.selection()
        if not selected:
            return

        values = task_table.item(selected[0], "values")
        selected_task_id = int(values[0])

        customer_name = values[1]
        employee_name = values[2]

        customer_combo.set("")
        employee_combo.set("")

        for display, customer_id in customer_map.items():
            if display.endswith(" - " + customer_name):
                customer_combo.set(display)
                break

        for display, employee_id in employee_map.items():
            if display.endswith(" - " + employee_name):
                employee_combo.set(display)
                break

        title_entry.delete(0, tk.END)
        title_entry.insert(0, values[3])

        description_text.delete("1.0", tk.END)
        description_text.insert("1.0", values[4])

        due_date_entry.delete(0, tk.END)
        due_date_entry.insert(0, values[5])

        status_combo.set(values[6])

    button_frame = tk.Frame(root)
    button_frame.pack(pady=8)

    tk.Button(
        button_frame, text="Add Task", width=14,
        bg="#5B2C83", fg="white", command=add_task
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        button_frame, text="Update Task", width=14,
        bg="#2874A6", fg="white", command=update_task
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        button_frame, text="Delete Task", width=14,
        bg="#C0392B", fg="white", command=delete_task
    ).grid(row=0, column=2, padx=5)

    tk.Button(
        button_frame, text="Clear", width=14,
        command=clear_fields
    ).grid(row=0, column=3, padx=5)

    tk.Button(
        button_frame, text="Refresh", width=14,
        command=refresh_tasks
    ).grid(row=0, column=4, padx=5)

    table_frame = tk.Frame(root)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = (
        "Task ID", "Customer", "Employee", "Task Title",
        "Description", "Due Date", "Status"
    )

    task_table = ttk.Treeview(
        table_frame, columns=columns, show="headings", height=12
    )

    widths = [65, 120, 120, 150, 220, 100, 100]

    for column, width in zip(columns, widths):
        task_table.heading(column, text=column)
        task_table.column(column, width=width, anchor="center")

    scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=task_table.yview
    )
    task_table.configure(yscrollcommand=scrollbar.set)

    task_table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    task_table.bind("<<TreeviewSelect>>", select_task)

    bottom_frame = tk.Frame(root)
    bottom_frame.pack(pady=10)

    tk.Button(
        bottom_frame,
        text="Back to Dashboard",
        width=20,
        bg="#555555",
        fg="white",
        command=back_callback
    ).pack()

    load_dropdowns()
    refresh_tasks()