import os
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

# ---------------- THEME ----------------
BG_COLOR = "#1e1e2e"
TEXT_COLOR = "#cdd6f4"
ACCENT_COLOR = "#89b4fa"
BTN_COLOR = "#313244"
DANGER_COLOR = "#f38ba8"

class RemoveUserApp:
    def __init__(self, window):
        self.window = window
        self.window.title("Remove Student")
        self.window.geometry("500x600")
        self.window.configure(bg=BG_COLOR)
        
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.IMAGES_PATH = os.path.join(self.BASE_DIR, 'Images')

        # Header
        header = tk.Frame(window, bg=DANGER_COLOR, height=60)
        header.pack(fill="x")
        tk.Label(header, text="REMOVE STUDENT", font=("Segoe UI", 16, "bold"), bg=DANGER_COLOR, fg=BG_COLOR).pack(pady=15)

        # Content
        content = tk.Frame(window, bg=BG_COLOR)
        content.pack(pady=20, padx=30, fill="both", expand=True)

        tk.Label(content, text="Select Student to Remove:", font=("Segoe UI", 12), bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="w", pady=(0, 10))

        # Listbox for students
        self.list_frame = tk.Frame(content, bg=BG_COLOR)
        self.list_frame.pack(fill="both", expand=True)

        self.scrollbar = tk.Scrollbar(self.list_frame)
        self.scrollbar.pack(side="right", fill="y")

        self.student_list = tk.Listbox(self.list_frame, bg="#313244", fg=TEXT_COLOR, font=("Segoe UI", 11), 
                                       bd=0, highlightthickness=0, selectbackground=ACCENT_COLOR, 
                                       selectforeground=BG_COLOR, yscrollcommand=self.scrollbar.set)
        self.student_list.pack(side="left", fill="both", expand=True)
        self.scrollbar.config(command=self.student_list.yview)

        self.load_students()

        # Buttons
        btn_frame = tk.Frame(window, bg=BG_COLOR)
        btn_frame.pack(pady=30)

        self.btn_remove = tk.Button(btn_frame, text="🗑️  DELETE STUDENT", command=self.remove_student, 
                                     bg=DANGER_COLOR, fg=BG_COLOR, font=("Segoe UI", 12, "bold"), 
                                     bd=0, cursor="hand2", width=25, height=2)
        self.btn_remove.pack(pady=5)

        self.btn_back = tk.Button(btn_frame, text="CLOSE", command=self.window.destroy, 
                                  bg=BTN_COLOR, fg=TEXT_COLOR, font=("Segoe UI", 10, "bold"), 
                                  bd=0, cursor="hand2", width=10)
        self.btn_back.pack(pady=10)

    def load_students(self):
        self.student_list.delete(0, tk.END)
        if os.path.exists(self.IMAGES_PATH):
            for file in os.listdir(self.IMAGES_PATH):
                if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    self.student_list.insert(tk.END, file)

    def remove_student(self):
        selected = self.student_list.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student from the list!")
            return

        filename = self.student_list.get(selected[0])
        student_name = os.path.splitext(filename)[0]

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to remove '{student_name}'?\nThis will delete their photo and they won't be recognized anymore.")
        
        if confirm:
            try:
                os.remove(os.path.join(self.IMAGES_PATH, filename))
                messagebox.showinfo("Deleted", f"Student '{student_name}' removed successfully.")
                self.load_students()
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete student photo: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = RemoveUserApp(root)
    root.mainloop()
