import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3

class PatientDB:
    def __init__(self):
        self.conn = sqlite3.connect('patients.db')
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                disease TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def add_patient(self, name, age, gender, disease):
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO patients (name, age, gender, disease) VALUES (?, ?, ?, ?)', 
                      (name, age, gender, disease))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_patients(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM patients')
        return cursor.fetchall()

    def update_patient(self, patient_id, name, age, gender, disease):
        cursor = self.conn.cursor()
        cursor.execute('UPDATE patients SET name=?, age=?, gender=?, disease=? WHERE id=?',
                      (name, age, gender, disease, patient_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_patient(self, patient_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM patients WHERE id=?', (patient_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def close(self):
        self.conn.close()

class UpdatePatientDialog:
    def __init__(self, parent, patient_data, db):
        self.db = db
        self.result = None
        self.top = tk.Toplevel(parent)
        self.top.title("Update Patient")
        self.top.geometry("400x350")
        self.top.resizable(False, False)
        self.top.grab_set()

        self.create_widgets(patient_data)

    def create_widgets(self, patient_data):
        tk.Label(self.top, text="ID:", font=("Arial", 10, "bold")).pack(pady=10)
        self.id_var = tk.StringVar(value=str(patient_data[0]))
        tk.Entry(self.top, textvariable=self.id_var, state="readonly", font=("Arial", 10)).pack(pady=5)

        tk.Label(self.top, text="Name:").pack()
        self.name_var = tk.StringVar(value=patient_data[1])
        tk.Entry(self.top, textvariable=self.name_var, font=("Arial", 10)).pack(pady=5)

        tk.Label(self.top, text="Age:").pack()
        self.age_var = tk.StringVar(value=str(patient_data[2]))
        tk.Entry(self.top, textvariable=self.age_var, font=("Arial", 10)).pack(pady=5)

        tk.Label(self.top, text="Gender:").pack()
        self.gender_var = tk.StringVar(value=patient_data[3])
        ttk.Combobox(self.top, textvariable=self.gender_var, values=["Male", "Female", "Other"], font=("Arial", 10)).pack(pady=5)

        tk.Label(self.top, text="Disease:").pack()
        self.disease_var = tk.StringVar(value=patient_data[4])
        tk.Entry(self.top, textvariable=self.disease_var, font=("Arial", 10)).pack(pady=5)

        button_frame = tk.Frame(self.top)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Save Changes", command=self.save, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=self.cancel, bg="#f44336", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)

    def validate(self):
        name = self.name_var.get().strip()
        age_str = self.age_var.get().strip()
        gender = self.gender_var.get().strip()
        disease = self.disease_var.get().strip()

        if not name:
            messagebox.showerror("Error", "Name is required!")
            return False
        if not age_str.isdigit() or not (0 <= int(age_str) <= 120):
            messagebox.showerror("Error", "Age must be a number between 0-120!")
            return False
        if not gender:
            messagebox.showerror("Error", "Gender is required!")
            return False
        if not disease:
            messagebox.showerror("Error", "Disease is required!")
            return False
        return True

    def save(self):
        if self.validate():
            patient_id = int(self.id_var.get())
            if self.db.update_patient(patient_id, self.name_var.get(), int(self.age_var.get()), 
                                    self.gender_var.get(), self.disease_var.get()):
                self.result = "success"
                self.top.destroy()
            else:
                messagebox.showerror("Error", "Failed to update patient!")

    def cancel(self):
        self.top.destroy()

class MediCareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MediCare Patient Management System")
        self.root.geometry("1000x600")
        self.root.configure(bg="#f0f0f0")

        self.db = PatientDB()
        self.setup_ui()
        self.refresh_table()

    def setup_ui(self):
        title_label = tk.Label(self.root, text="MediCare Patient Management", font=("Arial", 20, "bold"), bg="#f0f0f0", fg="#2c3e50")
        title_label.pack(pady=20)

        btn_frame = tk.Frame(self.root, bg="#f0f0f0")
        btn_frame.pack(pady=10)

        self.add_btn = tk.Button(btn_frame, text="Add Patient", command=self.add_patient, bg="#27ae60", fg="white", font=("Arial", 11, "bold"), width=12, height=2)
        self.add_btn.pack(side=tk.LEFT, padx=10)

        self.update_btn = tk.Button(btn_frame, text="Update Patient", command=self.update_patient, bg="#3498db", fg="white", font=("Arial", 11, "bold"), width=12, height=2, state="disabled")
        self.update_btn.pack(side=tk.LEFT, padx=10)

        self.delete_btn = tk.Button(btn_frame, text="Delete Patient", command=self.delete_patient, bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), width=12, height=2, state="disabled")
        self.delete_btn.pack(side=tk.LEFT, padx=10)

        self.refresh_btn = tk.Button(btn_frame, text="Refresh", command=self.refresh_table, bg="#95a5a6", fg="white", font=("Arial", 11, "bold"), width=12, height=2)
        self.refresh_btn.pack(side=tk.LEFT, padx=10)

        tree_frame = tk.Frame(self.root, bg="#f0f0f0")
        tree_frame.pack(pady=20, padx=20, fill="both", expand=True)

        columns = ("ID", "Name", "Age", "Gender", "Disease")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind('<<TreeviewSelect>>', self.on_selection_change)

    def add_patient(self):
        name = simpledialog.askstring("Add Patient", "Enter patient name:")
        if name and name.strip():
            name = name.strip()
            age = simpledialog.askinteger("Add Patient", "Enter age (0-120):", minvalue=0, maxvalue=120)
            if age is None:
                return
            gender = simpledialog.askstring("Add Patient", "Enter gender (Male/Female/Other):")
            if gender is None:
                return
            disease = simpledialog.askstring("Add Patient", "Enter disease:")
            if disease and disease.strip():
                self.db.add_patient(name, age, gender.strip(), disease.strip())
                self.refresh_table()
                messagebox.showinfo("Success", "Patient added successfully!")

    def update_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a patient to update!")
            return
        
        item = self.tree.item(selected[0])
        patient_data = (int(item['values'][0]), item['values'][1], int(item['values'][2]), 
                       item['values'][3], item['values'][4])
        
        dialog = UpdatePatientDialog(self.root, patient_data, self.db)
        self.root.wait_window(dialog.top)
        if dialog.result == "success":
            self.refresh_table()
            messagebox.showinfo("Success", "Patient updated successfully!")

    def delete_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a patient to delete!")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this patient?"):
            patient_id = int(self.tree.item(selected[0])['values'][0])
            if self.db.delete_patient(patient_id):
                self.refresh_table()
                messagebox.showinfo("Success", "Patient deleted successfully!")
            else:
                messagebox.showerror("Error", "Failed to delete patient!")

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        patients = self.db.get_all_patients()
        for patient in patients:
            self.tree.insert("", "end", values=patient)

    def on_selection_change(self, event):
        selected = self.tree.selection()
        state = "normal" if selected else "disabled"
        self.update_btn.config(state=state)
        self.delete_btn.config(state=state)

    def __del__(self):
        if hasattr(self, 'db'):
            self.db.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = MediCareApp(root)
    root.mainloop()
