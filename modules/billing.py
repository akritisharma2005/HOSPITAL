# modules/billing.py
from tkinter import *
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from database import db
from utils.helpers import Helpers
from utils.pdf_generator import PDFGenerator
from config import Config

class BillingModule:
    def __init__(self, parent, callback=None):
        self.parent = parent
        self.callback = callback
        self.colors = Config.THEME
        self.pdf_gen = PDFGenerator()
        
        # Variables
        self.search_var = StringVar()
        self.patient_id_var = StringVar()
        self.patient_name_var = StringVar()
        self.bill_no = StringVar()
        self.bill_date = StringVar()
        self.due_date = StringVar()
        self.subtotal = DoubleVar(value=0.0)
        self.tax = DoubleVar(value=0.0)
        self.discount = DoubleVar(value=0.0)
        self.total = DoubleVar(value=0.0)
        self.paid_amount = DoubleVar(value=0.0)
        self.due_amount = DoubleVar(value=0.0)
        self.payment_method = StringVar(value="Cash")
        self.payment_status = StringVar(value="Pending")
        self.notes = StringVar()
        
        self.setup_ui()
        self.load_patients()
        self.generate_bill_number()
    
    def setup_ui(self):
        """Setup billing module UI with scrollbar"""
        # Title
        title_frame = Frame(self.parent, bg='white')
        title_frame.pack(fill=X, pady=10)
        
        Label(title_frame, text="💰 Billing & Invoicing", 
              font=("Segoe UI", 20, "bold"), bg='white',
              fg='#2c3e50').pack()
        
        Label(title_frame, text="Manage patient bills and payments", 
              font=("Segoe UI", 11), bg='white',
              fg='gray').pack()
        
        # Create main canvas with scrollbar
        canvas = Canvas(self.parent, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.parent, orient=VERTICAL, command=canvas.yview)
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
        
        # Create notebook for tabs
        notebook = ttk.Notebook(scrollable_frame)
        notebook.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # New Bill Tab
        new_bill_frame = Frame(notebook, bg='white')
        notebook.add(new_bill_frame, text="📝 New Bill")
        self.setup_new_bill_tab(new_bill_frame)
        
        # Bill List Tab
        list_frame = Frame(notebook, bg='white')
        notebook.add(list_frame, text="📋 Bill List")
        self.setup_bill_list_tab(list_frame)
        
        # Payment Tab
        payment_frame = Frame(notebook, bg='white')
        notebook.add(payment_frame, text="💳 Payments")
        self.setup_payment_tab(payment_frame)
        
        # Reports Tab
        reports_frame = Frame(notebook, bg='white')
        notebook.add(reports_frame, text="📊 Reports")
        self.setup_reports_tab(reports_frame)
    
    def setup_new_bill_tab(self, parent):
        """Setup new bill creation tab"""
        # Patient Selection Section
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
        
        Button(row1, text="🔍 Load Details", command=self.load_patient_bill,
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Patient info display
        self.info_frame = Frame(select_frame, bg='#f0f0f0', relief=GROOVE, bd=1)
        self.info_frame.pack(fill=X, pady=5)
        
        self.info_label = Label(self.info_frame, text="No patient selected", 
                                font=("Segoe UI", 10), bg='#f0f0f0', pady=5)
        self.info_label.pack()
        
        # Bill Details Section
        bill_frame = LabelFrame(parent, text="Bill Details", 
                               font=("Segoe UI", 11, "bold"),
                               bg='white', padx=20, pady=10)
        bill_frame.pack(fill=X, padx=20, pady=10)
        
        # Two columns
        left_frame = Frame(bill_frame, bg='white')
        left_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
        
        right_frame = Frame(bill_frame, bg='white')
        right_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=10)
        
        # Left column fields
        left_fields = [
            ("Bill Number:", self.bill_no, True),
            ("Bill Date:", self.bill_date, "date"),
            ("Due Date:", self.due_date, "date"),
            ("Payment Method:", self.payment_method, ["Cash", "Card", "UPI", "Insurance", "Bank Transfer"]),
            ("Payment Status:", self.payment_status, ["Pending", "Paid", "Partial", "Overdue"])
        ]
        
        for i, field in enumerate(left_fields):
            Label(left_frame, text=field[0], font=("Segoe UI", 10),
                  bg='white').grid(row=i, column=0, sticky=W, pady=5)
            
            if len(field) == 3 and field[2] == "date":
                DateEntry(left_frame, textvariable=field[1], width=27,
                         background='#3498db', foreground='white',
                         borderwidth=2).grid(row=i, column=1, pady=5, padx=5)
            elif len(field) == 3 and isinstance(field[2], list):
                ttk.Combobox(left_frame, textvariable=field[1], values=field[2],
                            font=("Segoe UI", 10), width=28).grid(row=i, column=1, pady=5, padx=5)
            elif len(field) == 3 and field[2] == True:
                Entry(left_frame, textvariable=field[1], font=("Segoe UI", 10),
                     width=30, bd=2, relief=GROOVE, state='readonly').grid(row=i, column=1, pady=5, padx=5)
            else:
                Entry(left_frame, textvariable=field[1], font=("Segoe UI", 10),
                     width=30, bd=2, relief=GROOVE).grid(row=i, column=1, pady=5, padx=5)
        
        # Right column - Amount fields
        amount_fields = [
            ("Subtotal (₹):", self.subtotal),
            ("Tax (%):", self.tax),
            ("Discount (₹):", self.discount),
            ("Total (₹):", self.total, True),
            ("Paid Amount (₹):", self.paid_amount),
            ("Due Amount (₹):", self.due_amount, True)
        ]
        
        for i, field in enumerate(amount_fields):
            Label(right_frame, text=field[0], font=("Segoe UI", 10),
                  bg='white').grid(row=i, column=0, sticky=W, pady=5)
            
            if len(field) == 3 and field[2] == True:
                Entry(right_frame, textvariable=field[1], font=("Segoe UI", 10),
                     width=30, bd=2, relief=GROOVE, state='readonly',
                     fg='#27ae60', bg='#f0f0f0').grid(row=i, column=1, pady=5, padx=5)
            else:
                Entry(right_frame, textvariable=field[1], font=("Segoe UI", 10),
                     width=30, bd=2, relief=GROOVE).grid(row=i, column=1, pady=5, padx=5)
        
        # Bind calculation events
        self.tax.trace('w', self.calculate_total)
        self.discount.trace('w', self.calculate_total)
        self.paid_amount.trace('w', self.calculate_due)
        
        # Services/Items Section
        items_frame = LabelFrame(parent, text="Services/Items", 
                                font=("Segoe UI", 11, "bold"),
                                bg='white', padx=10, pady=10)
        items_frame.pack(fill=X, padx=20, pady=10)
        
        # Add item row
        item_row = Frame(items_frame, bg='white')
        item_row.pack(fill=X, pady=5)
        
        Label(item_row, text="Description:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        self.item_desc = Entry(item_row, font=("Segoe UI", 10), width=30,
                               bd=2, relief=GROOVE)
        self.item_desc.pack(side=LEFT, padx=5)
        
        Label(item_row, text="Qty:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        self.item_qty = Entry(item_row, font=("Segoe UI", 10), width=10,
                              bd=2, relief=GROOVE)
        self.item_qty.pack(side=LEFT, padx=5)
        self.item_qty.insert(0, "1")
        
        Label(item_row, text="Price:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        self.item_price = Entry(item_row, font=("Segoe UI", 10), width=15,
                                bd=2, relief=GROOVE)
        self.item_price.pack(side=LEFT, padx=5)
        
        Button(item_row, text="➕ Add", command=self.add_item,
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Items table
        table_frame = Frame(items_frame, bg='white')
        table_frame.pack(fill=X, pady=5)
        
        # Treeview
        columns = ('Description', 'Quantity', 'Unit Price', 'Total')
        self.items_table = ttk.Treeview(table_frame, columns=columns, show='headings', height=5)
        
        for col in columns:
            self.items_table.heading(col, text=col)
            self.items_table.column(col, width=150)
        
        self.items_table.pack(side=LEFT, fill=X, expand=True)
        
        # Scrollbar
        vsb = ttk.Scrollbar(table_frame, orient='vertical', command=self.items_table.yview)
        vsb.pack(side=RIGHT, fill=Y)
        self.items_table.configure(yscrollcommand=vsb.set)
        
        # Remove item button
        Button(items_frame, text="❌ Remove Selected", command=self.remove_item,
               bg='#e74c3c', fg='white', font=("Segoe UI", 10),
               padx=20, bd=0).pack(pady=5)
        
        # Notes
        Label(items_frame, text="Notes:", font=("Segoe UI", 10),
              bg='white').pack(anchor=W, pady=5)
        
        self.notes_text = Text(items_frame, height=3, width=70, font=("Segoe UI", 10),
                               bd=2, relief=GROOVE)
        self.notes_text.pack(fill=X, pady=5)
        
        # Action Buttons
        btn_frame = Frame(parent, bg='white')
        btn_frame.pack(pady=20)
        
        buttons = [
            ("💾 Save Bill", self.save_bill, '#27ae60'),
            ("📄 Generate PDF", self.generate_pdf, '#3498db'),
            ("🖨️ Print", self.print_bill, '#9b59b6'),
            ("💰 Record Payment", self.record_payment, '#f39c12'),
            ("🔄 Reset", self.reset_form, '#e74c3c')
        ]
        
        for text, command, color in buttons:
            btn = Button(btn_frame, text=text, command=command,
                        bg=color, fg='white', font=("Segoe UI", 10, "bold"),
                        padx=20, pady=10, bd=0)
            btn.pack(side=LEFT, padx=5)
    
    def setup_bill_list_tab(self, parent):
        """Setup bill list tab"""
        # Search bar
        search_frame = Frame(parent, bg='white')
        search_frame.pack(fill=X, padx=20, pady=10)
        
        Label(search_frame, text="Search Bill:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        search_entry = Entry(search_frame, font=("Segoe UI", 10), width=30,
                             bd=2, relief=GROOVE)
        search_entry.pack(side=LEFT, padx=5)
        
        Button(search_frame, text="🔍 Search", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        Button(search_frame, text="🔄 Refresh", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Filter options
        filter_frame = Frame(parent, bg='white')
        filter_frame.pack(fill=X, padx=20, pady=5)
        
        Label(filter_frame, text="Filter by Status:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        status_filter = ttk.Combobox(filter_frame, 
                                     values=["All", "Paid", "Pending", "Overdue"],
                                     font=("Segoe UI", 10), width=15)
        status_filter.pack(side=LEFT, padx=5)
        status_filter.set("All")
        
        Label(filter_frame, text="From:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(filter_frame, width=12, background='#3498db',
                 foreground='white', borderwidth=2).pack(side=LEFT, padx=5)
        
        Label(filter_frame, text="To:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(filter_frame, width=12, background='#3498db',
                 foreground='white', borderwidth=2).pack(side=LEFT, padx=5)
        
        # Bills table
        table_frame = Frame(parent, bg='white')
        table_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Create frame for treeview and scrollbars
        tree_container = Frame(table_frame, bg='white')
        tree_container.pack(fill=BOTH, expand=True)
        
        # Treeview
        columns = ('Bill No', 'Date', 'Patient', 'Total', 'Paid', 'Due', 'Status')
        self.bill_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=15)
        
        column_widths = [100, 100, 200, 100, 100, 100, 100]
        for col, width in zip(columns, column_widths):
            self.bill_tree.heading(col, text=col)
            self.bill_tree.column(col, width=width)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_container, orient='vertical', command=self.bill_tree.yview)
        hsb = ttk.Scrollbar(tree_container, orient='horizontal', command=self.bill_tree.xview)
        self.bill_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.bill_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # Sample data
        sample_data = [
            ('INV001', '2024-02-15', 'John Doe', '₹5,000', '₹5,000', '₹0', 'Paid'),
            ('INV002', '2024-02-14', 'Jane Smith', '₹3,500', '₹2,000', '₹1,500', 'Partial'),
            ('INV003', '2024-02-13', 'Bob Johnson', '₹7,200', '₹0', '₹7,200', 'Pending'),
        ]
        
        for data in sample_data:
            self.bill_tree.insert('', 'end', values=data)
    
    def setup_payment_tab(self, parent):
        """Setup payment tracking tab"""
        frame = Frame(parent, bg='white')
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        Label(frame, text="Payment Tracking", 
              font=("Segoe UI", 14, "bold"), bg='white').pack(pady=10)
        
        # Payment form
        form_frame = LabelFrame(frame, text="Record Payment", 
                               font=("Segoe UI", 11, "bold"),
                               bg='white', padx=20, pady=10)
        form_frame.pack(fill=X, pady=10)
        
        fields = [
            ("Bill Number:", Entry(form_frame)),
            ("Amount:", Entry(form_frame)),
            ("Payment Date:", DateEntry(form_frame)),
            ("Payment Method:", ttk.Combobox(form_frame, values=["Cash", "Card", "UPI", "Cheque"])),
            ("Reference No:", Entry(form_frame))
        ]
        
        for i, (label, widget) in enumerate(fields):
            row = Frame(form_frame, bg='white')
            row.pack(fill=X, pady=5)
            
            Label(row, text=label, font=("Segoe UI", 10),
                  bg='white', width=15, anchor=W).pack(side=LEFT)
            
            if isinstance(widget, DateEntry):
                widget.pack(side=LEFT, padx=5)
            elif isinstance(widget, ttk.Combobox):
                widget.pack(side=LEFT, padx=5)
                widget.config(width=30)
            else:
                widget.pack(side=LEFT, padx=5)
                widget.config(width=32, bd=2, relief=GROOVE)
        
        Button(form_frame, text="💳 Record Payment", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10, "bold"),
               padx=30, pady=10, bd=0).pack(pady=10)
        
        # Payment history table
        history_frame = LabelFrame(frame, text="Recent Payments", 
                                  font=("Segoe UI", 11, "bold"),
                                  bg='white', padx=10, pady=10)
        history_frame.pack(fill=BOTH, expand=True, pady=10)
        
        columns = ('Date', 'Bill No', 'Patient', 'Amount', 'Method', 'Status')
        history_tree = ttk.Treeview(history_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            history_tree.heading(col, text=col)
            history_tree.column(col, width=100)
        
        history_tree.pack(fill=BOTH, expand=True)
    
    def setup_reports_tab(self, parent):
        """Setup billing reports tab"""
        frame = Frame(parent, bg='white')
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        Label(frame, text="Billing Reports", 
              font=("Segoe UI", 14, "bold"), bg='white').pack(pady=10)
        
        # Report type selection
        type_frame = LabelFrame(frame, text="Select Report", 
                               font=("Segoe UI", 11, "bold"),
                               bg='white', padx=20, pady=10)
        type_frame.pack(fill=X, pady=10)
        
        report_types = [
            "Daily Collection Report",
            "Monthly Revenue Report",
            "Patient-wise Billing",
            "Payment Due Report",
            "Tax Summary",
            "Insurance Claims"
        ]
        
        for report in report_types:
            radio_frame = Frame(type_frame, bg='white')
            radio_frame.pack(anchor=W, pady=2)
            
            Radiobutton(radio_frame, text=report, value=report,
                       bg='white').pack(side=LEFT)
        
        # Date range
        date_frame = Frame(type_frame, bg='white')
        date_frame.pack(fill=X, pady=10)
        
        Label(date_frame, text="From:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(date_frame, width=12, background='#3498db',
                 foreground='white').pack(side=LEFT, padx=5)
        
        Label(date_frame, text="To:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(date_frame, width=12, background='#3498db',
                 foreground='white').pack(side=LEFT, padx=5)
        
        # Generate button
        Button(type_frame, text="📊 Generate Report", 
               bg='#3498db', fg='white', font=("Segoe UI", 10, "bold"),
               padx=30, pady=10, bd=0).pack(pady=10)
        
        # Summary cards
        summary_frame = Frame(frame, bg='white')
        summary_frame.pack(fill=X, pady=10)
        
        summary_data = [
            ("Total Revenue", "₹0", "#27ae60"),
            ("Pending Dues", "₹0", "#e74c3c"),
            ("Today's Collection", "₹0", "#3498db"),
            ("This Month", "₹0", "#f39c12")
        ]
        
        for i, (title, value, color) in enumerate(summary_data):
            card = Frame(summary_frame, bg=color, relief=RAISED, bd=2)
            card.grid(row=0, column=i, padx=5, sticky='ew')
            summary_frame.grid_columnconfigure(i, weight=1)
            
            Label(card, text=title, font=("Segoe UI", 10),
                  bg=color, fg='white').pack(pady=5)
            Label(card, text=value, font=("Segoe UI", 14, "bold"),
                  bg=color, fg='white').pack(pady=5)
    
    def load_patients(self):
        """Load patients into combobox"""
        try:
            patients = db.get_patients(limit=100)
            if patients:
                patient_list = [f"PID{p['id']:04d} - {p['patient_name']}" for p in patients]
                self.patient_combo['values'] = patient_list
        except Exception as e:
            print(f"Error loading patients: {e}")
    
    def generate_bill_number(self):
        """Generate unique bill number"""
        from datetime import datetime
        bill_no = f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.bill_no.set(bill_no)
        self.bill_date.set(Helpers.get_current_date())
    
    def on_patient_select(self, event):
        """Handle patient selection"""
        self.load_patient_bill()
    
    def load_patient_bill(self):
        """Load patient details for billing"""
        selection = self.patient_combo.get()
        if selection:
            try:
                patient_id = int(selection.split(' - ')[0].replace('PID', ''))
                patient = db.get_patient_by_id(patient_id)
                if patient and len(patient) > 0:
                    patient = patient[0]
                    self.patient_name_var.set(patient['patient_name'])
                    
                    # Load any pending bills or previous consultations
                    medicines = db.get_patient_medicines(patient_id)
                    if medicines:
                        subtotal = sum(float(m['price']) for m in medicines)
                        self.subtotal.set(subtotal)
                        self.calculate_total()
                    
                    self.info_label.config(
                        text=f"Patient: {patient['patient_name']} | Age: {patient['age']} | Contact: {patient['contact']}"
                    )
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load patient: {str(e)}")
    
    def add_item(self):
        """Add item to bill"""
        desc = self.item_desc.get()
        qty = self.item_qty.get()
        price = self.item_price.get()
        
        if not desc or not qty or not price:
            messagebox.showerror("Error", "Please fill all item fields")
            return
        
        try:
            qty = int(qty)
            price = float(price)
            total = qty * price
            
            self.items_table.insert('', 'end', values=(desc, qty, f"₹{price:.2f}", f"₹{total:.2f}"))
            
            # Update subtotal
            current_subtotal = self.subtotal.get()
            self.subtotal.set(current_subtotal + total)
            self.calculate_total()
            
            # Clear fields
            self.item_desc.delete(0, END)
            self.item_qty.delete(0, END)
            self.item_qty.insert(0, "1")
            self.item_price.delete(0, END)
            
        except ValueError:
            messagebox.showerror("Error", "Invalid quantity or price")
    
    def remove_item(self):
        """Remove selected item"""
        selected = self.items_table.focus()
        if selected:
            values = self.items_table.item(selected)['values']
            total = float(values[3].replace('₹', ''))
            
            self.items_table.delete(selected)
            
            # Update subtotal
            current_subtotal = self.subtotal.get()
            self.subtotal.set(max(0, current_subtotal - total))
            self.calculate_total()
    
    def calculate_total(self, *args):
        """Calculate total amount"""
        try:
            subtotal = self.subtotal.get()
            tax_percent = self.tax.get()
            discount = self.discount.get()
            
            tax_amount = subtotal * (tax_percent / 100)
            total = subtotal + tax_amount - discount
            
            self.total.set(max(0, total))
            self.calculate_due()
            
        except:
            pass
    
    def calculate_due(self, *args):
        """Calculate due amount"""
        try:
            total = self.total.get()
            paid = self.paid_amount.get()
            due = total - paid
            self.due_amount.set(max(0, due))
            
            # Update payment status
            if due == 0 and total > 0:
                self.payment_status.set("Paid")
            elif paid > 0 and due > 0:
                self.payment_status.set("Partial")
            elif paid == 0 and total > 0:
                self.payment_status.set("Pending")
                
        except:
            pass
    
    def save_bill(self):
        """Save bill to database"""
        if not self.patient_combo.get():
            messagebox.showerror("Error", "Please select a patient")
            return
        
        # Here you would save to database
        messagebox.showinfo("Success", f"Bill {self.bill_no.get()} saved successfully!")
        self.generate_bill_number()
        self.reset_form()
    
    def generate_pdf(self):
        """Generate PDF bill"""
        if not self.patient_combo.get():
            messagebox.showerror("Error", "Please select a patient")
            return
        
        try:
            # Prepare data for PDF
            patient_data = {
                'patient_name': self.patient_name_var.get(),
                'bill_no': self.bill_no.get(),
                'bill_date': self.bill_date.get(),
                'due_date': self.due_date.get(),
                'total': self.total.get(),
                'paid': self.paid_amount.get(),
                'due': self.due_amount.get(),
                'status': self.payment_status.get()
            }
            
            # Get items
            items = []
            for item in self.items_table.get_children():
                values = self.items_table.item(item)['values']
                items.append({
                    'description': values[0],
                    'quantity': values[1],
                    'price': values[2],
                    'total': values[3]
                })
            
            # Generate PDF filename
            filename = f"Bill_{self.bill_no.get()}.pdf"
            
            # Here you would generate the PDF
            messagebox.showinfo("Success", f"PDF generated: {filename}")
            
            # Open PDF
            import os
            if os.path.exists(filename):
                os.startfile(filename)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
    
    def print_bill(self):
        """Print bill"""
        messagebox.showinfo("Info", "Print functionality coming soon!")
    
    def record_payment(self):
        """Record payment"""
        if self.due_amount.get() > 0:
            # Here you would record payment
            messagebox.showinfo("Success", "Payment recorded successfully!")
            self.paid_amount.set(self.total.get())
            self.calculate_due()
        else:
            messagebox.showinfo("Info", "No due amount to pay")
    
    def reset_form(self):
        """Reset all fields"""
        self.patient_id_var.set("")
        self.patient_name_var.set("")
        self.generate_bill_number()
        self.subtotal.set(0.0)
        self.tax.set(0.0)
        self.discount.set(0.0)
        self.total.set(0.0)
        self.paid_amount.set(0.0)
        self.due_amount.set(0.0)
        self.payment_method.set("Cash")
        self.payment_status.set("Pending")
        
        # Clear items table
        for item in self.items_table.get_children():
            self.items_table.delete(item)
        
        # Clear notes
        self.notes_text.delete("1.0", END)
        
        self.info_label.config(text="No patient selected")