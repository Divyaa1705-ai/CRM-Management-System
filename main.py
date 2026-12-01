
import tkinter as tk
from tkinter import ttk, messagebox

from modules.authentication import authenticate
from modules.dashboard import show_dashboard


def show_login():
    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM Management System - Login")
    root.geometry("450x350")
    root.resizable(False, False)

    ttk.Label(
        root,
        text="CRM MANAGEMENT SYSTEM",
        font=("Arial", 18, "bold")
    ).pack(pady=30)

    ttk.Label(root, text="Username").pack()

    global username_entry, password_entry

    username_entry = ttk.Entry(root, width=30)
    username_entry.pack(pady=8)

    ttk.Label(root, text="Password").pack()

    password_entry = ttk.Entry(
        root, width=30, show="*"
    )
    password_entry.pack(pady=8)

    ttk.Button(
        root,
        text="Login",
        command=login
    ).pack(pady=20)


def login():
    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:
        messagebox.showwarning(
            "Missing Details",
            "Please enter username and password."
        )

    elif authenticate(username, password):
        messagebox.showinfo(
            "Login Successful",
            f"Welcome, {username}!"
        )
        show_dashboard(root, username, logout)

    else:
        messagebox.showerror(
            "Login Failed",
            "Invalid username or password."
        )


def logout():
    show_login()


root = tk.Tk()
show_login()
root.mainloop()
