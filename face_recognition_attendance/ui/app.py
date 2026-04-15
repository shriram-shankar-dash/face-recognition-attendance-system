import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from face_recognition.capture import capture_image
from face_recognition.recognize import recognize_face
from config.db import get_connection


class FaceRecognitionApp:
    def __init__(self, root):
        self.root = root

        # 🔥 track windows (important for professional UI)
        self.attendance_window = None

        self.root.title("Face Recognition Attendance System")
        self.root.geometry("600x600")
        self.root.resizable(True, True)
        self.root.configure(bg="#1e1e2f")

        self.create_widgets()

    # ================= MAIN UI =================
    def create_widgets(self):

        header_frame = tk.Frame(self.root, bg="#4CAF50", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        title = tk.Label(
            header_frame,
            text="Face Recognition Attendance System",
            bg="#4CAF50",
            fg="white",
            font=("Segoe UI", 16, "bold")
        )
        title.pack(expand=True)

        base_dir = os.path.dirname(os.path.abspath(__file__))
        img_path = os.path.join(base_dir, "..", "data", "dataset", "images", "img2.jpg")

        img = Image.open(img_path)
        img = img.resize((800, 500))
        self.photo = ImageTk.PhotoImage(img)

        img_label = tk.Label(self.root, image=self.photo, bg="#1e1e2f")
        img_label.pack(pady=20)

        btn_frame = tk.Frame(self.root, bg="#1e1e2f")
        btn_frame.pack(pady=30)

        ttk.Button(
            btn_frame,
            text="Register",
            command=self.open_register
        ).pack(side="left", padx=10, ipadx=20, ipady=10)

        ttk.Button(
            btn_frame,
            text="Attendance",
            command=self.open_attendance
        ).pack(side="left", padx=10, ipadx=20, ipady=10)

        ttk.Button(
            btn_frame,
            text="View Attendance",
            command=self.open_attendance_view
        ).pack(side="left", padx=10, ipadx=20, ipady=10)

    # ================= REGISTER =================
    def open_register(self):

        reg_window = tk.Toplevel(self.root)
        reg_window.title("Register Student")
        reg_window.geometry("400x420")
        reg_window.configure(bg="#1e1e2f")

        try:
            reg_window.attributes("-fullscreen", False)
            reg_window.resizable(True, True)
        except:
            reg_window.state("zoomed")

        reg_window.bind("<Escape>", lambda e: reg_window.attributes("-fullscreen", False))

        tk.Label(
            reg_window,
            text="Student Registration",
            bg="#1e1e2f",
            fg="white",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=20)

        tk.Label(reg_window, text="Name", bg="#1e1e2f", fg="white").pack()
        name_entry = tk.Entry(reg_window)
        name_entry.pack(pady=5)

        tk.Label(reg_window, text="Reg No", bg="#1e1e2f", fg="white").pack()
        reg_entry = tk.Entry(reg_window)
        reg_entry.pack(pady=5)

        tk.Label(
            reg_window,
            text="📷 SPACE → Capture | ESC → Exit",
            bg="#1e1e2f",
            fg="yellow"
        ).pack(pady=10)

        tk.Button(
            reg_window,
            text="Open Camera & Capture",
            bg="#4CAF50",
            fg="white",
            command=lambda: self.safe_capture(name_entry, reg_entry, reg_window)
        ).pack(pady=10)

    def safe_capture(self, name_entry, reg_entry, reg_window):

        name = name_entry.get().strip()
        reg_no = reg_entry.get().strip()

        if not name or not reg_no:
            messagebox.showerror("Error", "Name and Reg No are required")
            return

        try:
            capture_image(name, reg_no, reg_window)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ================= ATTENDANCE =================
    def open_attendance(self):

        try:
            result, student_id, name, reg_no, img = recognize_face()

            if result:
                self.mark_attendance(int(student_id))

                messagebox.showinfo(
                    "SUCCESS",
                    f"Attendance Marked\nName: {name}\nReg No: {reg_no}"
                )
            else:
                messagebox.showerror(
                    "FAILED",
                    "No matching face found"
                )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ================= MARK ATTENDANCE =================
    def mark_attendance(self, student_id):

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT id FROM attendance
                WHERE student_id = %s AND date = CURDATE()
            """, (student_id,))

            if cursor.fetchone():
                return False

            cursor.execute("""
                INSERT INTO attendance (student_id, date, time)
                VALUES (%s, CURDATE(), CURTIME())
            """, (student_id,))

            conn.commit()
            return True

        except Exception as e:
            print("Attendance Error:", e)
            return False

        finally:
            conn.close()

    # ================= VIEW ATTENDANCE =================
    def open_attendance_view(self):

        # 🔥 prevent multiple windows
        if self.attendance_window is not None and self.attendance_window.winfo_exists():
            self.attendance_window.lift()
            self.attendance_window.focus_force()
            return

        window = tk.Toplevel(self.root)
        self.attendance_window = window

        window.title("Attendance Records")
        window.geometry("900x500")
        window.configure(bg="#1e1e2f")

        # ================= FILTER BAR =================
        top = tk.Frame(window, bg="#1e1e2f")
        top.pack(fill="x", pady=10)

        tk.Label(
            top,
            text="Date (YYYY-MM-DD):",
            fg="white",
            bg="#1e1e2f"
        ).pack(side="left", padx=5)

        date_entry = tk.Entry(top, width=20)
        date_entry.pack(side="left", padx=5)

        # ================= TABLE =================
        columns = ("ID", "Name", "Reg No", "Date", "Time")

        tree = ttk.Treeview(window, columns=columns, show="headings")

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        tree.pack(fill="both", expand=True)

        # ================= LOAD DATA =================
        def load_data(date=None):

            conn = get_connection()
            cursor = conn.cursor()

            try:
                query = """
                    SELECT a.id, s.name, s.reg_no, a.date, a.time
                    FROM attendance a
                    JOIN students s ON a.student_id = s.id
                """

                if date:
                    query += " WHERE a.date = %s"
                    cursor.execute(query, (date,))
                else:
                    cursor.execute(query)

                rows = cursor.fetchall()

                tree.delete(*tree.get_children())

                for row in rows:
                    tree.insert("", "end", values=row)

            except Exception as e:
                messagebox.showerror("DB Error", str(e))

            finally:
                conn.close()

        def filter_data():
            date = date_entry.get().strip()
            load_data(date if date else None)

        # ================= BUTTONS =================
        btns = tk.Frame(window, bg="#1e1e2f")
        btns.pack(pady=10)

        tk.Button(btns, text="Filter", command=filter_data).pack(side="left", padx=5)
        tk.Button(btns, text="Show All", command=lambda: load_data()).pack(side="left", padx=5)

        load_data()

        # ================= CLEAN CLOSE =================
        def on_close():
            self.attendance_window = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", on_close)


# ================= RUN APP =================
if __name__ == "__main__":
    root = tk.Tk()
    app = FaceRecognitionApp(root)
    root.mainloop()