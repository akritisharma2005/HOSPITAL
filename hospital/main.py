# hospital/main.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tkinter import *
from tkinter import ttk, messagebox
from config import Config
from database import db
from modules.dashboard import DashboardModule
from modules.patient import PatientModule
from modules.prescription import PrescriptionModule
from modules.billing import BillingModule
from modules.reports import ReportsModule
from modules.settings import SettingsModule

class HospitalManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{Config.APP_NAME} v{Config.APP_VERSION}")
        self.root.state("zoomed")
        
        # Set colors
        self.colors = Config.THEME
        self.root.config(bg=self.colors['light'])
        
        self.current_user = "Admin"
        self.setup_ui()
        
        # Check database connection
        self.check_database()
    
    def setup_ui(self):
        """Setup main UI"""
        # Header
        self.create_header()
        
        # Main container
        self.main_container = Frame(self.root, bg=self.colors['light'])
        self.main_container.pack(fill=BOTH, expand=True)
        
        # Sidebar
        self.create_sidebar()
        
        # Content area
        self.content_area = Frame(self.main_container, bg=self.colors['white'])
        self.content_area.pack(side=LEFT, fill=BOTH, expand=True)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.content_area)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        # Initialize modules
        self.init_modules()
        
        # Bind tab change event
        self.notebook.bind('<<NotebookTabChanged>>', self.on_tab_change)
    
    def create_header(self):
        """Create application header"""
        header = Frame(self.root, bg=self.colors['header'], height=80)
        header.pack(fill=X)
        
        # Left side with logo
        left_header = Frame(header, bg=self.colors['header'])
        left_header.pack(side=LEFT, padx=20, pady=10)
        
        # Try to load logo, use text if not found
        if os.path.exists(Config.LOGO_PATH):
            try:
                self.logo_img = PhotoImage(file=Config.LOGO_PATH)
                self.logo_img = self.logo_img.subsample(4, 4)
                Label(left_header, image=self.logo_img, 
                      bg=self.colors['header']).pack(side=LEFT, padx=10)
            except:
                pass
        
        Label(left_header, text="🏥", font=("Segoe UI", 32), 
              bg=self.colors['header'], fg=self.colors['white']).pack(side=LEFT, padx=10)
        
        title_frame = Frame(left_header, bg=self.colors['header'])
        title_frame.pack(side=LEFT)
        
        Label(title_frame, text=Config.APP_NAME, 
              font=("Segoe UI", 20, "bold"), bg=self.colors['header'], 
              fg=self.colors['white']).pack(anchor='w')
        
        Label(title_frame, text="Complete Healthcare Management System", 
              font=("Segoe UI", 10), bg=self.colors['header'], 
              fg=self.colors['light']).pack(anchor='w')
        
        # Right side with user info
        right_header = Frame(header, bg=self.colors['header'])
        right_header.pack(side=RIGHT, padx=20, pady=10)
        
        # User info
        user_frame = Frame(right_header, bg=self.colors['header'])
        user_frame.pack()
        
        Label(user_frame, text="👤", font=("Segoe UI", 14), 
              bg=self.colors['header'], fg=self.colors['white']).pack(side=LEFT, padx=5)
        
        Label(user_frame, text=f"Welcome, {self.current_user}", 
              font=("Segoe UI", 10, "bold"), bg=self.colors['header'], 
              fg=self.colors['white']).pack(side=LEFT)
    
    def create_sidebar(self):
        """Create navigation sidebar"""
        sidebar = Frame(self.main_container, bg=self.colors['sidebar'], width=200)
        sidebar.pack(side=LEFT, fill=Y)
        sidebar.pack_propagate(False)
        
        # Sidebar title
        Label(sidebar, text="MAIN MENU", font=("Segoe UI", 12, "bold"),
              bg=self.colors['sidebar'], fg=self.colors['light']).pack(pady=20)
        
        # Navigation buttons
        nav_items = [
            ("📊 Dashboard", 0),
            ("👥 Patient Management", 1),
            ("💊 Prescription", 2),
            ("💰 Billing", 3),
            ("📈 Reports", 4),
            ("⚙️ Settings", 5),
            ("🚪 Logout", 'logout')
        ]
        
        for text, tab_index in nav_items:
            if tab_index == 'logout':
                btn = Button(sidebar, text=text, command=self.logout,
                            bg=self.colors['sidebar'], fg=self.colors['light'],
                            font=("Segoe UI", 10), bd=0, padx=20, pady=10,
                            activebackground=self.colors['danger'],
                            activeforeground=self.colors['white'],
                            anchor='w', width=20)
            else:
                btn = Button(sidebar, text=text, 
                            command=lambda idx=tab_index: self.notebook.select(idx),
                            bg=self.colors['sidebar'], fg=self.colors['light'],
                            font=("Segoe UI", 10), bd=0, padx=20, pady=10,
                            activebackground=self.colors['accent'],
                            activeforeground=self.colors['white'],
                            anchor='w', width=20)
            
            btn.pack(pady=2)
            
            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=self.colors['accent']))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=self.colors['sidebar']))
    
    def init_modules(self):
        """Initialize all modules"""
        # Dashboard tab
        dashboard_frame = Frame(self.notebook, bg=self.colors['white'])
        self.notebook.add(dashboard_frame, text="📊 Dashboard")
        self.dashboard = DashboardModule(dashboard_frame)
        
        # Patient Management tab
        patient_frame = Frame(self.notebook, bg=self.colors['white'])
        self.notebook.add(patient_frame, text="👥 Patient Management")
        self.patient_module = PatientModule(patient_frame, self.refresh_dashboard)
        
        # Prescription tab
        prescription_frame = Frame(self.notebook, bg=self.colors['white'])
        self.notebook.add(prescription_frame, text="💊 Prescription")
        self.prescription_module = PrescriptionModule(prescription_frame, self.refresh_dashboard)
        
        # Billing tab
        billing_frame = Frame(self.notebook, bg=self.colors['white'])
        self.notebook.add(billing_frame, text="💰 Billing")
        self.billing_module = BillingModule(billing_frame, self.refresh_dashboard)
        
        # Reports tab
        reports_frame = Frame(self.notebook, bg=self.colors['white'])
        self.notebook.add(reports_frame, text="📈 Reports")
        self.reports_module = ReportsModule(reports_frame, self.refresh_dashboard)
        
        # Settings tab
        settings_frame = Frame(self.notebook, bg=self.colors['white'])
        self.notebook.add(settings_frame, text="⚙️ Settings")
        self.settings_module = SettingsModule(settings_frame, self.refresh_dashboard)
    
    def on_tab_change(self, event):
        """Called when tab changes"""
        current_tab = self.notebook.index(self.notebook.select())
        print(f"Switched to tab: {current_tab}")
        
        # Refresh data based on tab
        if current_tab == 0:  # Dashboard
            self.dashboard.load_recent_patients()
            self.dashboard.update_stats()
        elif current_tab == 1:  # Patient Management
            if hasattr(self.patient_module, 'search_patients'):
                self.patient_module.search_patients()
    
    def check_database(self):
        """Check database connection"""
        conn = db.connect()
        if conn:
            print("✅ Database Connected successfully!")
        else:
            print("❌ Database Connection Failed")
            messagebox.showerror("Database Error", 
                                "Cannot connect to database. Please check your MySQL connection and config.py")
    
    def refresh_dashboard(self):
        """Refresh dashboard data"""
        if hasattr(self, 'dashboard'):
            self.dashboard.load_recent_patients()
            self.dashboard.update_stats()
    
    def logout(self):
        """Logout from application"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()

if __name__ == "__main__":
    root = Tk()
    app = HospitalManagementSystem(root)
    root.mainloop()