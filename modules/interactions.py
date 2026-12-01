
import tkinter as tk
from tkinter import ttk, messagebox
from database.db_connection import get_connection
from datetime import datetime


def show_interactions(root, username, back_callback):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Customer Interactions")
    root.geometry("1150x700")
    root.resizable(True, True)

    selected_interaction_id = None

    tk.Label(
        root,
        text="CUSTOMER INTERACTIONS",
        font=("Arial", 20, "bold"),
        fg="#35205D"
    ).pack(pady=15)

    # Interaction form
    form = tk.Frame(root)
    form.pack(pady=10)

    tk.Label(form, text="Customer").grid(
        row=0, column=0, padx=10, pady=8
    )

    customer_combo = ttk.Combobox(
        form, width=28, state="readonly"
    )
    customer_combo.grid(row=0, column=1, padx=10, pady=8)

    tk.Label(form, text="Employee").grid(
        row=1, column=0, padx=10, pady=8
    )

    employee_combo = ttk.Combobox(
        form, width=28, state="readonly"
    )
    employee_combo.grid(row=1, column=1, padx=10, pady=8)

    tk.Label(form, text="Interaction Type").grid(
        row=0, column=2, padx=10, pady=8
    )

    type_combo = ttk.Combobox(
        form,
        values=["Call", "Email", "Meeting", "Other"],
        width=28,
        state="readonly"
    )
    type_combo.grid(row=0, column=3, padx=10, pady=8)

    tk.Label(form, text="Date (YYYY-MM-DD HH:MM)").grid(
        row=1, column=2, padx=10, pady=8
    )

    date_entry = ttk.Entry(form, width=30)
    date_entry.grid(row=1, column=3, padx=10, pady=8)
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))

    tk.Label(form, text="Notes").grid(
        row=2, column=0, padx=10, pady=8
    )

    notes_entry = ttk.Entry(form, width=75)
    notes_entry.grid(
        row=2, column=1, columnspan=3,
        padx=10, pady=8
    )

    # Table
    columns = (
        "ID", "Customer", "Employee",
        "Type", "Date", "Notes"
    )

    table = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=13
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=170, anchor="center")

    # Load dropdown values
    def load_dropdowns():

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
                SELECT customer_id, customer_name
                FROM customers
                ORDER BY customer_name
            """)

            customer_combo["values"] = [
                f"{row[0]} - {row[1]}"
                for row in cursor.fetchall()
            ]

            cursor.execute("""
                SELECT employee_id, employee_name
                FROM employees
                ORDER BY employee_name
            """)

            employee_combo["values"] = [
                f"{row[0]} - {row[1]}"
                for row in cursor.fetchall()
            ]

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Clear form
    def clear_fields():

        nonlocal selected_interaction_id
        selected_interaction_id = None

        customer_combo.set("")
        employee_combo.set("")
        type_combo.set("")

        date_entry.delete(0, tk.END)
        date_entry.insert(
            0, datetime.now().strftime("%Y-%m-%d %H:%M")
        )

        notes_entry.delete(0, tk.END)

        table.selection_remove(table.selection())

    # Refresh interaction records
    def refresh_interactions():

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
                SELECT i.interaction_id,
                       c.customer_name,
                       COALESCE(e.employee_name, 'Not Assigned'),
                       i.interaction_type,
                       i.interaction_date,
                       i.notes
                FROM interactions i
                JOIN customers c
                    ON i.customer_id = c.customer_id
                LEFT JOIN employees e
                    ON i.employee_id = e.employee_id
                ORDER BY i.interaction_id DESC
            """)

            for row in cursor.fetchall():
                table.insert("", tk.END, values=row)

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Add interaction
    def add_interaction():

        customer = customer_combo.get()
        employee = employee_combo.get()
        interaction_type = type_combo.get()
        interaction_date = date_entry.get().strip()
        notes = notes_entry.get().strip()

        if not customer or not interaction_type:
            messagebox.showwarning(
                "Required Details",
                "Please select a customer and interaction type."
            )
            return

        try:
            customer_id = int(customer.split(" - ", 1)[0])

            employee_id = (
                int(employee.split(" - ", 1)[0])
                if employee else None
            )

            parsed_date = datetime.strptime(
                interaction_date, "%Y-%m-%d %H:%M"
            )

        except ValueError:
            messagebox.showwarning(
                "Invalid Details",
                "Enter date in YYYY-MM-DD HH:MM format."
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
                INSERT INTO interactions
                (customer_id, employee_id, interaction_type,
                 interaction_date, notes)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                customer_id,
                employee_id,
                interaction_type,
                parsed_date,
                notes
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Interaction recorded successfully!"
            )

            clear_fields()
            refresh_interactions()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Select interaction
    def select_interaction(event):

        nonlocal selected_interaction_id

        selected = table.selection()

        if not selected:
            return

        values = table.item(selected[0], "values")
        selected_interaction_id = values[0]

        customer_combo.set("")
        employee_combo.set("")

        customer_name = values[1]
        employee_name = values[2]

        for item in customer_combo["values"]:
            if item.split(" - ", 1)[1] == customer_name:
                customer_combo.set(item)
                break

        for item in employee_combo["values"]:
            if item.split(" - ", 1)[1] == employee_name:
                employee_combo.set(item)
                break

        type_combo.set(values[3])

        date_entry.delete(0, tk.END)
        date_entry.insert(0, str(values[4])[:16])

        notes_entry.delete(0, tk.END)
        notes_entry.insert(0, values[5] or "")

    # Update interaction
    def update_interaction():

        if selected_interaction_id is None:
            messagebox.showwarning(
                "Select Interaction",
                "Please select an interaction from the table."
            )
            return

        customer = customer_combo.get()
        employee = employee_combo.get()
        interaction_type = type_combo.get()

        if not customer or not interaction_type:
            messagebox.showwarning(
                "Required Details",
                "Please select a customer and interaction type."
            )
            return

        try:
            customer_id = int(customer.split(" - ", 1)[0])

            employee_id = (
                int(employee.split(" - ", 1)[0])
                if employee else None
            )

            parsed_date = datetime.strptime(
                date_entry.get().strip(),
                "%Y-%m-%d %H:%M"
            )

        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter date in YYYY-MM-DD HH:MM format."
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
                UPDATE interactions
                SET customer_id=%s,
                    employee_id=%s,
                    interaction_type=%s,
                    interaction_date=%s,
                    notes=%s
                WHERE interaction_id=%s
            """, (
                customer_id,
                employee_id,
                interaction_type,
                parsed_date,
                notes_entry.get().strip(),
                selected_interaction_id
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Interaction updated successfully!"
            )

            clear_fields()
            refresh_interactions()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Delete interaction
    def delete_interaction():

        if selected_interaction_id is None:
            messagebox.showwarning(
                "Select Interaction",
                "Please select an interaction from the table."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this interaction?"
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
                "DELETE FROM interactions WHERE interaction_id=%s",
                (selected_interaction_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Interaction deleted successfully!"
            )

            clear_fields()
            refresh_interactions()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    table.bind(
        "<<TreeviewSelect>>",
        select_interaction
    )

    # Buttons
    buttons = tk.Frame(root)
    buttons.pack(pady=12)

    ttk.Button(
        buttons, text="Add Interaction",
        command=add_interaction
    ).grid(row=0, column=0, padx=5)

    ttk.Button(
        buttons, text="Update Interaction",
        command=update_interaction
    ).grid(row=0, column=1, padx=5)

    ttk.Button(
        buttons, text="Delete Interaction",
        command=delete_interaction
    ).grid(row=0, column=2, padx=5)

    ttk.Button(
        buttons, text="Clear",
        command=clear_fields
    ).grid(row=0, column=3, padx=5)

    ttk.Button(
        buttons, text="Refresh",
        command=refresh_interactions
    ).grid(row=0, column=4, padx=5)

    ttk.Button(
        buttons, text="Back to Dashboard",
        command=back_callback
    ).grid(row=0, column=5, padx=5)

    table.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    load_dropdowns()
    refresh_interactions()
