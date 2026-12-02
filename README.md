# CRM Management System

## Project Overview
The CRM Management System is a desktop-based application developed using Python, Tkinter, and MySQL. It helps manage customer information, employee details, products, sales, customer interactions, tasks, and reports in one centralized system.

## Technologies Used
- Python
- Tkinter (GUI)
- MySQL (Database)
- MySQL Connector
- Visual Studio Code
- MySQL Workbench

## Features
1. Admin Login and Authentication
2. Dashboard
3. Customer Management
4. Employee Management
5. Product Management
6. Sales Management
7. Customer Interaction Management
8. Task Management
9. Reports Dashboard

## Project Structure
```text
CRM_Management_System/
│
├── main.py
├── config.py
├── requirements.txt
├── database/
├── modules/
├── assets/
├── tests/
├── docs/
├── sql/
└── README.md
```

## Database
Database Name: `crm_management`

The database contains seven tables:
- users
- employees
- customers
- products
- sales
- interactions
- tasks

The SQL database backup is available in the `sql` folder.

## Installation and Execution

1. Install Python.
2. Install MySQL Server and MySQL Workbench.
3. Install the required Python packages:

```bash
pip install -r requirements.txt
```

4. Create the MySQL database using the provided SQL backup.
5. Copy `config.example.py` and rename the copy to `config.py`. Open it and enter your own MySQL username and password.
6. Create the demo admin account (run from the main project folder):
   python -m database.create_admin

```bash
python main.py
```

## Login Details
Demo username: `admin`

Demo password: `Admin@123`


## Developed For
Python Programming Course

**IMAGECON ACADEMY**

## Project Type
Desktop Application – Customer Relationship Management System
