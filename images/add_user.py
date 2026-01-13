import os
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk

# ---------------- THEME ----------------
BG_COLOR = "#1e1e2e"
TEXT_COLOR = "#cdd6f4"
ACCENT_COLOR = "#89b4fa"
BTN_COLOR = "#313244"
DANGER_COLOR = "#f38ba8"
SUCCESS_COLOR = "#a6e3a1"

class AddUserApp:
    def __init__(self, window):
        self.window = window
        self.window.title("Enroll New Student")
        self.window.geometry("600x650")
        self.window.configure(bg=BG_COLOR)
        
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.IMAGES_PATH = os.path.join(self.BASE_DIR, 'Images')
        self.selected_file_path = None

        if not os.path.exists(self.IMAGES_PATH):
            os.makedirs(self.IMAGES_PATH)

        # Header
        header = tk.Frame(window, bg=ACCENT_COLOR, height=60)
        header.pack(fill="x")
        tk.Label(header, text="STUDENT ENROLLMENT", font=("Segoe UI", 16, "bold"), bg=ACCENT_COLOR, fg=BG_COLOR).pack(pady=15)

        # Input Section
        input_frame = tk.Frame(window, bg=BG_COLOR)
        input_frame.pack(pady=20, padx=50, fill="x")

        tk.Label(input_frame, text="Student Full Name:", font=("Segoe UI", 12), bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="w")
        self.entry_name = tk.Entry(input_frame, font=("Segoe UI", 14), bg="#313244", fg=TEXT_COLOR, bd=0, insertbackground=TEXT_COLOR)
        self.entry_name.pack(fill="x", pady=10, ipady=8)
        self.entry_name.focus()

        # Image Preview Area
        tk.Label(window, text="Image Preview:", font=("Segoe UI", 10), bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=(10, 0))
        self.preview_container = tk.Frame(window, bg="#11111b", bd=2, relief="flat", width=400, height=300)
        self.preview_container.pack(pady=10, padx=50)
        self.preview_container.pack_propagate(False)
        
        self.preview_label = tk.Label(self.preview_container, bg="#11111b", text="No Image Selected", fg="#45475a")
        self.preview_label.pack(expand=True, fill="both")

        # Buttons
        btn_frame = tk.Frame(window, bg=BG_COLOR)
        btn_frame.pack(pady=20)

        self.btn_upload = tk.Button(btn_frame, text="📁  SELECT IMAGE", command=self.upload_image, 
                                    bg=BTN_COLOR, fg=TEXT_COLOR, font=("Segoe UI", 11, "bold"), 
                                    bd=0, cursor="hand2", width=20, height=2)
        self.btn_upload.pack(pady=5)

        self.btn_save = tk.Button(btn_frame, text="✅  SAVE STUDENT", command=self.save_student, 
                                  bg=ACCENT_COLOR, fg=BG_COLOR, font=("Segoe UI", 12, "bold"), 
                                  bd=0, cursor="hand2", width=30, height=2)
        self.btn_save.pack(pady=10)

        self.btn_back = tk.Button(btn_frame, text="CANCEL", command=self.window.destroy, 
                                  bg=DANGER_COLOR, fg=BG_COLOR, font=("Segoe UI", 10, "bold"), 
                                  bd=0, cursor="hand2", width=15)
        self.btn_back.pack(pady=5)

    def upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Student Image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
        )
        if file_path:
            self.selected_file_path = file_path
            self.show_preview(file_path)

    def show_preview(self, file_path):
        try:
            img = Image.open(file_path)
            # Resize image to fit preview
            img.thumbnail((380, 280))
            self.img_tk = ImageTk.PhotoImage(img)
            self.preview_label.config(image=self.img_tk, text="")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {e}")

    def save_student(self):
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Please enter the student's name!")
            return
        
        if not self.selected_file_path:
            messagebox.showwarning("Warning", "Please select an image first!")
            return

        # Prepare destination path
        ext = os.path.splitext(self.selected_file_path)[1]
        dest_path = os.path.join(self.IMAGES_PATH, f"{name.upper()}{ext}")

        try:
            shutil.copy(self.selected_file_path, dest_path)
            messagebox.showinfo("Success", f"Student '{name}' added successfully!")
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save student: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AddUserApp(root)
    root.mainloop()
