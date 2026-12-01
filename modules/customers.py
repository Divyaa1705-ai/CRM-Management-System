
import tkinter as tk
from tkinter import ttk, messagebox
from database.db_connection import get_connection


def show_customers(root, username, back_callback):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Customer Management")
    root.geometry("1100x700")
    root.resizable(True, True)

    selected_customer_id = None

    # Heading
    heading = tk.Label(
        root,
        text="CUSTOMER MANAGEMENT",
        font=("Arial", 20, "bold"),
        fg="#35205D"
    )
    heading.pack(pady=15)

    # Customer form
    form = tk.Frame(root)
    form.pack(pady=10)

    # Customer Name
    tk.Label(form, text="Customer Name").grid(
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

    # Address
    tk.Label(form, text="Address").grid(
        row=0, column=2, padx=10, pady=8
    )
    address_entry = ttk.Entry(form, width=30)
    address_entry.grid(row=0, column=3, padx=10, pady=8)

    # Company Name
    tk.Label(form, text="Company Name").grid(
        row=1, column=2, padx=10, pady=8
    )
    company_entry = ttk.Entry(form, width=30)
    company_entry.grid(row=1, column=3, padx=10, pady=8)

    # Customer Table
    columns = (
        "ID", "Name", "Email",
        "Phone", "Address", "Company"
    )

    table = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=12
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=150, anchor="center")

    def clear_fields():
        nonlocal selected_customer_id

        selected_customer_id = None

        for entry in (
            name_entry,
            email_entry,
            phone_entry,
            address_entry,
            company_entry
        ):
            entry.delete(0, tk.END)

        table.selection_remove(table.selection())

    def refresh_customers():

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
                SELECT customer_id, customer_name, email,
                       phone, address, company_name
                FROM customers
                ORDER BY customer_id DESC
            """)

            records = cursor.fetchall()

            for row in records:
                table.insert("", tk.END, values=row)

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def add_customer():

        name = name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Please enter customer name."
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
                INSERT INTO customers
                (customer_name, email, phone, address, company_name)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                name,
                email_entry.get().strip(),
                phone_entry.get().strip(),
                address_entry.get().strip(),
                company_entry.get().strip()
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Customer added successfully!"
            )

            clear_fields()
            refresh_customers()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def select_customer(event):

        nonlocal selected_customer_id

        selected = table.selection()

        if not selected:
            return

        values = table.item(selected[0], "values")

        selected_customer_id = values[0]

        entries = (
            name_entry,
            email_entry,
            phone_entry,
            address_entry,
            company_entry
        )

        for entry in entries:
            entry.delete(0, tk.END)

        name_entry.insert(0, values[1] or "")
        email_entry.insert(0, values[2] or "")
        phone_entry.insert(0, values[3] or "")
        address_entry.insert(0, values[4] or "")
        company_entry.insert(0, values[5] or "")

    def update_customer():

        if selected_customer_id is None:
            messagebox.showwarning(
                "Select Customer",
                "Please select a customer from the table."
            )
            return

        name = name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Customer name is required."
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
                UPDATE customers
                SET customer_name=%s,
                    email=%s,
                    phone=%s,
                    address=%s,
                    company_name=%s
                WHERE customer_id=%s
            """, (
                name,
                email_entry.get().strip(),
                phone_entry.get().strip(),
                address_entry.get().strip(),
                company_entry.get().strip(),
                selected_customer_id
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Customer updated successfully!"
            )

            clear_fields()
            refresh_customers()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def delete_customer():

        if selected_customer_id is None:
            messagebox.showwarning(
                "Select Customer",
                "Please select a customer from the table."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this customer?"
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
                "DELETE FROM customers WHERE customer_id=%s",
                (selected_customer_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Customer deleted successfully!"
            )

            clear_fields()
            refresh_customers()

        except Exception as error:
            messagebox.showerror(
                "Delete Error",
                "This customer may have related sales or interactions."
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Select a customer from the table
    table.bind("<<TreeviewSelect>>", select_customer)

    # Buttons - placed BEFORE the expanding table
    buttons = tk.Frame(root)
    buttons.pack(pady=12)

    ttk.Button(
        buttons,
        text="Add Customer",
        command=add_customer
    ).grid(row=0, column=0, padx=5)

    ttk.Button(
        buttons,
        text="Update Customer",
        command=update_customer
    ).grid(row=0, column=1, padx=5)

    ttk.Button(
        buttons,
        text="Delete Customer",
        command=delete_customer
    ).grid(row=0, column=2, padx=5)

    ttk.Button(
        buttons,
        text="Clear",
        command=clear_fields
    ).grid(row=0, column=3, padx=5)

    ttk.Button(
        buttons,
        text="Refresh",
        command=refresh_customers
    ).grid(row=0, column=4, padx=5)

    ttk.Button(
        buttons,
        text="Back to Dashboard",
        command=back_callback
    ).grid(row=0, column=5, padx=5)

    # Table is packed LAST so it uses the remaining space
    table.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    # Load customer records
    refresh_customers()
