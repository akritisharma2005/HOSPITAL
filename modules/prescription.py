# modules/prescription.py
from tkinter import *
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from database import db
from utils.validators import Validators
from utils.helpers import Helpers
from utils.pdf_generator import PDFGenerator
from datetime import datetime

class PrescriptionModule:
    def __init__(self, parent, callback=None):
        self.parent = parent
        self.callback = callback
        self.total_amount = 0
        self.selected_patient_id = None
        self.pdf_gen = PDFGenerator()
        
        # Variables
        self.search_var = StringVar()
        self.patient_id_var = StringVar()
        self.patient_name_var = StringVar()
        self.doctor_name = StringVar()
        self.doctor_reg = StringVar()
        self.diagnosis = StringVar()
        self.tablet_name = StringVar()
        self.dose = StringVar()
        self.frequency = StringVar()
        self.duration = StringVar()
        self.price = StringVar()
        self.issue_date = StringVar()
        self.exp_date = StringVar()
        self.side_effect = StringVar()
        self.instructions = StringVar()
        self.blood_group = StringVar()
        self.weight = StringVar()
        self.height = StringVar()
        self.blood_pressure = StringVar()
        
        # Set default dates
        self.issue_date.set(Helpers.get_current_date())
        
        self.setup_ui()
        self.load_patients_list()  # Load patients on startup
    
    def setup_ui(self):
        """Setup prescription module UI with scrollbar"""
        # Title
        title_frame = Frame(self.parent, bg='white')
        title_frame.pack(fill=X, pady=10)
        
        Label(title_frame, text="Prescription Management", 
              font=("Segoe UI", 16, "bold"), bg='white',
              fg='#2c3e50').pack()
        
        # Create main canvas with scrollbar
        main_canvas = Canvas(self.parent, bg='white', highlightthickness=0)
        main_scrollbar = ttk.Scrollbar(self.parent, orient=VERTICAL, command=main_canvas.yview)
        main_scrollable_frame = Frame(main_canvas, bg='white')
        
        main_scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=main_scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=main_scrollbar.set)
        
        main_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        main_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Bind mousewheel for scrolling
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Patient Selection Section
        self.create_patient_selection(main_scrollable_frame)
        
        # Vitals Section
        self.create_vitals_section(main_scrollable_frame)
        
        # Prescription Form
        self.create_prescription_form(main_scrollable_frame)
        
        # Medicine Table
        self.create_medicine_table(main_scrollable_frame)
        
        # Action Buttons
        self.create_action_buttons(main_scrollable_frame)
    
    def create_patient_selection(self, parent):
        """Create patient selection section"""
        select_frame = LabelFrame(parent, text="Select Patient", 
                                 font=("Segoe UI", 11, "bold"),
                                 bg='white', padx=10, pady=10)
        select_frame.pack(fill=X, padx=20, pady=10)
        
        # Patient dropdown
        row1 = Frame(select_frame, bg='white')
        row1.pack(fill=X, pady=5)
        
        Label(row1, text="Select Patient:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        self.patient_combo = ttk.Combobox(row1, textvariable=self.patient_id_var,
                                          font=("Segoe UI", 10), width=50)
        self.patient_combo.pack(side=LEFT, padx=5)
        self.patient_combo.bind('<<ComboboxSelected>>', self.on_patient_select)
        
        # Refresh button
        Button(row1, text="🔄 Refresh List", command=self.load_patients_list,
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        Button(row1, text="📋 Load Details", command=self.load_patient_details,
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Patient info display
        self.info_frame = Frame(select_frame, bg='#f0f0f0', relief=GROOVE, bd=1)
        self.info_frame.pack(fill=X, pady=5)
        
        self.info_label = Label(self.info_frame, text="No patient selected", 
                                font=("Segoe UI", 10), bg='#f0f0f0', pady=5)
        self.info_label.pack()
    
    def create_vitals_section(self, parent):
        """Create patient vitals section"""
        vitals_frame = LabelFrame(parent, text="Patient Vitals", 
                                  font=("Segoe UI", 11, "bold"),
                                  bg='white', padx=10, pady=10)
        vitals_frame.pack(fill=X, padx=20, pady=10)
        
        # Create 4 columns for vitals
        columns = Frame(vitals_frame, bg='white')
        columns.pack(fill=X)
        
        # Blood Group
        Label(columns, text="Blood Group:", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=0, sticky=W, padx=5)
        self.blood_group_combo = ttk.Combobox(columns, textvariable=self.blood_group,
                                            values=["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-", "Unknown"],
                                            font=("Segoe UI", 10), width=12)
        self.blood_group_combo.grid(row=0, column=1, padx=5)
        
        # Weight
        Label(columns, text="Weight (kg):", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=2, sticky=W, padx=5)
        Entry(columns, textvariable=self.weight, font=("Segoe UI", 10),
              width=12, bd=2, relief=GROOVE).grid(row=0, column=3, padx=5)
        
        # Height
        Label(columns, text="Height (cm):", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=4, sticky=W, padx=5)
        Entry(columns, textvariable=self.height, font=("Segoe UI", 10),
              width=12, bd=2, relief=GROOVE).grid(row=0, column=5, padx=5)
        
        # Blood Pressure
        Label(columns, text="BP:", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=6, sticky=W, padx=5)
        Entry(columns, textvariable=self.blood_pressure, font=("Segoe UI", 10),
              width=12, bd=2, relief=GROOVE).grid(row=0, column=7, padx=5)
    
    def create_prescription_form(self, parent):
        """Create prescription form"""
        form_frame = LabelFrame(parent, text="Prescription Details", 
                               font=("Segoe UI", 11, "bold"),
                               bg='white', padx=20, pady=10)
        form_frame.pack(fill=X, padx=20, pady=10)
        
        # Create two columns
        left_form = Frame(form_frame, bg='white')
        left_form.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
        
        right_form = Frame(form_frame, bg='white')
        right_form.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
        
        # Left column fields
        left_fields = [
            ("Doctor Name *", self.doctor_name),
            ("Doctor Reg No", self.doctor_reg),
            ("Diagnosis", self.diagnosis),
            ("Issue Date", self.issue_date, "date"),
            ("Expiry Date", self.exp_date, "date")
        ]
        
        for i, field in enumerate(left_fields):
            Label(left_form, text=field[0], font=("Segoe UI", 10),
                  bg='white').grid(row=i, column=0, sticky=W, pady=5)
            
            if len(field) == 3 and field[2] == "date":
                DateEntry(left_form, textvariable=field[1], width=27,
                         background='#3498db', foreground='white',
                         borderwidth=2).grid(row=i, column=1, pady=5, padx=5)
            else:
                Entry(left_form, textvariable=field[1], font=("Segoe UI", 10),
                     width=30, bd=2, relief=GROOVE).grid(row=i, column=1, pady=5, padx=5)
        
        # Right column fields
        medicine_row = 0
        Label(right_form, text="Medicine Name *:", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        Entry(right_form, textvariable=self.tablet_name, font=("Segoe UI", 10),
              width=30, bd=2, relief=GROOVE).grid(row=medicine_row, column=1, pady=5, padx=5)
        
        medicine_row += 1
        Label(right_form, text="Dose:", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        Entry(right_form, textvariable=self.dose, font=("Segoe UI", 10),
              width=30, bd=2, relief=GROOVE).grid(row=medicine_row, column=1, pady=5, padx=5)
        
        medicine_row += 1
        Label(right_form, text="Frequency:", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        ttk.Combobox(right_form, textvariable=self.frequency,
                     values=["1-0-0", "1-0-1", "1-1-1", "0-0-1", "1-1-0", "As Directed"],
                     font=("Segoe UI", 10), width=28).grid(row=medicine_row, column=1, pady=5, padx=5)
        
        medicine_row += 1
        Label(right_form, text="Duration:", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        ttk.Combobox(right_form, textvariable=self.duration,
                     values=["3 Days", "5 Days", "7 Days", "10 Days", "15 Days", "1 Month", "2 Months", "3 Months"],
                     font=("Segoe UI", 10), width=28).grid(row=medicine_row, column=1, pady=5, padx=5)
        
        medicine_row += 1
        Label(right_form, text="Price (₹):", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        Entry(right_form, textvariable=self.price, font=("Segoe UI", 10),
              width=30, bd=2, relief=GROOVE).grid(row=medicine_row, column=1, pady=5, padx=5)
        
        medicine_row += 1
        Label(right_form, text="Side Effects:", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        Entry(right_form, textvariable=self.side_effect, font=("Segoe UI", 10),
              width=30, bd=2, relief=GROOVE).grid(row=medicine_row, column=1, pady=5, padx=5)
        
        medicine_row += 1
        Label(right_form, text="Instructions:", font=("Segoe UI", 10),
              bg='white').grid(row=medicine_row, column=0, sticky=W, pady=5)
        self.instructions_text = Text(right_form, height=3, width=30, font=("Segoe UI", 10),
             bd=2, relief=GROOVE)
        self.instructions_text.grid(row=medicine_row, column=1, pady=5, padx=5)
        
        # Add Medicine button
        Button(form_frame, text="➕ Add Medicine to List", 
               command=self.add_medicine,
               bg='#27ae60', fg='white', font=("Segoe UI", 11, "bold"),
               padx=30, pady=10, bd=0).pack(pady=10)
    
    def create_medicine_table(self, parent):
        """Create medicine table"""
        table_frame = LabelFrame(parent, text="Prescribed Medicines", 
                                font=("Segoe UI", 11, "bold"),
                                bg='white', padx=10, pady=10)
        table_frame.pack(fill=X, padx=20, pady=10)
        
        # Treeview with scrollbar
        tree_frame = Frame(table_frame, bg='white')
        tree_frame.pack(fill=X, pady=5)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame)
        vsb.pack(side=RIGHT, fill=Y)
        
        hsb = ttk.Scrollbar(tree_frame, orient=HORIZONTAL)
        hsb.pack(side=BOTTOM, fill=X)
        
        # Treeview
        self.med_table = ttk.Treeview(tree_frame,
                                      columns=("name", "dose", "freq", "dur", "price"),
                                      show="headings", height=8,
                                      yscrollcommand=vsb.set,
                                      xscrollcommand=hsb.set)
        
        # Configure columns
        columns = [
            ("name", "Medicine Name", 200),
            ("dose", "Dose", 100),
            ("freq", "Frequency", 120),
            ("dur", "Duration", 100),
            ("price", "Price (₹)", 100)
        ]
        
        for col, text, width in columns:
            self.med_table.heading(col, text=text)
            self.med_table.column(col, width=width, anchor='center')
        
        self.med_table.pack(side=LEFT, fill=BOTH, expand=True)
        
        # Configure scrollbars
        vsb.config(command=self.med_table.yview)
        hsb.config(command=self.med_table.xview)
        
        # Button frame
        btn_frame = Frame(table_frame, bg='white')
        btn_frame.pack(pady=5)
        
        Button(btn_frame, text="❌ Remove Selected", command=self.remove_medicine,
               bg='#e74c3c', fg='white', font=("Segoe UI", 10),
               padx=20, bd=0).pack(side=LEFT, padx=5)
        
        Button(btn_frame, text="🗑️ Clear All", command=self.clear_medicines,
               bg='#f39c12', fg='white', font=("Segoe UI", 10),
               padx=20, bd=0).pack(side=LEFT, padx=5)
        
        # Total amount
        total_frame = Frame(table_frame, bg='white')
        total_frame.pack(fill=X, pady=5)
        
        Label(total_frame, text="Total Amount:", font=("Segoe UI", 12, "bold"),
              bg='white').pack(side=LEFT, padx=5)
        
        self.total_label = Label(total_frame, text="₹0", font=("Segoe UI", 12, "bold"),
                                fg='#27ae60', bg='white')
        self.total_label.pack(side=LEFT, padx=5)
    
    def create_action_buttons(self, parent):
        """Create action buttons"""
        btn_frame = Frame(parent, bg='white')
        btn_frame.pack(pady=20)
        
        buttons = [
            ("💾 Save Prescription", self.save_prescription, '#27ae60'),
            ("📄 Generate PDF", self.generate_pdf, '#3498db'),
            ("🖨️ Print", self.print_prescription, '#9b59b6'),
            ("✉️ Email", self.email_prescription, '#f39c12'),
            ("🔄 Reset", self.reset_form, '#e74c3c')
        ]
        
        for text, command, color in buttons:
            btn = Button(btn_frame, text=text, command=command,
                        bg=color, fg='white', font=("Segoe UI", 10, "bold"),
                        padx=20, pady=10, bd=0)
            btn.pack(side=LEFT, padx=5)
    
    def load_patients_list(self):
        """Load patients into combobox - FIXED VERSION"""
        try:
            # Clear existing values
            self.patient_combo['values'] = []
            
            # Get fresh list of patients
            patients = db.get_patients(limit=100)
            
            if patients and len(patients) > 0:
                patient_list = []
                for p in patients:
                    # Format: PID0001 - Patient Name (Age: 25)
                    display_text = f"PID{p['id']:04d} - {p['patient_name']} (Age: {p['age']})"
                    patient_list.append(display_text)
                
                self.patient_combo['values'] = patient_list
                print(f"✅ Loaded {len(patients)} patients into combobox")  # Debug
                
                # Auto-select first patient if available
                if len(patient_list) > 0:
                    self.patient_combo.current(0)
                    self.load_patient_details()  # Auto-load first patient
            else:
                print("⚠️ No patients found in database")
                self.patient_combo['values'] = ['No patients found']
                
        except Exception as e:
            print(f"❌ Error loading patients: {e}")
            messagebox.showerror("Error", f"Failed to load patients: {str(e)}")
    
    def on_patient_select(self, event):
        """Handle patient selection from combobox"""
        self.load_patient_details()
    
    def load_patient_details(self):
        """Load selected patient details - FIXED VERSION"""
        selection = self.patient_combo.get()
        
        if not selection or selection == 'No patients found':
            messagebox.showwarning("Warning", "No patient selected")
            return
        
        try:
            # Extract patient ID from selection (format: PID0001 - Name (Age: 25))
            import re
            match = re.search(r'PID(\d+)', selection)
            if match:
                patient_id = int(match.group(1))
                self.selected_patient_id = patient_id
                
                print(f"Loading patient ID: {patient_id}")  # Debug
                
                # Get patient details from database
                patient_result = db.get_patient_by_id(patient_id)
                
                if patient_result and len(patient_result) > 0:
                    patient = patient_result[0]
                    
                    # Update UI with patient data
                    self.patient_name_var.set(patient.get('patient_name', ''))
                    
                    # Load blood group if available
                    if patient.get('blood_group'):
                        self.blood_group.set(patient['blood_group'])
                    
                    # Load existing prescriptions if any
                    self.load_existing_prescription(patient_id)
                    
                    # Update info label with patient details
                    info_text = (f"Selected: {patient['patient_name']} | "
                                f"Age: {patient.get('age', 'N/A')} | "
                                f"Contact: {patient.get('contact', 'N/A')}")
                    self.info_label.config(text=info_text, fg='#27ae60')
                    
                    print(f"✅ Patient loaded: {patient['patient_name']}")  # Debug
                    
                    # Optional success message (commented out to avoid too many popups)
                    # messagebox.showinfo("Success", f"Patient {patient['patient_name']} loaded successfully!")
                else:
                    self.info_label.config(text="Patient details not found!", fg='#e74c3c')
                    messagebox.showerror("Error", f"Patient with ID {patient_id} not found in database")
            else:
                self.info_label.config(text="Invalid patient selection format", fg='#e74c3c')
                
        except Exception as e:
            print(f"❌ Error loading patient details: {e}")
            self.info_label.config(text=f"Error: {str(e)[:50]}", fg='#e74c3c')
            messagebox.showerror("Error", f"Failed to load patient: {str(e)}")
    
    def load_existing_prescription(self, patient_id):
        """Load existing prescription for patient"""
        try:
            medicines = db.get_patient_medicines(patient_id)
            if medicines and len(medicines) > 0:
                self.clear_medicines()  # Clear existing medicines
                for med in medicines:
                    price = float(med['price']) if med['price'] else 0
                    self.med_table.insert("", "end", values=(
                        med['medicine_name'],
                        med['dose'] or '',
                        med['frequency'] or '',
                        med['duration'] or '',
                        f"{price:.2f}"
                    ))
                    self.total_amount += price
                self.total_label.config(text=f"₹{self.total_amount:.2f}")
                print(f"✅ Loaded {len(medicines)} existing medicines")  # Debug
        except Exception as e:
            print(f"Error loading prescription: {e}")
    
    def add_medicine(self):
        """Add medicine to table"""
        if not self.tablet_name.get():
            messagebox.showerror("Error", "Please enter medicine name")
            return
        
        # Validate price
        price = 0
        if self.price.get():
            try:
                price = float(self.price.get())
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid price")
                return
        
        self.med_table.insert("", "end", values=(
            self.tablet_name.get(),
            self.dose.get() or "1",
            self.frequency.get() or "1-0-0",
            self.duration.get() or "3 Days",
            f"{price:.2f}"
        ))
        
        self.total_amount += price
        self.total_label.config(text=f"₹{self.total_amount:.2f}")
        
        # Clear medicine fields
        self.tablet_name.set("")
        self.dose.set("")
        self.frequency.set("")
        self.duration.set("")
        self.price.set("")
    
    def remove_medicine(self):
        """Remove selected medicine"""
        selected = self.med_table.focus()
        if selected:
            values = self.med_table.item(selected)['values']
            price = float(values[4])
            self.total_amount -= price
            self.med_table.delete(selected)
            self.total_label.config(text=f"₹{self.total_amount:.2f}")
    
    def clear_medicines(self):
        """Clear all medicines"""
        if messagebox.askyesno("Confirm", "Clear all medicines?"):
            self.med_table.delete(*self.med_table.get_children())
            self.total_amount = 0
            self.total_label.config(text="₹0")
    
    def save_prescription(self):
        """Save prescription to database"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Please select a patient first")
            return
        
        if not self.med_table.get_children():
            messagebox.showerror("Error", "Please add at least one medicine")
            return
        
        if not self.doctor_name.get():
            messagebox.showerror("Error", "Doctor name is required")
            return
        
        conn = None
        cursor = None
        
        try:
            conn = db.connect()
            cursor = conn.cursor()
            
            # First, check if columns exist in patients table
            cursor.execute("SHOW COLUMNS FROM patients LIKE 'blood_group'")
            has_blood_group = cursor.fetchone() is not None
            
            cursor.execute("SHOW COLUMNS FROM patients LIKE 'weight'")
            has_weight = cursor.fetchone() is not None
            
            cursor.execute("SHOW COLUMNS FROM patients LIKE 'height'")
            has_height = cursor.fetchone() is not None
            
            cursor.execute("SHOW COLUMNS FROM patients LIKE 'blood_pressure'")
            has_bp = cursor.fetchone() is not None
            
            # Build dynamic update query based on existing columns
            update_fields = ["doctor_name=%s", "doctor_reg=%s", "diagnosis=%s", 
                           "issue_date=%s", "side_effect=%s", "total_amount=%s"]
            params = [self.doctor_name.get(), self.doctor_reg.get(), self.diagnosis.get(),
                     self.issue_date.get() or Helpers.get_current_date(),
                     self.side_effect.get(), self.total_amount]
            
            if has_blood_group:
                update_fields.append("blood_group=%s")
                params.append(self.blood_group.get())
            
            if has_weight:
                update_fields.append("weight=%s")
                params.append(self.weight.get())
            
            if has_height:
                update_fields.append("height=%s")
                params.append(self.height.get())
            
            if has_bp:
                update_fields.append("blood_pressure=%s")
                params.append(self.blood_pressure.get())
            
            params.append(self.selected_patient_id)
            
            update_query = f"""
                UPDATE patients 
                SET {', '.join(update_fields)}
                WHERE id=%s
            """
            
            cursor.execute(update_query, params)
            
            # Delete old medicines
            cursor.execute("DELETE FROM medicines WHERE patient_id=%s", 
                         (self.selected_patient_id,))
            
            # Insert new medicines
            for item in self.med_table.get_children():
                values = self.med_table.item(item)['values']
                cursor.execute("""
                    INSERT INTO medicines 
                    (patient_id, medicine_name, dose, frequency, duration, price)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (self.selected_patient_id, values[0], values[1], 
                     values[2], values[3], float(values[4])))
            
            conn.commit()
            messagebox.showinfo("Success", "Prescription saved successfully!")
            
            if self.callback:
                self.callback()
            
        except Exception as e:
            if conn:
                conn.rollback()
            print(f"❌ Error saving prescription: {e}")
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
        finally:
            if cursor:
                cursor.close()
    
    def generate_pdf(self):
        """Generate PDF prescription with all details"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Please select a patient first")
            return
        
        if not self.med_table.get_children():
            messagebox.showerror("Error", "No medicines to generate PDF")
            return
        
        try:
            # Get patient data
            patient_result = db.get_patient_by_id(self.selected_patient_id)
            if not patient_result or len(patient_result) == 0:
                messagebox.showerror("Error", "Patient not found")
                return
            
            patient = patient_result[0]
            
            # Get medicines
            medicines = []
            for item in self.med_table.get_children():
                values = self.med_table.item(item)['values']
                medicines.append({
                    'medicine_name': values[0],
                    'dose': values[1],
                    'frequency': values[2],
                    'duration': values[3],
                    'price': float(values[4])
                })
            
            # Add all details to patient data
            patient['doctor_name'] = self.doctor_name.get()
            patient['doctor_reg'] = self.doctor_reg.get()
            patient['diagnosis'] = self.diagnosis.get()
            patient['side_effect'] = self.side_effect.get()
            patient['blood_group'] = self.blood_group.get()
            patient['weight'] = self.weight.get()
            patient['height'] = self.height.get()
            patient['blood_pressure'] = self.blood_pressure.get()
            patient['issue_date'] = self.issue_date.get() or Helpers.get_current_date()
            patient['expiry_date'] = self.exp_date.get()
            
            # Get instructions from text widget
            if hasattr(self, 'instructions_text'):
                patient['instructions'] = self.instructions_text.get("1.0", "end-1c")
            
            # Generate PDF
            filename = self.pdf_gen.generate_prescription(patient, medicines)
            
            messagebox.showinfo("Success", f"PDF generated successfully!\nSaved as: {filename}")
            
            # Open PDF
            import os
            if os.path.exists(filename):
                os.startfile(filename)
            
        except Exception as e:
            print(f"❌ Error generating PDF: {e}")
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
    
    def print_prescription(self):
        """Print prescription"""
        messagebox.showinfo("Info", "Print functionality coming soon!")
    
    def email_prescription(self):
        """Email prescription"""
        messagebox.showinfo("Info", "Email functionality coming soon!")
    
    def reset_form(self):
        """Reset all fields"""
        self.doctor_name.set("")
        self.doctor_reg.set("")
        self.diagnosis.set("")
        self.tablet_name.set("")
        self.dose.set("")
        self.frequency.set("")
        self.duration.set("")
        self.price.set("")
        self.issue_date.set(Helpers.get_current_date())
        self.exp_date.set("")
        self.side_effect.set("")
        self.blood_group.set("")
        self.weight.set("")
        self.height.set("")
        self.blood_pressure.set("")
        
        # Clear text widget
        if hasattr(self, 'instructions_text'):
            self.instructions_text.delete("1.0", "end")
        
        self.clear_medicines()
        self.info_label.config(text="No patient selected", fg='black')
        self.selected_patient_id = None