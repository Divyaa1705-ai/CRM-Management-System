
import tkinter as tk
from tkinter import ttk, messagebox
from database.db_connection import get_connection


def show_sales(root, username, back_callback):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Sales Management")
    root.geometry("1200x750")
    root.resizable(True, True)

    tk.Label(
        root,
        text="SALES MANAGEMENT",
        font=("Arial", 20, "bold"),
        fg="#35205D"
    ).pack(pady=15)

    # Sales form
    form = tk.Frame(root)
    form.pack(pady=10)

    # Customer
    tk.Label(form, text="Customer").grid(
        row=0, column=0, padx=10, pady=8
    )

    customer_combo = ttk.Combobox(
        form, width=28, state="readonly"
    )
    customer_combo.grid(row=0, column=1, padx=10, pady=8)

    # Employee
    tk.Label(form, text="Employee").grid(
        row=1, column=0, padx=10, pady=8
    )

    employee_combo = ttk.Combobox(
        form, width=28, state="readonly"
    )
    employee_combo.grid(row=1, column=1, padx=10, pady=8)

    # Product
    tk.Label(form, text="Product").grid(
        row=0, column=2, padx=10, pady=8
    )

    product_combo = ttk.Combobox(
        form, width=28, state="readonly"
    )
    product_combo.grid(row=0, column=3, padx=10, pady=8)

    # Quantity
    tk.Label(form, text="Quantity").grid(
        row=1, column=2, padx=10, pady=8
    )

    quantity_entry = ttk.Entry(form, width=30)
    quantity_entry.grid(row=1, column=3, padx=10, pady=8)

    # Unit price
    tk.Label(form, text="Unit Price").grid(
        row=2, column=0, padx=10, pady=8
    )

    price_var = tk.StringVar()

    price_entry = ttk.Entry(
        form,
        width=30,
        textvariable=price_var,
        state="readonly"
    )
    price_entry.grid(row=2, column=1, padx=10, pady=8)

    # Total amount
    tk.Label(form, text="Total Amount").grid(
        row=2, column=2, padx=10, pady=8
    )

    total_var = tk.StringVar()

    total_entry = ttk.Entry(
        form,
        width=30,
        textvariable=total_var,
        state="readonly"
    )
    total_entry.grid(row=2, column=3, padx=10, pady=8)

    # Payment status
    tk.Label(form, text="Payment Status").grid(
        row=3, column=0, padx=10, pady=8
    )

    payment_combo = ttk.Combobox(
        form,
        values=["Paid", "Pending", "Partially Paid"],
        width=28,
        state="readonly"
    )
    payment_combo.set("Pending")
    payment_combo.grid(row=3, column=1, padx=10, pady=8)

    # Load dropdown data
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

            customers = cursor.fetchall()

            customer_combo["values"] = [
                f"{row[0]} - {row[1]}" for row in customers
            ]

            cursor.execute("""
                SELECT employee_id, employee_name
                FROM employees
                ORDER BY employee_name
            """)

            employees = cursor.fetchall()

            employee_combo["values"] = [
                f"{row[0]} - {row[1]}" for row in employees
            ]

            cursor.execute("""
                SELECT product_id, product_name,
                       unit_price, stock_quantity
                FROM products
                ORDER BY product_name
            """)

            products = cursor.fetchall()

            product_combo["values"] = [
                f"{row[0]} - {row[1]}" for row in products
            ]

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Get product price when selected
    def select_product(event=None):

        selected = product_combo.get()

        if not selected:
            return

        product_id = int(selected.split(" - ", 1)[0])

        connection = get_connection()

        if connection is None:
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT unit_price
                FROM products
                WHERE product_id=%s
            """, (product_id,))

            result = cursor.fetchone()

            if result:
                price_var.set(str(result[0]))
                calculate_total()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Calculate total amount
    def calculate_total():

        try:
            quantity = int(quantity_entry.get())
            price = float(price_var.get())

            if quantity <= 0 or price < 0:
                raise ValueError

            total = quantity * price
            total_var.set(f"{total:.2f}")

        except ValueError:
            total_var.set("")

    product_combo.bind(
        "<<ComboboxSelected>>",
        select_product
    )

    quantity_entry.bind(
        "<KeyRelease>",
        lambda event: calculate_total()
    )

    # Sales table
    columns = (
        "Sale ID",
        "Customer",
        "Employee",
        "Product",
        "Quantity",
        "Unit Price",
        "Total",
        "Date",
        "Payment Status"
    )

    table = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=12
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=125, anchor="center")

    # Refresh sales records
    def refresh_sales():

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
                SELECT s.sale_id,
                       c.customer_name,
                       COALESCE(e.employee_name, 'Not Assigned'),
                       p.product_name,
                       s.quantity,
                       s.unit_price,
                       s.total_amount,
                       s.sale_date,
                       s.payment_status
                FROM sales s
                JOIN customers c
                    ON s.customer_id = c.customer_id
                LEFT JOIN employees e
                    ON s.employee_id = e.employee_id
                JOIN products p
                    ON s.product_id = p.product_id
                ORDER BY s.sale_id DESC
            """)

            for row in cursor.fetchall():
                table.insert("", tk.END, values=row)

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Add new sale
    def add_sale():

        customer = customer_combo.get()
        employee = employee_combo.get()
        product = product_combo.get()

        if not customer or not product:
            messagebox.showwarning(
                "Required Details",
                "Please select a customer and product."
            )
            return

        try:
            customer_id = int(customer.split(" - ", 1)[0])
            product_id = int(product.split(" - ", 1)[0])

            employee_id = (
                int(employee.split(" - ", 1)[0])
                if employee else None
            )

            quantity = int(quantity_entry.get())
            price = float(price_var.get())

            if quantity <= 0 or price < 0:
                raise ValueError

            total = quantity * price

        except ValueError:
            messagebox.showwarning(
                "Invalid Details",
                "Enter a valid positive quantity and select valid records."
            )
            return

        payment_status = payment_combo.get()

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

            # Check and reduce stock
            cursor.execute("""
                UPDATE products
                SET stock_quantity = stock_quantity - %s
                WHERE product_id = %s
                AND stock_quantity >= %s
            """, (quantity, product_id, quantity))

            if cursor.rowcount == 0:
                connection.rollback()
                messagebox.showwarning(
                    "Insufficient Stock",
                    "The selected product does not have enough stock."
                )
                return

            # Insert sale record
            cursor.execute("""
                INSERT INTO sales
                (customer_id, employee_id, product_id,
                 quantity, unit_price, total_amount,
                 payment_status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                customer_id,
                employee_id,
                product_id,
                quantity,
                price,
                total,
                payment_status
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Sale recorded successfully!"
            )

            customer_combo.set("")
            employee_combo.set("")
            product_combo.set("")
            quantity_entry.delete(0, tk.END)
            price_var.set("")
            total_var.set("")
            payment_combo.set("Pending")

            refresh_sales()

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Sales Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Buttons
    buttons = tk.Frame(root)
    buttons.pack(pady=12)

    ttk.Button(
        buttons,
        text="Calculate Total",
        command=calculate_total
    ).grid(row=0, column=0, padx=8)

    ttk.Button(
        buttons,
        text="Add Sale",
        command=add_sale
    ).grid(row=0, column=1, padx=8)

    ttk.Button(
        buttons,
        text="Refresh Sales",
        command=refresh_sales
    ).grid(row=0, column=2, padx=8)

    ttk.Button(
        buttons,
        text="Back to Dashboard",
        command=back_callback
    ).grid(row=0, column=3, padx=8)

    table.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    load_dropdowns()
    refresh_sales()
