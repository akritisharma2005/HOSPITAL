# modules/dashboard.py
from tkinter import *
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import db
from utils.helpers import helpers
from config import Config

class DashboardModule:
    def __init__(self, parent):
        self.parent = parent
        self.colors = Config.THEME
        self.stat_labels = []  # Initialize empty list
        self.setup_ui()
        self.update_stats()
    
    def setup_ui(self):
        """Setup dashboard UI"""
        # Welcome banner
        banner = Frame(self.parent, bg=self.colors['accent'], height=100)
        banner.pack(fill=X, padx=20, pady=20)
        
        Label(banner, text="Welcome to Hospital Management System", 
              font=("Segoe UI", 18, "bold"), bg=self.colors['accent'], 
              fg=self.colors['white']).pack(pady=20)
        
        # Statistics cards
        self.stats_frame = Frame(self.parent, bg=self.colors['white'])
        self.stats_frame.pack(fill=X, padx=20, pady=10)
        
        self.create_stat_cards()
        
        # Charts
        charts_frame = Frame(self.parent, bg=self.colors['white'])
        charts_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        self.create_charts(charts_frame)
        
        # Recent patients
        self.create_recent_patients()
    
    def create_stat_cards(self):
        """Create statistics cards"""
        cards = [
            ("Total Patients", "0", "👥", self.colors['info']),
            ("Today's Patients", "0", "📅", self.colors['success']),
            ("Pending Bills", "0", "💰", self.colors['warning']),
            ("Total Revenue", "₹0", "📊", self.colors['primary'])
        ]
        
        # Clear existing stat_labels
        self.stat_labels = []
        
        for i, (title, value, icon, color) in enumerate(cards):
            card = Frame(self.stats_frame, bg=color, relief=RAISED, bd=2)
            card.grid(row=0, column=i, padx=10, sticky='ew')
            self.stats_frame.grid_columnconfigure(i, weight=1)
            
            # Icon
            Label(card, text=icon, font=("Segoe UI", 24), 
                  bg=color, fg=self.colors['white']).pack(pady=10)
            
            # Value Label - store reference
            value_label = Label(card, text=value, font=("Segoe UI", 20, "bold"), 
                               bg=color, fg=self.colors['white'])
            value_label.pack()
            self.stat_labels.append(value_label)  # Add to list
            
            # Title
            Label(card, text=title, font=("Segoe UI", 10), 
                  bg=color, fg=self.colors['white']).pack(pady=10)
    
    def create_charts(self, parent):
        """Create charts"""
        # Left chart - Patient statistics
        left_chart = Frame(parent, bg=self.colors['light'], relief=RAISED, bd=2)
        left_chart.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        Label(left_chart, text="Patient Statistics", font=("Segoe UI", 10, "bold"),
              bg=self.colors['light']).pack(pady=5)
        
        # Sample data - replace with actual data
        try:
            fig1, ax1 = plt.subplots(figsize=(4, 2))
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
            patients = [45, 52, 38, 45, 48, 42]
            ax1.bar(months, patients, color=self.colors['accent'])
            ax1.set_ylabel('Number of Patients')
            ax1.set_title('Monthly Patient Count')
            
            canvas1 = FigureCanvasTkAgg(fig1, left_chart)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill=BOTH, expand=True)
        except Exception as e:
            Label(left_chart, text=f"Chart Error: {str(e)}", 
                  font=("Segoe UI", 10), fg='red').pack()
        
        # Right chart - Revenue statistics
        right_chart = Frame(parent, bg=self.colors['light'], relief=RAISED, bd=2)
        right_chart.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        Label(right_chart, text="Revenue Statistics", font=("Segoe UI", 10, "bold"),
              bg=self.colors['light']).pack(pady=5)
        
        try:
            fig2, ax2 = plt.subplots(figsize=(4, 2))
            weeks = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
            revenue = [12500, 15000, 11800, 16200]
            ax2.plot(weeks, revenue, marker='o', color=self.colors['success'], linewidth=2)
            ax2.set_ylabel('Revenue (₹)')
            ax2.set_title('Weekly Revenue')
            ax2.grid(True, alpha=0.3)
            
            canvas2 = FigureCanvasTkAgg(fig2, right_chart)
            canvas2.draw()
            canvas2.get_tk_widget().pack(fill=BOTH, expand=True)
        except Exception as e:
            Label(right_chart, text=f"Chart Error: {str(e)}", 
                  font=("Segoe UI", 10), fg='red').pack()
    
    def create_recent_patients(self):
        """Create recent patients table"""
        recent_frame = LabelFrame(self.parent, text="Recent Patients", 
                                  font=("Segoe UI", 11, "bold"),
                                  bg=self.colors['white'], padx=10, pady=10)
        recent_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Create frame for treeview and scrollbar
        tree_frame = Frame(recent_frame, bg=self.colors['white'])
        tree_frame.pack(fill=BOTH, expand=True)
        
        # Treeview
        columns = ('ID', 'Name', 'Age', 'Gender', 'Contact', 'Doctor', 'Date')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=8)
        
        # Set column headings and widths
        column_widths = [80, 150, 50, 70, 100, 120, 100]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Load recent patients
        self.load_recent_patients()
    
    def load_recent_patients(self):
        """Load recent patients into table"""
        try:
            patients = db.get_patients(limit=10)
            
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            if patients:
                for p in patients:
                    # Format data
                    patient_id = f"PID{p['id']:04d}" if p['id'] else '-'
                    name = p['patient_name'] or '-'
                    age = p['age'] or '-'
                    gender = p['gender'] or '-'
                    contact = p['contact'] or '-'
                    doctor = p['doctor_name'] or '-'
                    date = p['issue_date'] or '-'
                    
                    self.tree.insert('', 'end', values=(
                        patient_id, name, age, gender, contact, doctor, date
                    ))
            else:
                # Show empty message
                self.tree.insert('', 'end', values=('No records found', '', '', '', '', '', ''))
                
        except Exception as e:
            print(f"Error loading patients: {e}")
            self.tree.insert('', 'end', values=('Error loading data', '', '', '', '', '', ''))
    
    def update_stats(self):
        """Update statistics"""
        try:
            stats = db.get_statistics()
            
            # Check if we have all 4 stat labels
            if len(self.stat_labels) == 4:
                self.stat_labels[0].config(text=str(stats.get('total_patients', 0)))
                self.stat_labels[1].config(text=str(stats.get('today_patients', 0)))
                self.stat_labels[2].config(text=str(stats.get('pending_bills', 0)))
                
                # Format revenue
                revenue = stats.get('total_revenue', 0)
                self.stat_labels[3].config(text=helpers.format_currency(revenue))
            else:
                print(f"Warning: Expected 4 stat labels, got {len(self.stat_labels)}")
                
        except Exception as e:
            print(f"Error updating stats: {e}")
        
        # Update every 30 seconds
        self.parent.after(30000, self.update_stats)