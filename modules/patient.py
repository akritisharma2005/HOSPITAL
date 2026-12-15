# modules/patient.py
from tkinter import *
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from database import db
from utils.validators import Validators
from utils.helpers import Helpers
import time
from datetime import datetime

class PatientModule:
    def __init__(self, parent, callback):
        self.parent = parent
        self.callback = callback
        self.total_amount = 0
        self.selected_patient_id = None
        
        # Variables
        self.patient_id = StringVar()
        self.patient_name = StringVar()
        self.age = StringVar()
        self.gender = StringVar()
        self.country_code = StringVar(value="+91")
        self.contact = StringVar()
        self.address = StringVar()
        self.blood_group = StringVar()
        self.emergency_contact = StringVar()
        self.medical_history = StringVar()
        self.allergies = StringVar()
        
        # Vitals variables (UI me dikhenge but database me save nahi honge)
        self.weight = StringVar()
        self.height = StringVar()
        self.blood_pressure = StringVar()
        
        # Prescription variables
        self.tablet_name = StringVar()
        self.ref_no = StringVar()
        self.dose = StringVar()
        self.no_tablets = StringVar()
        self.lot_no = StringVar()
        self.issue_date = StringVar()
        self.exp_date = StringVar()
        self.daily_dose = StringVar()
        self.side_effect = StringVar()
        self.diagnosis = StringVar()
        self.frequency = StringVar()
        self.duration = StringVar()
        self.doctor_name = StringVar()
        self.doctor_reg = StringVar()
        self.price = StringVar()
        self.instructions = StringVar()
        
        # Time variable for sync
        self.current_time = StringVar()
        
        self.setup_ui()
        self.update_time()  # Start time update
    
    def update_time(self):
        """Update time every second (sync with system)"""
        current_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        self.current_time.set(current_time)
        # Update every 1000ms (1 second)
        self.parent.after(1000, self.update_time)
    
    def setup_ui(self):
        """Setup patient module UI"""
        # Title with time
        title_frame = Frame(self.parent, bg='white')
        title_frame.pack(fill=X, pady=10)
        
        # Left side - Title
        title_left = Frame(title_frame, bg='white')
        title_left.pack(side=LEFT)
        
        Label(title_left, text="Patient Registration & Prescription", 
              font=("Segoe UI", 16, "bold"), bg='white',
              fg='#2c3e50').pack()
        
        # Right side - Current Date/Time
        title_right = Frame(title_frame, bg='white')
        title_right.pack(side=RIGHT, padx=20)
        
        Label(title_right, text="🕒", font=("Segoe UI", 14),
              bg='white', fg='#3498db').pack(side=LEFT, padx=5)
        
        self.time_label = Label(title_right, textvariable=self.current_time,
                                font=("Segoe UI", 12, "bold"),
                                bg='white', fg='#2c3e50')
        self.time_label.pack(side=LEFT)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        # Registration Tab
        reg_frame = Frame(self.notebook, bg='white')
        self.notebook.add(reg_frame, text="📝 Registration")
        self.setup_registration_tab(reg_frame)
        
        # Prescription Tab
        pres_frame = Frame(self.notebook, bg='white')
        self.notebook.add(pres_frame, text="💊 Prescription")
        self.setup_prescription_tab(pres_frame)
        
        # Search Tab
        search_frame = Frame(self.notebook, bg='white')
        self.notebook.add(search_frame, text="🔍 Search Patients")
        self.setup_search_tab(search_frame)
    
    def setup_registration_tab(self, parent):
        """Setup patient registration form"""
        # Create scrollable frame
        canvas = Canvas(parent, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient=VERTICAL, command=canvas.yview)
        scrollable_frame = Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Form title with date
        form_header = Frame(scrollable_frame, bg='white')
        form_header.pack(fill=X, padx=20, pady=5)
        
        Label(form_header, text="Patient Registration Form", 
              font=("Segoe UI", 14, "bold"), bg='white',
              fg='#2c3e50').pack(side=LEFT)
        
        Label(form_header, text=f"Date: {datetime.now().strftime('%d-%m-%Y')}",
              font=("Segoe UI", 11), bg='white',
              fg='#7f8c8d').pack(side=RIGHT)
        
        # Form in two columns
        form_frame = Frame(scrollable_frame, bg='white')
        form_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        left_col = Frame(form_frame, bg='white')
        left_col.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        right_col = Frame(form_frame, bg='white')
        right_col.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        # Patient ID (Read-only)
        Label(left_col, text="Patient ID:", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=0, sticky=W, pady=5)
        Entry(left_col, textvariable=self.patient_id,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE,
              state='readonly').grid(row=0, column=1, pady=5, padx=5)
        
        # Patient Name
        Label(left_col, text="Full Name *:", font=("Segoe UI", 10),
              bg='white').grid(row=1, column=0, sticky=W, pady=5)
        Entry(left_col, textvariable=self.patient_name,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=1, column=1, pady=5, padx=5)
        
        # Age
        Label(left_col, text="Age *:", font=("Segoe UI", 10),
              bg='white').grid(row=2, column=0, sticky=W, pady=5)
        Entry(left_col, textvariable=self.age,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=2, column=1, pady=5, padx=5)
        
        # Gender
        Label(left_col, text="Gender:", font=("Segoe UI", 10),
              bg='white').grid(row=3, column=0, sticky=W, pady=5)
        ttk.Combobox(left_col, textvariable=self.gender,
                     values=["Male", "Female", "Other"],
                     font=("Segoe UI", 10), width=28).grid(row=3, column=1, pady=5, padx=5)
        
        # Blood Group
        Label(left_col, text="Blood Group:", font=("Segoe UI", 10),
              bg='white').grid(row=4, column=0, sticky=W, pady=5)
        ttk.Combobox(left_col, textvariable=self.blood_group,
                     values=["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-", ""],
                     font=("Segoe UI", 10), width=28).grid(row=4, column=1, pady=5, padx=5)
        
        # Country Code
        Label(left_col, text="Country Code:", font=("Segoe UI", 10),
              bg='white').grid(row=5, column=0, sticky=W, pady=5)
        ttk.Combobox(left_col, textvariable=self.country_code,
                     values=["+91", "+1", "+44", "+61"],
                     font=("Segoe UI", 10), width=28).grid(row=5, column=1, pady=5, padx=5)
        
        # Contact
        Label(left_col, text="Mobile Number *:", font=("Segoe UI", 10),
              bg='white').grid(row=6, column=0, sticky=W, pady=5)
        Entry(left_col, textvariable=self.contact,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=6, column=1, pady=5, padx=5)
        
        # Emergency Contact
        Label(left_col, text="Emergency Contact:", font=("Segoe UI", 10),
              bg='white').grid(row=7, column=0, sticky=W, pady=5)
        Entry(left_col, textvariable=self.emergency_contact,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=7, column=1, pady=5, padx=5)
        
        # Address
        Label(right_col, text="Address:", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=0, sticky=W, pady=5)
        Entry(right_col, textvariable=self.address,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=0, column=1, pady=5, padx=5)
        
        # Vitals Section (UI me dikhenge but database me save nahi honge)
        vitals_label = Label(right_col, text="Patient Vitals (Optional)", font=("Segoe UI", 11, "bold"),
                            bg='white', fg='#2c3e50')
        vitals_label.grid(row=1, column=0, columnspan=2, sticky=W, pady=(10,5))
        
        # Weight
        Label(right_col, text="Weight (kg):", font=("Segoe UI", 10),
              bg='white').grid(row=2, column=0, sticky=W, pady=5)
        Entry(right_col, textvariable=self.weight,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=2, column=1, pady=5, padx=5)
        
        # Height
        Label(right_col, text="Height (cm):", font=("Segoe UI", 10),
              bg='white').grid(row=3, column=0, sticky=W, pady=5)
        Entry(right_col, textvariable=self.height,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=3, column=1, pady=5, padx=5)
        
        # Blood Pressure
        Label(right_col, text="Blood Pressure:", font=("Segoe UI", 10),
              bg='white').grid(row=4, column=0, sticky=W, pady=5)
        Entry(right_col, textvariable=self.blood_pressure,
              font=("Segoe UI", 10), width=30, bd=2, relief=GROOVE).grid(row=4, column=1, pady=5, padx=5)
        
        # Medical History
        Label(right_col, text="Medical History:", font=("Segoe UI", 10),
              bg='white').grid(row=5, column=0, sticky=W, pady=5)
        self.medical_history_text = Text(right_col, height=3, width=30, font=("Segoe UI", 10),
             bd=2, relief=GROOVE)
        self.medical_history_text.grid(row=5, column=1, pady=5, padx=5)
        
        # Allergies
        Label(right_col, text="Allergies:", font=("Segoe UI", 10),
              bg='white').grid(row=6, column=0, sticky=W, pady=5)
        self.allergies_text = Text(right_col, height=3, width=30, font=("Segoe UI", 10),
             bd=2, relief=GROOVE)
        self.allergies_text.grid(row=6, column=1, pady=5, padx=5)
        
        # Registration timestamp (auto)
        reg_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        Label(right_col, text=f"Registration Time: {reg_time}", 
              font=("Segoe UI", 9, "italic"), bg='white',
              fg='#7f8c8d').grid(row=7, column=0, columnspan=2, pady=10)
        
        # Buttons
        btn_frame = Frame(scrollable_frame, bg='white')
        btn_frame.pack(pady=20)
        
        Button(btn_frame, text="💾 Save Patient", command=self.save_patient,
               bg='#27ae60', fg='white', font=("Segoe UI", 10, "bold"),
               padx=20, pady=10, bd=0).pack(side=LEFT, padx=5)
        
        Button(btn_frame, text="🔄 Reset", command=self.reset_form,
               bg='#f39c12', fg='white', font=("Segoe UI", 10, "bold"),
               padx=20, pady=10, bd=0).pack(side=LEFT, padx=5)
        
        Button(btn_frame, text="📋 View All", command=self.view_patients,
               bg='#3498db', fg='white', font=("Segoe UI", 10, "bold"),
               padx=20, pady=10, bd=0).pack(side=LEFT, padx=5)
    
    def setup_prescription_tab(self, parent):
        """Setup prescription form"""
        # Create scrollable frame for prescription
        canvas = Canvas(parent, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient=VERTICAL, command=canvas.yview)
        scrollable_frame = Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Title with time
        title_frame = Frame(scrollable_frame, bg='white')
        title_frame.pack(fill=X, padx=20, pady=10)
        
        Label(title_frame, text="💊 Prescription Management", 
              font=("Segoe UI", 14, "bold"), bg='white',
              fg='#2c3e50').pack(side=LEFT)
        
        Label(title_frame, text=f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
              font=("Segoe UI", 11), bg='white',
              fg='#7f8c8d').pack(side=RIGHT)
        
        # Patient selection
        select_frame = LabelFrame(scrollable_frame, text="Select Patient", 
                                 font=("Segoe UI", 11, "bold"),
                                 bg='white', padx=10, pady=10)
        select_frame.pack(fill=X, padx=20, pady=10)
        
        # Patient search/select
        search_row = Frame(select_frame, bg='white')
        search_row.pack(fill=X, pady=5)
        
        Label(search_row, text="Patient ID:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        self.pres_patient_id = Entry(search_row, font=("Segoe UI", 10),
                                     width=20, bd=2, relief=GROOVE)
        self.pres_patient_id.pack(side=LEFT, padx=5)
        
        Button(search_row, text="🔍 Load Patient", command=self.load_patient_for_prescription,
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        Button(search_row, text="📋 Select from List", command=self.show_patient_list,
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Patient info display
        self.pres_info_frame = Frame(select_frame, bg='#f0f0f0', relief=GROOVE, bd=1)
        self.pres_info_frame.pack(fill=X, pady=5)
        
        self.pres_info_label = Label(self.pres_info_frame, text="No patient selected", 
                                     font=("Segoe UI", 10), bg='#f0f0f0', pady=5)
        self.pres_info_label.pack()
        
        # Message
        info_label = Label(scrollable_frame, 
                          text="For full prescription management with medicines table, please use the Prescription tab from main menu",
                          font=("Segoe UI", 11), bg='white', fg='gray', wraplength=800)
        info_label.pack(pady=20)
    
    def show_patient_list(self):
        """Show patient list dialog for prescription"""
        # Create a new top-level window
        dialog = Toplevel(self.parent)
        dialog.title("Select Patient")
        dialog.geometry("600x400")
        dialog.configure(bg='white')
        
        # Center the dialog
        dialog.transient(self.parent)
        dialog.grab_set()
        
        Label(dialog, text="Select a Patient", font=("Segoe UI", 14, "bold"),
              bg='white', fg='#2c3e50').pack(pady=10)
        
        # Search
        search_frame = Frame(dialog, bg='white')
        search_frame.pack(fill=X, padx=10, pady=5)
        
        Label(search_frame, text="Search:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT)
        
        search_var = StringVar()
        search_entry = Entry(search_frame, textvariable=search_var,
                            font=("Segoe UI", 10), width=30)
        search_entry.pack(side=LEFT, padx=5)
        
        # Treeview
        tree_frame = Frame(dialog, bg='white')
        tree_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Name', 'Age', 'Gender', 'Contact')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        
        tree.pack(side=LEFT, fill=BOTH, expand=True)
        vsb.pack(side=RIGHT, fill=Y)
        
        # Load patients
        patients = db.get_patients(limit=100)
        if patients:
            for p in patients:
                tree.insert('', 'end', values=(
                    f"PID{p['id']:04d}",
                    p['patient_name'],
                    p['age'],
                    p['gender'],
                    p['contact']
                ))
        
        # Buttons
        btn_frame = Frame(dialog, bg='white')
        btn_frame.pack(pady=10)
        
        def select_patient():
            selected = tree.focus()
            if selected:
                values = tree.item(selected)['values']
                patient_id = values[0]
                self.pres_patient_id.delete(0, END)
                self.pres_patient_id.insert(0, patient_id)
                self.load_patient_for_prescription()
                dialog.destroy()
        
        Button(btn_frame, text="Select", command=select_patient,
               bg='#27ae60', fg='white', padx=20, pady=5).pack(side=LEFT, padx=5)
        
        Button(btn_frame, text="Cancel", command=dialog.destroy,
               bg='#e74c3c', fg='white', padx=20, pady=5).pack(side=LEFT, padx=5)
    
    def load_patient_for_prescription(self):
        """Load patient for prescription"""
        patient_id_input = self.pres_patient_id.get()
        if patient_id_input:
            try:
                # Remove 'PID' prefix if present
                if patient_id_input.startswith('PID'):
                    patient_id = int(patient_id_input.replace('PID', ''))
                else:
                    patient_id = int(patient_id_input)
                
                patient = db.get_patient_by_id(patient_id)
                if patient and len(patient) > 0:
                    patient = patient[0]
                    self.selected_patient_id = patient_id
                    
                    # Load patient data into variables
                    self.patient_name.set(patient.get('patient_name', ''))
                    self.age.set(patient.get('age', ''))
                    self.gender.set(patient.get('gender', ''))
                    self.blood_group.set(patient.get('blood_group', ''))
                    self.contact.set(patient.get('contact', ''))
                    self.address.set(patient.get('address', ''))
                    
                    # Load vitals if available (UI me dikhenge)
                    self.weight.set(patient.get('weight', ''))
                    self.height.set(patient.get('height', ''))
                    self.blood_pressure.set(patient.get('blood_pressure', ''))
                    
                    self.pres_info_label.config(
                        text=f"Loaded: {patient['patient_name']} (Age: {patient['age']}, Blood Group: {patient.get('blood_group', 'N/A')})",
                        fg='#27ae60'
                    )
                    
                    messagebox.showinfo("Success", f"Patient {patient['patient_name']} loaded successfully!")
                else:
                    self.pres_info_label.config(text="Patient not found!", fg='#e74c3c')
                    messagebox.showerror("Error", "Patient not found!")
            except ValueError:
                self.pres_info_label.config(text="Invalid Patient ID!", fg='#e74c3c')
                messagebox.showerror("Error", "Invalid Patient ID!")
            except Exception as e:
                self.pres_info_label.config(text=f"Error: {str(e)}", fg='#e74c3c')
                messagebox.showerror("Error", f"Failed to load patient: {str(e)}")
    
    def setup_search_tab(self, parent):
        """Setup search interface"""
        # Search bar with time
        search_header = Frame(parent, bg='white')
        search_header.pack(fill=X, padx=20, pady=10)
        
        Label(search_header, text="🔍 Patient Search", 
              font=("Segoe UI", 14, "bold"), bg='white',
              fg='#2c3e50').pack(side=LEFT)
        
        Label(search_header, text=f"As of {datetime.now().strftime('%d-%m-%Y %H:%M')}",
              font=("Segoe UI", 10, "italic"), bg='white',
              fg='#7f8c8d').pack(side=RIGHT)
        
        # Search bar
        search_frame = Frame(parent, bg='white')
        search_frame.pack(fill=X, padx=20, pady=5)
        
        Label(search_frame, text="Search by Name or ID:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT)
        
        self.search_var = StringVar()
        self.search_var.trace('w', self.search_patients)
        
        Entry(search_frame, textvariable=self.search_var,
              font=("Segoe UI", 10), width=40, bd=2, relief=GROOVE).pack(side=LEFT, padx=5)
        
        Button(search_frame, text="🔄 Refresh", command=self.refresh_search,
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Results count
        self.result_count = Label(parent, text="", font=("Segoe UI", 9, "italic"),
                                 bg='white', fg='#7f8c8d')
        self.result_count.pack(anchor=W, padx=20)
        
        # Results table
        table_frame = Frame(parent, bg='white')
        table_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Create frame for treeview and scrollbars
        tree_container = Frame(table_frame, bg='white')
        tree_container.pack(fill=BOTH, expand=True)
        
        # Treeview
        columns = ('ID', 'Name', 'Age', 'Gender', 'Blood Group', 'Contact', 'Doctor', 'Amount')
        self.tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=15)
        
        # Set column headings and widths
        column_widths = [80, 150, 50, 70, 80, 100, 120, 100]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_container, orient='vertical', command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_container, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # Bind double-click
        self.tree.bind('<Double-1>', self.load_patient)
        
        # Add Delete Button
        delete_frame = Frame(parent, bg='white')
        delete_frame.pack(fill=X, padx=20, pady=10)
        
        Button(delete_frame, text="🗑️ Delete Selected Patient", command=self.delete_selected_patient,
               bg='#e74c3c', fg='white', font=("Segoe UI", 10, "bold"),
               padx=20, pady=8, bd=0).pack(side=RIGHT)
        
        Label(delete_frame, text="Select a patient and click Delete to remove", 
              font=("Segoe UI", 9, "italic"), bg='white', fg='#7f8c8d').pack(side=LEFT)
    
    def delete_selected_patient(self):
        """Delete selected patient from database - FIXED VERSION"""
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a patient to delete")
            return
        
        # Get patient details
        values = self.tree.item(selected)['values']
        if values and values[0] != 'No records found':
            patient_id_str = values[0]
            patient_name = values[1]
            
            try:
                patient_id = int(patient_id_str.replace('PID', ''))
            except:
                messagebox.showerror("Error", "Invalid patient ID")
                return
            
            # Confirm deletion
            result = messagebox.askyesno(
                "Confirm Delete", 
                f"Are you sure you want to delete patient {patient_name} (ID: {patient_id_str})?\n\n"
                "This will also delete all prescriptions associated with this patient.\n"
                "This action cannot be undone!"
            )
            
            if result:
                try:
                    # Delete from database
                    delete_result = db.delete_patient(patient_id)
                    
                    if delete_result:
                        messagebox.showinfo("Success", f"Patient {patient_name} deleted successfully!")
                        
                        # Refresh the search results
                        self.search_patients()
                        
                        # Clear form if this patient was loaded
                        if self.selected_patient_id == patient_id:
                            self.reset_form()
                            self.selected_patient_id = None
                        
                        # Call the callback to refresh dashboard
                        if self.callback:
                            print("🔄 Calling dashboard refresh callback")
                            self.callback()
                        else:
                            print("⚠️ No callback registered")
                    else:
                        messagebox.showerror("Error", "Failed to delete patient. Patient may not exist.")
                        
                except Exception as e:
                    print(f"❌ Error deleting patient: {e}")
                    messagebox.showerror("Error", f"Failed to delete patient: {str(e)}")
        else:
            messagebox.showwarning("Warning", "Invalid patient selection")
    
    def save_patient(self):
        """Save patient data with all fields"""
        # Validate inputs
        if not self.patient_name.get():
            messagebox.showerror("Error", "Patient name is required")
            return
        
        valid, msg = Validators.validate_age(self.age.get())
        if not valid:
            messagebox.showerror("Error", msg)
            return
        
        valid, msg = Validators.validate_contact(self.contact.get())
        if not valid:
            messagebox.showerror("Error", msg)
            return
        
        try:
            # Get text from Text widgets (not saving to DB, just for display)
            medical_history = self.medical_history_text.get("1.0", "end-1c") if hasattr(self, 'medical_history_text') else ''
            allergies = self.allergies_text.get("1.0", "end-1c") if hasattr(self, 'allergies_text') else ''
            
            # Prepare data according to your table structure (23 fields)
            # Order: patient_name, age, gender, country_code, contact, address,
            # tablet_name, ref_no, dose, no_tablets, lot_no, issue_date, exp_date,
            # daily_dose, side_effect, diagnosis, frequency, duration,
            # doctor_name, doctor_reg, total_amount, blood_group, created_date
            data = (
                self.patient_name.get() or '',                    # patient_name
                self.age.get() or '0',                             # age
                self.gender.get() or '',                           # gender
                self.country_code.get() or '+91',                  # country_code
                self.contact.get() or '',                          # contact
                self.address.get() or '',                          # address
                '',                                                 # tablet_name (optional)
                '',                                                 # ref_no (optional)
                '',                                                 # dose (optional)
                '',                                                 # no_tablets (optional)
                '',                                                 # lot_no (optional)
                datetime.now().strftime('%Y-%m-%d'),               # issue_date (current date)
                '',                                                 # exp_date (optional)
                '',                                                 # daily_dose (optional)
                '',                                                 # side_effect (optional)
                '',                                                 # diagnosis (optional)
                '',                                                 # frequency (optional)
                '',                                                 # duration (optional)
                self.doctor_name.get() if self.doctor_name.get() else '',  # doctor_name
                self.doctor_reg.get() if self.doctor_reg.get() else '',    # doctor_reg
                0,                                                          # total_amount
                self.blood_group.get() or '',                               # blood_group
                datetime.now().strftime('%Y-%m-%d')                         # created_date
            )
            
            print("Saving patient with data:", data)  # Debugging ke liye
            print(f"Number of fields: {len(data)}")  # Should be 23
            
            # Save to database
            result = db.save_patient(data)
            
            if result:
                messagebox.showinfo("Success", "Patient saved successfully!")
                self.reset_form()
                self.search_patients()
                if self.callback:
                    self.callback()
                # Switch to search tab to view all patients
                if hasattr(self, 'notebook'):
                    self.notebook.select(2)  # Index 2 = Search tab
            else:
                messagebox.showerror("Error", "Failed to save patient. Please check database connection.")
                
        except Exception as e:
            print(f"Error in save_patient: {e}")
            messagebox.showerror("Error", f"Failed to save patient: {str(e)}")
    
    def search_patients(self, *args):
        """Search patients"""
        search_term = self.search_var.get() if hasattr(self, 'search_var') else ''
        
        try:
            if search_term:
                results = db.search_patients(search_term)
            else:
                results = db.get_patients()
            
            # Clear tree
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Add results
            if results:
                for row in results:
                    self.tree.insert('', 'end', values=(
                        f"PID{row['id']:04d}", 
                        row['patient_name'] or '-', 
                        row['age'] or '-',
                        row['gender'] or '-',
                        row.get('blood_group', '-') or '-',
                        row['contact'] or '-', 
                        row['doctor_name'] or '-',
                        Helpers.format_currency(row['total_amount'] or 0)
                    ))
                self.result_count.config(text=f"Found {len(results)} record(s)")
            else:
                self.tree.insert('', 'end', values=('No records found', '', '', '', '', '', '', ''))
                self.result_count.config(text="Found 0 records")
                
        except Exception as e:
            print(f"Error searching patients: {e}")
            self.result_count.config(text="Error loading records")
    
    def refresh_search(self):
        """Refresh search results"""
        self.search_var.set('')
        self.search_patients()
    
    def load_patient(self, event):
        """Load selected patient"""
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected)['values']
            if values and values[0] != 'No records found':
                try:
                    patient_id_str = values[0]
                    patient_id = int(patient_id_str.replace('PID', ''))
                    
                    # Get patient details
                    patient = db.get_patient_by_id(patient_id)
                    if patient and len(patient) > 0:
                        patient = patient[0]
                        
                        # Load into form
                        self.patient_id.set(f"PID{patient['id']:04d}")
                        self.patient_name.set(patient['patient_name'] or '')
                        self.age.set(patient['age'] or '')
                        self.gender.set(patient['gender'] or '')
                        self.contact.set(patient['contact'] or '')
                        self.address.set(patient['address'] or '')
                        self.blood_group.set(patient.get('blood_group', '') or '')
                        # Vitals fields - agar database me hain to load karo
                        self.weight.set(patient.get('weight', '') or '')
                        self.height.set(patient.get('height', '') or '')
                        self.blood_pressure.set(patient.get('blood_pressure', '') or '')
                        self.doctor_name.set(patient['doctor_name'] or '')
                        self.doctor_reg.set(patient['doctor_reg'] or '')
                        
                        self.selected_patient_id = patient_id
                        
                        messagebox.showinfo("Success", "Patient loaded successfully!")
                        
                        # Switch to registration tab
                        if hasattr(self, 'notebook'):
                            self.notebook.select(0)  # Index 0 = Registration tab
                            
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to load patient: {str(e)}")
    
    def reset_form(self):
        """Reset all form fields"""
        self.patient_name.set('')
        self.age.set('')
        self.gender.set('')
        self.contact.set('')
        self.address.set('')
        self.blood_group.set('')
        self.emergency_contact.set('')
        self.weight.set('')
        self.height.set('')
        self.blood_pressure.set('')
        self.doctor_name.set('')
        self.doctor_reg.set('')
        self.country_code.set('+91')
        self.selected_patient_id = None
        
        # Clear text widgets
        if hasattr(self, 'medical_history_text'):
            self.medical_history_text.delete("1.0", "end")
        if hasattr(self, 'allergies_text'):
            self.allergies_text.delete("1.0", "end")
    
    def view_patients(self):
        """View all patients"""
        if hasattr(self, 'search_var'):
            self.search_var.set('')
        self.search_patients()
        # Switch to search tab
        if hasattr(self, 'notebook'):
            self.notebook.select(2)  # Index 2 = Search tab