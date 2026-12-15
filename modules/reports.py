# modules/reports.py
from tkinter import *
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from database import db
from utils.helpers import Helpers
from config import Config

class ReportsModule:
    def __init__(self, parent, callback=None):
        self.parent = parent
        self.callback = callback
        self.colors = Config.THEME
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup reports module UI with scrollbar"""
        # Title
        title_frame = Frame(self.parent, bg='white')
        title_frame.pack(fill=X, pady=10)
        
        Label(title_frame, text="📊 Reports & Analytics", 
              font=("Segoe UI", 20, "bold"), bg='white',
              fg='#2c3e50').pack()
        
        Label(title_frame, text="Generate and view various reports", 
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
        
        # Summary Tab
        summary_frame = Frame(notebook, bg='white')
        notebook.add(summary_frame, text="📋 Summary")
        self.setup_summary_tab(summary_frame)
        
        # Patient Reports Tab
        patient_frame = Frame(notebook, bg='white')
        notebook.add(patient_frame, text="👥 Patient Reports")
        self.setup_patient_reports_tab(patient_frame)
        
        # Financial Reports Tab
        financial_frame = Frame(notebook, bg='white')
        notebook.add(financial_frame, text="💰 Financial Reports")
        self.setup_financial_reports_tab(financial_frame)
        
        # Prescription Reports Tab
        prescription_frame = Frame(notebook, bg='white')
        notebook.add(prescription_frame, text="💊 Prescription Reports")
        self.setup_prescription_reports_tab(prescription_frame)
        
        # Analytics Tab
        analytics_frame = Frame(notebook, bg='white')
        notebook.add(analytics_frame, text="📈 Analytics")
        self.setup_analytics_tab(analytics_frame)
    
    def setup_summary_tab(self, parent):
        """Setup summary/dashboard reports"""
        # Date range selection
        date_frame = Frame(parent, bg='white')
        date_frame.pack(fill=X, padx=20, pady=10)
        
        Label(date_frame, text="Select Date Range:", font=("Segoe UI", 11, "bold"),
              bg='white').pack(side=LEFT, padx=5)
        
        Label(date_frame, text="From:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        from_date = DateEntry(date_frame, width=12, background='#3498db',
                             foreground='white', borderwidth=2)
        from_date.pack(side=LEFT, padx=5)
        
        Label(date_frame, text="To:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        to_date = DateEntry(date_frame, width=12, background='#3498db',
                           foreground='white', borderwidth=2)
        to_date.pack(side=LEFT, padx=5)
        
        Button(date_frame, text="🔍 Apply", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        Button(date_frame, text="📥 Export", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Summary Cards
        cards_frame = Frame(parent, bg='white')
        cards_frame.pack(fill=X, padx=20, pady=10)
        
        # Get statistics from database
        stats = db.get_statistics()
        
        summary_data = [
            ("Total Patients", stats['total_patients'], "👥", "#3498db"),
            ("Total Revenue", Helpers.format_currency(stats['total_revenue']), "💰", "#27ae60"),
            ("Pending Bills", stats['pending_bills'], "⏳", "#e74c3c"),
            ("Today's Patients", stats['today_patients'], "📅", "#f39c12")
        ]
        
        for i, (title, value, icon, color) in enumerate(summary_data):
            card = Frame(cards_frame, bg=color, relief=RAISED, bd=2)
            card.grid(row=0, column=i, padx=5, sticky='ew')
            cards_frame.grid_columnconfigure(i, weight=1)
            
            Label(card, text=icon, font=("Segoe UI", 24),
                  bg=color, fg='white').pack(pady=5)
            Label(card, text=str(value), font=("Segoe UI", 16, "bold"),
                  bg=color, fg='white').pack()
            Label(card, text=title, font=("Segoe UI", 10),
                  bg=color, fg='white').pack(pady=5)
        
        # Charts Section
        charts_frame = Frame(parent, bg='white')
        charts_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Left chart - Patient Trends
        left_chart = LabelFrame(charts_frame, text="Patient Trends", 
                                font=("Segoe UI", 11, "bold"),
                                bg='white', padx=10, pady=10)
        left_chart.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        # Create matplotlib figure
        fig1 = Figure(figsize=(5, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        # Sample data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        patients = [45, 52, 38, 45, 48, 42]
        
        ax1.bar(months, patients, color='#3498db')
        ax1.set_title('Monthly Patient Count')
        ax1.set_ylabel('Number of Patients')
        ax1.grid(True, alpha=0.3)
        
        canvas1 = FigureCanvasTkAgg(fig1, left_chart)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Right chart - Revenue Trends
        right_chart = LabelFrame(charts_frame, text="Revenue Trends", 
                                 font=("Segoe UI", 11, "bold"),
                                 bg='white', padx=10, pady=10)
        right_chart.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig2 = Figure(figsize=(5, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        weeks = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
        revenue = [12500, 15000, 11800, 16200]
        
        ax2.plot(weeks, revenue, marker='o', color='#27ae60', linewidth=2)
        ax2.set_title('Weekly Revenue')
        ax2.set_ylabel('Revenue (₹)')
        ax2.grid(True, alpha=0.3)
        
        canvas2 = FigureCanvasTkAgg(fig2, right_chart)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Recent Activity
        activity_frame = LabelFrame(parent, text="Recent Activity", 
                                   font=("Segoe UI", 11, "bold"),
                                   bg='white', padx=10, pady=10)
        activity_frame.pack(fill=X, padx=20, pady=10)
        
        # Treeview for recent activity
        columns = ('Time', 'Activity', 'User')
        activity_tree = ttk.Treeview(activity_frame, columns=columns, show='headings', height=5)
        
        for col in columns:
            activity_tree.heading(col, text=col)
            activity_tree.column(col, width=200)
        
        activity_tree.pack(fill=X)
        
        # Sample data
        activities = [
            ('10:30 AM', 'New patient registered: John Doe', 'Admin'),
            ('09:45 AM', 'Prescription generated for Jane Smith', 'Dr. Sharma'),
            ('09:15 AM', 'Payment received of ₹5,000', 'Cashier'),
            ('08:30 AM', 'Appointment scheduled with Dr. Patel', 'Receptionist'),
        ]
        
        for activity in activities:
            activity_tree.insert('', 'end', values=activity)
    
    def setup_patient_reports_tab(self, parent):
        """Setup patient reports tab"""
        # Controls
        control_frame = Frame(parent, bg='white')
        control_frame.pack(fill=X, padx=20, pady=10)
        
        Label(control_frame, text="Report Type:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        report_type = ttk.Combobox(control_frame, 
                                   values=["Patient List", "Age Distribution", "Gender Ratio", 
                                           "Blood Group Distribution", "New Registrations"],
                                   font=("Segoe UI", 10), width=20)
        report_type.pack(side=LEFT, padx=5)
        report_type.set("Patient List")
        
        Label(control_frame, text="From:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(control_frame, width=12, background='#3498db',
                 foreground='white').pack(side=LEFT, padx=5)
        
        Label(control_frame, text="To:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(control_frame, width=12, background='#3498db',
                 foreground='white').pack(side=LEFT, padx=5)
        
        Button(control_frame, text="📊 Generate", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        Button(control_frame, text="📥 Export", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Results area with notebook
        results_notebook = ttk.Notebook(parent)
        results_notebook.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Table View
        table_frame = Frame(results_notebook, bg='white')
        results_notebook.add(table_frame, text="Table View")
        
        # Treeview with scrollbars
        tree_container = Frame(table_frame, bg='white')
        tree_container.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Name', 'Age', 'Gender', 'Blood Group', 'Contact', 'Registration Date')
        patient_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=15)
        
        column_widths = [80, 150, 50, 70, 80, 100, 100]
        for col, width in zip(columns, column_widths):
            patient_tree.heading(col, text=col)
            patient_tree.column(col, width=width)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_container, orient='vertical', command=patient_tree.yview)
        hsb = ttk.Scrollbar(tree_container, orient='horizontal', command=patient_tree.xview)
        patient_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        patient_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # Load sample data
        patients = db.get_patients(limit=50)
        if patients:
            for p in patients:
                patient_tree.insert('', 'end', values=(
                    f"PID{p['id']:04d}",
                    p['patient_name'],
                    p['age'],
                    p['gender'],
                    p.get('blood_group', '-'),
                    p['contact'],
                    p.get('issue_date', '-')
                ))
        
        # Chart View
        chart_frame = Frame(results_notebook, bg='white')
        results_notebook.add(chart_frame, text="Chart View")
        
        # Create chart
        fig = Figure(figsize=(8, 5), dpi=100)
        ax = fig.add_subplot(111)
        
        # Age distribution
        age_groups = ['0-18', '19-30', '31-45', '46-60', '60+']
        age_counts = [15, 28, 22, 18, 12]
        
        ax.bar(age_groups, age_counts, color='#3498db')
        ax.set_title('Patient Age Distribution')
        ax.set_xlabel('Age Group')
        ax.set_ylabel('Number of Patients')
        ax.grid(True, alpha=0.3)
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=BOTH, expand=True)
    
    def setup_financial_reports_tab(self, parent):
        """Setup financial reports tab"""
        # Controls
        control_frame = Frame(parent, bg='white')
        control_frame.pack(fill=X, padx=20, pady=10)
        
        Label(control_frame, text="Report Type:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        report_type = ttk.Combobox(control_frame, 
                                   values=["Revenue Summary", "Payment Collection", "Due Reports", 
                                           "Tax Summary", "Insurance Claims", "Profit & Loss"],
                                   font=("Segoe UI", 10), width=20)
        report_type.pack(side=LEFT, padx=5)
        report_type.set("Revenue Summary")
        
        Label(control_frame, text="From:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        from_date = DateEntry(control_frame, width=12, background='#3498db',
                             foreground='white')
        from_date.pack(side=LEFT, padx=5)
        
        Label(control_frame, text="To:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        to_date = DateEntry(control_frame, width=12, background='#3498db',
                           foreground='white')
        to_date.pack(side=LEFT, padx=5)
        
        Button(control_frame, text="📊 Generate", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        Button(control_frame, text="📥 Export", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Summary Cards
        cards_frame = Frame(parent, bg='white')
        cards_frame.pack(fill=X, padx=20, pady=10)
        
        financial_data = [
            ("Total Revenue", "₹1,25,000", "#27ae60"),
            ("Pending Dues", "₹15,000", "#e74c3c"),
            ("Tax Collected", "₹18,750", "#3498db"),
            ("Insurance Claims", "₹45,000", "#f39c12")
        ]
        
        for i, (title, value, color) in enumerate(financial_data):
            card = Frame(cards_frame, bg=color, relief=RAISED, bd=2)
            card.grid(row=0, column=i, padx=5, sticky='ew')
            cards_frame.grid_columnconfigure(i, weight=1)
            
            Label(card, text=title, font=("Segoe UI", 10),
                  bg=color, fg='white').pack(pady=5)
            Label(card, text=value, font=("Segoe UI", 14, "bold"),
                  bg=color, fg='white').pack(pady=5)
        
        # Charts
        charts_frame = Frame(parent, bg='white')
        charts_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Revenue chart
        revenue_frame = LabelFrame(charts_frame, text="Revenue Trend", 
                                   font=("Segoe UI", 11, "bold"),
                                   bg='white', padx=10, pady=10)
        revenue_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig1 = Figure(figsize=(5, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        revenue = [45000, 52000, 38000, 45000, 58000, 62000]
        
        ax1.plot(months, revenue, marker='o', color='#27ae60', linewidth=2)
        ax1.fill_between(months, revenue, alpha=0.3, color='#27ae60')
        ax1.set_title('Monthly Revenue')
        ax1.set_ylabel('Revenue (₹)')
        ax1.grid(True, alpha=0.3)
        
        canvas1 = FigureCanvasTkAgg(fig1, revenue_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Payment methods chart
        payment_frame = LabelFrame(charts_frame, text="Payment Methods", 
                                   font=("Segoe UI", 11, "bold"),
                                   bg='white', padx=10, pady=10)
        payment_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig2 = Figure(figsize=(5, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        methods = ['Cash', 'Card', 'UPI', 'Insurance']
        amounts = [45000, 35000, 28000, 17000]
        colors = ['#3498db', '#e74c3c', '#f39c12', '#27ae60']
        
        ax2.pie(amounts, labels=methods, colors=colors, autopct='%1.1f%%', startangle=90)
        ax2.set_title('Payment Method Distribution')
        ax2.axis('equal')
        
        canvas2 = FigureCanvasTkAgg(fig2, payment_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Due report table
        due_frame = LabelFrame(parent, text="Pending Dues", 
                               font=("Segoe UI", 11, "bold"),
                               bg='white', padx=10, pady=10)
        due_frame.pack(fill=X, padx=20, pady=10)
        
        columns = ('Bill No', 'Patient', 'Date', 'Total', 'Paid', 'Due', 'Days Overdue')
        due_tree = ttk.Treeview(due_frame, columns=columns, show='headings', height=5)
        
        for col in columns:
            due_tree.heading(col, text=col)
            due_tree.column(col, width=100)
        
        due_tree.pack(fill=X)
        
        # Sample data
        due_data = [
            ('INV001', 'John Doe', '2024-02-01', '₹5,000', '₹3,000', '₹2,000', '13'),
            ('INV002', 'Jane Smith', '2024-02-05', '₹3,500', '₹2,000', '₹1,500', '9'),
            ('INV003', 'Bob Johnson', '2024-02-10', '₹7,200', '₹0', '₹7,200', '4'),
        ]
        
        for data in due_data:
            due_tree.insert('', 'end', values=data)
    
    def setup_prescription_reports_tab(self, parent):
        """Setup prescription reports tab"""
        # Controls
        control_frame = Frame(parent, bg='white')
        control_frame.pack(fill=X, padx=20, pady=10)
        
        Label(control_frame, text="Report Type:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        report_type = ttk.Combobox(control_frame, 
                                   values=["Prescription Summary", "Top Medicines", "Doctor-wise Prescriptions",
                                           "Medicine Frequency", "Expiry Tracking"],
                                   font=("Segoe UI", 10), width=20)
        report_type.pack(side=LEFT, padx=5)
        report_type.set("Prescription Summary")
        
        Label(control_frame, text="From:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(control_frame, width=12, background='#3498db',
                 foreground='white').pack(side=LEFT, padx=5)
        
        Label(control_frame, text="To:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        DateEntry(control_frame, width=12, background='#3498db',
                 foreground='white').pack(side=LEFT, padx=5)
        
        Button(control_frame, text="📊 Generate", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Top medicines chart
        chart_frame = LabelFrame(parent, text="Top Prescribed Medicines", 
                                font=("Segoe UI", 11, "bold"),
                                bg='white', padx=10, pady=10)
        chart_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        fig = Figure(figsize=(10, 5), dpi=100)
        ax = fig.add_subplot(111)
        
        medicines = ['Paracetamol', 'Amoxicillin', 'Omeprazole', 'Cetrizine', 'Ibuprofen']
        counts = [145, 98, 76, 65, 54]
        
        ax.barh(medicines, counts, color='#3498db')
        ax.set_title('Top 5 Prescribed Medicines')
        ax.set_xlabel('Number of Prescriptions')
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Doctor statistics
        doctor_frame = LabelFrame(parent, text="Doctor-wise Prescription Statistics", 
                                  font=("Segoe UI", 11, "bold"),
                                  bg='white', padx=10, pady=10)
        doctor_frame.pack(fill=X, padx=20, pady=10)
        
        columns = ('Doctor', 'Prescriptions', 'Patients', 'Total Value', 'Avg per Prescription')
        doctor_tree = ttk.Treeview(doctor_frame, columns=columns, show='headings', height=5)
        
        for col in columns:
            doctor_tree.heading(col, text=col)
            doctor_tree.column(col, width=120)
        
        doctor_tree.pack(fill=X)
        
        # Sample data
        doctor_data = [
            ('Dr. Sharma', '45', '38', '₹45,000', '₹1,000'),
            ('Dr. Patel', '38', '32', '₹38,000', '₹1,000'),
            ('Dr. Singh', '32', '28', '₹32,000', '₹1,000'),
            ('Dr. Kumar', '28', '25', '₹28,000', '₹1,000'),
        ]
        
        for data in doctor_data:
            doctor_tree.insert('', 'end', values=data)
    
    def setup_analytics_tab(self, parent):
        """Setup analytics tab with advanced charts"""
        # Controls
        control_frame = Frame(parent, bg='white')
        control_frame.pack(fill=X, padx=20, pady=10)
        
        Label(control_frame, text="Analysis Type:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        analysis_type = ttk.Combobox(control_frame, 
                                     values=["Patient Growth", "Revenue Analysis", "Peak Hours",
                                             "Disease Trends", "Seasonal Patterns"],
                                     font=("Segoe UI", 10), width=20)
        analysis_type.pack(side=LEFT, padx=5)
        analysis_type.set("Patient Growth")
        
        Label(control_frame, text="Period:", font=("Segoe UI", 10),
              bg='white').pack(side=LEFT, padx=5)
        
        period = ttk.Combobox(control_frame, 
                              values=["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"],
                              font=("Segoe UI", 10), width=10)
        period.pack(side=LEFT, padx=5)
        period.set("Monthly")
        
        Button(control_frame, text="📊 Analyze", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=15, bd=0).pack(side=LEFT, padx=5)
        
        # Multi-chart display
        charts_frame = Frame(parent, bg='white')
        charts_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # First row of charts
        row1_frame = Frame(charts_frame, bg='white')
        row1_frame.pack(fill=BOTH, expand=True, pady=5)
        
        # Patient growth chart
        growth_frame = LabelFrame(row1_frame, text="Patient Growth Trend", 
                                  font=("Segoe UI", 11, "bold"),
                                  bg='white', padx=10, pady=10)
        growth_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig1 = Figure(figsize=(5, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        x = np.arange(12)
        y = [120, 135, 148, 162, 158, 175, 190, 205, 198, 215, 230, 250]
        
        ax1.plot(x, y, marker='o', color='#3498db', linewidth=2)
        ax1.set_title('Patient Growth - 2024')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Number of Patients')
        ax1.grid(True, alpha=0.3)
        
        canvas1 = FigureCanvasTkAgg(fig1, growth_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Revenue forecast
        forecast_frame = LabelFrame(row1_frame, text="Revenue Forecast", 
                                    font=("Segoe UI", 11, "bold"),
                                    bg='white', padx=10, pady=10)
        forecast_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig2 = Figure(figsize=(5, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        actual = [45000, 52000, 38000, 45000, 58000, 62000]
        forecast = [65000, 68000, 72000, 75000, 78000, 80000]
        
        ax2.plot(months, actual, marker='o', color='#27ae60', label='Actual')
        ax2.plot(months, forecast, marker='s', color='#f39c12', linestyle='--', label='Forecast')
        ax2.set_title('Revenue Forecast')
        ax2.set_ylabel('Revenue (₹)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        canvas2 = FigureCanvasTkAgg(fig2, forecast_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Second row of charts
        row2_frame = Frame(charts_frame, bg='white')
        row2_frame.pack(fill=BOTH, expand=True, pady=5)
        
        # Peak hours
        peak_frame = LabelFrame(row2_frame, text="Peak Consultation Hours", 
                                font=("Segoe UI", 11, "bold"),
                                bg='white', padx=10, pady=10)
        peak_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig3 = Figure(figsize=(5, 3), dpi=100)
        ax3 = fig3.add_subplot(111)
        
        hours = ['9AM', '10AM', '11AM', '12PM', '1PM', '2PM', '3PM', '4PM', '5PM']
        patients_hour = [25, 45, 52, 38, 22, 35, 48, 42, 28]
        
        ax3.bar(hours, patients_hour, color='#e74c3c')
        ax3.set_title('Patient Flow by Hour')
        ax3.set_xlabel('Time')
        ax3.set_ylabel('Number of Patients')
        ax3.grid(True, alpha=0.3)
        
        canvas3 = FigureCanvasTkAgg(fig3, peak_frame)
        canvas3.draw()
        canvas3.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Disease trends
        disease_frame = LabelFrame(row2_frame, text="Common Diseases Trend", 
                                   font=("Segoe UI", 11, "bold"),
                                   bg='white', padx=10, pady=10)
        disease_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        fig4 = Figure(figsize=(5, 3), dpi=100)
        ax4 = fig4.add_subplot(111)
        
        diseases = ['Fever', 'Cold', 'Headache', 'Diabetes', 'Hypertension']
        counts = [245, 198, 176, 145, 132]
        colors = ['#3498db', '#e74c3c', '#f39c12', '#27ae60', '#9b59b6']
        
        ax4.pie(counts, labels=diseases, colors=colors, autopct='%1.1f%%', startangle=90)
        ax4.set_title('Disease Distribution')
        ax4.axis('equal')
        
        canvas4 = FigureCanvasTkAgg(fig4, disease_frame)
        canvas4.draw()
        canvas4.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Key insights
        insights_frame = LabelFrame(parent, text="Key Insights", 
                                   font=("Segoe UI", 11, "bold"),
                                   bg='white', padx=10, pady=10)
        insights_frame.pack(fill=X, padx=20, pady=10)
        
        insights = [
            "📈 Patient count increased by 15% this quarter",
            "💰 Revenue growth of 22% compared to last month",
            "⏰ Peak hours are between 10 AM - 12 PM",
            "💊 Paracetamol is the most prescribed medicine",
            "👥 New patient registrations up by 18%"
        ]
        
        for insight in insights:
            Label(insights_frame, text=insight, font=("Segoe UI", 10),
                  bg='white').pack(anchor=W, pady=2)