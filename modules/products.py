
import tkinter as tk
from tkinter import ttk, messagebox
from database.db_connection import get_connection


def show_products(root, username, back_callback):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM - Product Management")
    root.geometry("1100x700")
    root.resizable(True, True)

    selected_product_id = None

    tk.Label(
        root,
        text="PRODUCT MANAGEMENT",
        font=("Arial", 20, "bold"),
        fg="#35205D"
    ).pack(pady=15)

    # Product form
    form = tk.Frame(root)
    form.pack(pady=10)

    tk.Label(form, text="Product Name").grid(row=0, column=0, padx=10, pady=8)
    name_entry = ttk.Entry(form, width=30)
    name_entry.grid(row=0, column=1, padx=10, pady=8)

    tk.Label(form, text="Description").grid(row=1, column=0, padx=10, pady=8)
    description_entry = ttk.Entry(form, width=30)
    description_entry.grid(row=1, column=1, padx=10, pady=8)

    tk.Label(form, text="Unit Price").grid(row=0, column=2, padx=10, pady=8)
    price_entry = ttk.Entry(form, width=30)
    price_entry.grid(row=0, column=3, padx=10, pady=8)

    tk.Label(form, text="Stock Quantity").grid(row=1, column=2, padx=10, pady=8)
    stock_entry = ttk.Entry(form, width=30)
    stock_entry.grid(row=1, column=3, padx=10, pady=8)

    columns = (
        "ID", "Product Name", "Description",
        "Unit Price", "Stock Quantity"
    )

    table = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=12
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=180, anchor="center")

    def clear_fields():
        nonlocal selected_product_id
        selected_product_id = None

        for entry in (
            name_entry, description_entry,
            price_entry, stock_entry
        ):
            entry.delete(0, tk.END)

        table.selection_remove(table.selection())

    def refresh_products():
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
                SELECT product_id, product_name, description,
                       unit_price, stock_quantity
                FROM products
                ORDER BY product_id DESC
            """)

            for row in cursor.fetchall():
                table.insert("", tk.END, values=row)

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def add_product():
        name = name_entry.get().strip()
        description = description_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Please enter product name."
            )
            return

        try:
            price = float(price_entry.get())
            stock = int(stock_entry.get())

            if price < 0 or stock < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Details",
                "Enter a valid non-negative price and whole-number stock quantity."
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
                INSERT INTO products
                (product_name, description, unit_price, stock_quantity)
                VALUES (%s, %s, %s, %s)
            """, (name, description, price, stock))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Product added successfully!"
            )

            clear_fields()
            refresh_products()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def select_product(event):
        nonlocal selected_product_id

        selected = table.selection()

        if not selected:
            return

        values = table.item(selected[0], "values")
        selected_product_id = values[0]

        entries = (
            name_entry, description_entry,
            price_entry, stock_entry
        )

        for entry in entries:
            entry.delete(0, tk.END)

        for entry, value in zip(entries, values[1:]):
            entry.insert(0, value if value is not None else "")

    def update_product():
        if selected_product_id is None:
            messagebox.showwarning(
                "Select Product",
                "Please select a product from the table."
            )
            return

        name = name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Product name is required."
            )
            return

        try:
            price = float(price_entry.get())
            stock = int(stock_entry.get())

            if price < 0 or stock < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Details",
                "Enter a valid non-negative price and whole-number stock quantity."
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
                UPDATE products
                SET product_name=%s,
                    description=%s,
                    unit_price=%s,
                    stock_quantity=%s
                WHERE product_id=%s
            """, (
                name,
                description_entry.get().strip(),
                price,
                stock,
                selected_product_id
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Product updated successfully!"
            )

            clear_fields()
            refresh_products()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def delete_product():
        if selected_product_id is None:
            messagebox.showwarning(
                "Select Product",
                "Please select a product from the table."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this product?"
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
                "DELETE FROM products WHERE product_id=%s",
                (selected_product_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Product deleted successfully!"
            )

            clear_fields()
            refresh_products()

        except Exception as error:
            messagebox.showerror(
                "Delete Error",
                "This product may already be linked to a sale."
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    table.bind("<<TreeviewSelect>>", select_product)

    # Buttons
    buttons = tk.Frame(root)
    buttons.pack(pady=12)

    ttk.Button(
        buttons, text="Add Product",
        command=add_product
    ).grid(row=0, column=0, padx=5)

    ttk.Button(
        buttons, text="Update Product",
        command=update_product
    ).grid(row=0, column=1, padx=5)

    ttk.Button(
        buttons, text="Delete Product",
        command=delete_product
    ).grid(row=0, column=2, padx=5)

    ttk.Button(
        buttons, text="Clear",
        command=clear_fields
    ).grid(row=0, column=3, padx=5)

    ttk.Button(
        buttons, text="Refresh",
        command=refresh_products
    ).grid(row=0, column=4, padx=5)

    ttk.Button(
        buttons, text="Back to Dashboard",
        command=back_callback
    ).grid(row=0, column=5, padx=5)

    table.pack(fill="both", expand=True, padx=15, pady=15)

    refresh_products()
