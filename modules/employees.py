
import tkinter as tk
from tkinter import ttk, messagebox
from database.db_connection import get_connection


def show_employees(root, username, back_callback):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Employee Management")
    root.geometry("1100x700")
    root.resizable(True, True)

    selected_employee_id = None

    # Heading
    tk.Label(
        root,
        text="EMPLOYEE MANAGEMENT",
        font=("Arial", 20, "bold"),
        fg="#35205D"
    ).pack(pady=15)

    # Employee form
    form = tk.Frame(root)
    form.pack(pady=10)

    # Employee Name
    tk.Label(form, text="Employee Name").grid(
        row=0, column=0, padx=10, pady=8
    )
    name_entry = ttk.Entry(form, width=30)
    name_entry.grid(row=0, column=1, padx=10, pady=8)

    # Email
    tk.Label(form, text="Email").grid(
        row=1, column=0, padx=10, pady=8
    )
    email_entry = ttk.Entry(form, width=30)
    email_entry.grid(row=1, column=1, padx=10, pady=8)

    # Phone
    tk.Label(form, text="Phone").grid(
        row=2, column=0, padx=10, pady=8
    )
    phone_entry = ttk.Entry(form, width=30)
    phone_entry.grid(row=2, column=1, padx=10, pady=8)

    # Designation
    tk.Label(form, text="Designation").grid(
        row=0, column=2, padx=10, pady=8
    )
    designation_entry = ttk.Entry(form, width=30)
    designation_entry.grid(row=0, column=3, padx=10, pady=8)

    # Department
    tk.Label(form, text="Department").grid(
        row=1, column=2, padx=10, pady=8
    )
    department_entry = ttk.Entry(form, width=30)
    department_entry.grid(row=1, column=3, padx=10, pady=8)

    # Joining Date
    tk.Label(form, text="Joining Date (YYYY-MM-DD)").grid(
        row=2, column=2, padx=10, pady=8
    )
    joining_entry = ttk.Entry(form, width=30)
    joining_entry.grid(row=2, column=3, padx=10, pady=8)

    # Employee Table
    columns = (
        "ID", "Name", "Email", "Phone",
        "Designation", "Department", "Joining Date"
    )

    table = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=12
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=140, anchor="center")

    def clear_fields():
        nonlocal selected_employee_id

        selected_employee_id = None

        for entry in (
            name_entry,
            email_entry,
            phone_entry,
            designation_entry,
            department_entry,
            joining_entry
        ):
            entry.delete(0, tk.END)

        table.selection_remove(table.selection())

    def refresh_employees():

        table.delete(*table.get_children())

        connection = get_connection()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Unable to connect to MySQL."
            )
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT employee_id, employee_name, email,
                       phone, designation, department, joining_date
                FROM employees
                ORDER BY employee_id DESC
            """)

            for row in cursor.fetchall():
                table.insert("", tk.END, values=row)

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def add_employee():

        name = name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Please enter employee name."
            )
            return

        joining_date = joining_entry.get().strip() or None

        if joining_date:
            try:
                from datetime import date
                date.fromisoformat(joining_date)
            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Enter joining date in YYYY-MM-DD format."
                )
                return

        connection = get_connection()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Unable to connect to MySQL."
            )
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO employees
                (employee_name, email, phone, designation,
                 department, joining_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                name,
                email_entry.get().strip(),
                phone_entry.get().strip(),
                designation_entry.get().strip(),
                department_entry.get().strip(),
                joining_date
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Employee added successfully!"
            )

            clear_fields()
            refresh_employees()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def select_employee(event):

        nonlocal selected_employee_id

        selected = table.selection()

        if not selected:
            return

        values = table.item(selected[0], "values")
        selected_employee_id = values[0]

        entries = (
            name_entry,
            email_entry,
            phone_entry,
            designation_entry,
            department_entry,
            joining_entry
        )

        for entry in entries:
            entry.delete(0, tk.END)

        for entry, value in zip(entries, values[1:]):
            entry.insert(0, value or "")

    def update_employee():

        if selected_employee_id is None:
            messagebox.showwarning(
                "Select Employee",
                "Please select an employee from the table."
            )
            return

        name = name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Employee name is required."
            )
            return

        joining_date = joining_entry.get().strip() or None

        if joining_date:
            try:
                from datetime import date
                date.fromisoformat(joining_date)
            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Enter date in YYYY-MM-DD format."
                )
                return

        connection = get_connection()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Unable to connect to MySQL."
            )
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE employees
                SET employee_name=%s,
                    email=%s,
                    phone=%s,
                    designation=%s,
                    department=%s,
                    joining_date=%s
                WHERE employee_id=%s
            """, (
                name,
                email_entry.get().strip(),
                phone_entry.get().strip(),
                designation_entry.get().strip(),
                department_entry.get().strip(),
                joining_date,
                selected_employee_id
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Employee updated successfully!"
            )

            clear_fields()
            refresh_employees()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def delete_employee():

        if selected_employee_id is None:
            messagebox.showwarning(
                "Select Employee",
                "Please select an employee from the table."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this employee?"
        )

        if not confirm:
            return

        connection = get_connection()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Unable to connect to MySQL."
            )
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM employees WHERE employee_id=%s",
                (selected_employee_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Employee deleted successfully!"
            )

            clear_fields()
            refresh_employees()

        except Exception as error:
            messagebox.showerror(
                "Delete Error",
                "Unable to delete this employee."
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Table selection
    table.bind("<<TreeviewSelect>>", select_employee)

    # Buttons
    buttons = tk.Frame(root)
    buttons.pack(pady=12)

    ttk.Button(
        buttons,
        text="Add Employee",
        command=add_employee
    ).grid(row=0, column=0, padx=5)

    ttk.Button(
        buttons,
        text="Update Employee",
        command=update_employee
    ).grid(row=0, column=1, padx=5)

    ttk.Button(
        buttons,
        text="Delete Employee",
        command=delete_employee
    ).grid(row=0, column=2, padx=5)

    ttk.Button(
        buttons,
        text="Clear",
        command=clear_fields
    ).grid(row=0, column=3, padx=5)

    ttk.Button(
        buttons,
        text="Refresh",
        command=refresh_employees
    ).grid(row=0, column=4, padx=5)

    ttk.Button(
        buttons,
        text="Back to Dashboard",
        command=back_callback
    ).grid(row=0, column=5, padx=5)

    # Display table
    table.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    refresh_employees()
