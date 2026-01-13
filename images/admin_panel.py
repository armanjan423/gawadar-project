import tkinter as tk
from tkinter import messagebox, ttk
import os
import subprocess
import pandas as pd

# Get the directory where the script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- PRE-SETS ----------------
BG_COLOR = "#1e1e2e" # Dark Blue/Grey
TEXT_COLOR = "#cdd6f4"
ACCENT_COLOR = "#89b4fa" # Light Blue
BTN_COLOR = "#313244" # Surface
SUCCESS_COLOR = "#a6e3a1" # Green
DANGER_COLOR = "#f38ba8"

# Global variable to track the attendance process
attendance_process = None

# ---------------- BUTTON FUNCTIONS ----------------
def add_user():
    script_path = os.path.join(BASE_DIR, "add_user.py")
    subprocess.Popen(["py", "-3.13", script_path])

def remove_user():
    script_path = os.path.join(BASE_DIR, "remove_user.py")
    subprocess.Popen(["py", "-3.13", script_path])

def start_attendance():
    global attendance_process
    if attendance_process and attendance_process.poll() is None:
        messagebox.showinfo("Info", "Attendance camera is already running!")
        return
        
    script_path = os.path.join(BASE_DIR, "user_dashboard.py")
    attendance_process = subprocess.Popen(["py", "-3.13", script_path])
    messagebox.showinfo("Success", "Attendance System Started!")

def stop_attendance():
    global attendance_process
    if attendance_process and attendance_process.poll() is None:
        attendance_process.terminate()
        attendance_process = None
        messagebox.showinfo("Success", "Attendance System Closed!")
    else:
        messagebox.showwarning("Warning", "Attendance system is not running!")

def view_attendance():
    csv_path = os.path.join(BASE_DIR, "Attendance.csv")
    if not os.path.exists(csv_path):
        messagebox.showerror("Error", "Attendance file not found")
        return

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        messagebox.showerror("Error", f"Could not read CSV: {e}")
        return

    view = tk.Toplevel()
    view.title("Attendance Records")
    view.geometry("600x400")
    view.configure(bg=BG_COLOR)

    # Table
    cols = list(df.columns)
    tree = ttk.Treeview(view, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=150, anchor="center")
    
    for _, row in df.iterrows():
        tree.insert("", "end", values=list(row))
    
    tree.pack(expand=True, fill="both", padx=20, pady=20)

# ---------------- DASHBOARD ----------------
def open_dashboard():
    dash = tk.Tk()
    dash.title("Smart Attendance Admin")
    dash.geometry("450x650")
    dash.configure(bg=BG_COLOR)

    # Header
    header = tk.Frame(dash, bg=ACCENT_COLOR, height=80)
    header.pack(fill="x")
    tk.Label(header, text="ADMIN CONTROL PANEL", font=("Segoe UI", 18, "bold"), bg=ACCENT_COLOR, fg=BG_COLOR).pack(pady=20)

    # Content
    container = tk.Frame(dash, bg=BG_COLOR)
    container.pack(pady=20, padx=30, fill="both", expand=True)

    def create_btn(parent, text, cmd, color=BTN_COLOR, fg=TEXT_COLOR):
        btn = tk.Button(parent, text=text, command=cmd, font=("Segoe UI", 11, "bold"),
                       bg=color, fg=fg, activebackground=ACCENT_COLOR, 
                       activeforeground=BG_COLOR, bd=0, cursor="hand2", height=2)
        btn.pack(fill="x", pady=8)
        return btn

    create_btn(container, "➕  ADD NEW STUDENT", add_user)
    create_btn(container, "🗑️  REMOVE STUDENT", remove_user)
    
    tk.Label(container, text="--- Attendance Control ---", bg=BG_COLOR, fg=ACCENT_COLOR, font=("Segoe UI", 10)).pack(pady=10)
    
    create_btn(container, "▶  START ATTENDANCE", start_attendance, color=SUCCESS_COLOR, fg=BG_COLOR)
    create_btn(container, "🛑  CLOSE ATTENDANCE", stop_attendance, color=DANGER_COLOR, fg=BG_COLOR)
    
    create_btn(container, "📄  VIEW RECORDS", view_attendance, color="#45475a")
    
    # Exit
    exit_btn = tk.Button(container, text="EXIT ADMIN PANEL", command=dash.destroy, font=("Segoe UI", 10),
                         bg="#313244", fg=DANGER_COLOR, bd=0, cursor="hand2")
    exit_btn.pack(pady=(30, 0))

    dash.mainloop()

# ---------------- LOGIN WINDOW ----------------
def check_login():
    if entry_user.get() == "admin" and entry_pass.get() == "1234":
        login_win.destroy()
        open_dashboard()
    else:
        messagebox.showerror("Error", "Invalid Credentials")

login_win = tk.Tk()
login_win.title("Admin Login")
login_win.geometry("350x450")
login_win.configure(bg=BG_COLOR)

# Logo
logo_frame = tk.Frame(login_win, bg=BG_COLOR)
logo_frame.pack(pady=30)
tk.Label(logo_frame, text="🛡️", font=("Arial", 50), bg=BG_COLOR, fg=ACCENT_COLOR).pack()

# Inputs
field_frame = tk.Frame(login_win, bg=BG_COLOR)
field_frame.pack(padx=40, fill="x")

tk.Label(field_frame, text="Username", bg=BG_COLOR, fg=TEXT_COLOR, font=("Segoe UI", 10)).pack(anchor="w")
entry_user = tk.Entry(field_frame, bg="#313244", fg=TEXT_COLOR, insertbackground=TEXT_COLOR, bd=0, font=("Segoe UI", 12))
entry_user.pack(fill="x", pady=(5, 15), ipady=8)
entry_user.insert(0, "admin")

tk.Label(field_frame, text="Password", bg=BG_COLOR, fg=TEXT_COLOR, font=("Segoe UI", 10)).pack(anchor="w")
entry_pass = tk.Entry(field_frame, bg="#313244", fg=TEXT_COLOR, insertbackground=TEXT_COLOR, bd=0, font=("Segoe UI", 12), show="*")
entry_pass.pack(fill="x", pady=(5, 25), ipady=8)
entry_pass.insert(0, "1234")

login_btn = tk.Button(login_win, text="LOGIN", command=check_login, bg=ACCENT_COLOR, fg=BG_COLOR,
                     font=("Segoe UI", 12, "bold"), bd=0, cursor="hand2")
login_btn.pack(fill="x", padx=40, ipady=10)

login_win.mainloop()
