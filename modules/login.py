
import tkinter as tk
from tkinter import messagebox

from modules.authentication import authenticate
from modules.dashboard import show_dashboard


def show_login(root):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("CRM Management System - Login")
    root.geometry("500x400")
    root.resizable(False, False)

    root.configure(bg="#F4F0F7")

    login_frame = tk.Frame(
        root,
        bg="white",
        padx=40,
        pady=30,
        relief="ridge",
        bd=2
    )
    login_frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(
        login_frame,
        text="CRM MANAGEMENT SYSTEM",
        font=("Arial", 19, "bold"),
        bg="white",
        fg="#5B2C83"
    ).pack(pady=(0, 10))

    tk.Label(
        login_frame,
        text="Admin Login",
        font=("Arial", 15, "bold"),
        bg="white"
    ).pack(pady=10)

    tk.Label(
        login_frame,
        text="Username",
        font=("Arial", 11),
        bg="white"
    ).pack(anchor="w")

    username_entry = tk.Entry(
        login_frame,
        font=("Arial", 12),
        width=30
    )
    username_entry.pack(pady=8)

    tk.Label(
        login_frame,
        text="Password",
        font=("Arial", 11),
        bg="white"
    ).pack(anchor="w")

    password_entry = tk.Entry(
        login_frame,
        font=("Arial", 12),
        width=30,
        show="*"
    )
    password_entry.pack(pady=8)

    def login():

        username = username_entry.get().strip()
        password = password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Input Required",
                "Please enter both username and password."
            )
            return

        if authenticate(username, password):

            messagebox.showinfo(
                "Login Successful",
                "Welcome to the CRM Management System!"
            )

            def logout():
                show_login(root)

            show_dashboard(root, username, logout)

        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password."
            )

    tk.Button(
        login_frame,
        text="LOGIN",
        font=("Arial", 12, "bold"),
        width=20,
        bg="#5B2C83",
        fg="white",
        activebackground="#7D3C98",
        activeforeground="white",
        command=login
    ).pack(pady=20)

    password_entry.bind("<Return>", lambda event: login())

    username_entry.focus()
