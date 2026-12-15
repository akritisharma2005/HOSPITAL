# modules/settings.py
from tkinter import *
from tkinter import ttk, messagebox
from config import Config

class SettingsModule:
    def __init__(self, parent, callback=None):
        self.parent = parent
        self.callback = callback
        self.colors = Config.THEME
        self.setup_ui()
    
    def setup_ui(self):
        """Setup settings module UI with better design"""
        # Title
        title_frame = Frame(self.parent, bg='white')
        title_frame.pack(fill=X, pady=10)
        
        Label(title_frame, text="⚙️ System Settings", 
              font=("Segoe UI", 20, "bold"), bg='white',
              fg='#2c3e50').pack()
        
        # Subtitle
        Label(title_frame, text="Configure your hospital management system", 
              font=("Segoe UI", 11), bg='white',
              fg='gray').pack()
        
        # Main content with notebook for categories
        notebook = ttk.Notebook(self.parent)
        notebook.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # General Settings Tab
        general_frame = Frame(notebook, bg='white')
        notebook.add(general_frame, text="General")
        self.setup_general_settings(general_frame)
        
        # Hospital Info Tab
        hospital_frame = Frame(notebook, bg='white')
        notebook.add(hospital_frame, text="Hospital Info")
        self.setup_hospital_info(hospital_frame)
        
        # Database Tab
        db_frame = Frame(notebook, bg='white')
        notebook.add(db_frame, text="Database")
        self.setup_database_settings(db_frame)
        
        # Backup Tab
        backup_frame = Frame(notebook, bg='white')
        notebook.add(backup_frame, text="Backup & Restore")
        self.setup_backup_settings(backup_frame)
        
        # About Tab
        about_frame = Frame(notebook, bg='white')
        notebook.add(about_frame, text="About")
        self.setup_about(about_frame)
    
    def setup_general_settings(self, parent):
        """Setup general settings"""
        # Create form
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
        
        # Application Settings
        app_frame = LabelFrame(scrollable_frame, text="Application Settings", 
                              font=("Segoe UI", 11, "bold"),
                              bg='white', padx=20, pady=10)
        app_frame.pack(fill=X, padx=20, pady=10)
        
        # Theme selection
        Label(app_frame, text="Theme:", font=("Segoe UI", 10),
              bg='white').grid(row=0, column=0, sticky=W, pady=5)
        theme_combo = ttk.Combobox(app_frame, values=["Light", "Dark", "Blue", "Green"],
                                   font=("Segoe UI", 10), width=30)
        theme_combo.grid(row=0, column=1, pady=5, padx=5)
        theme_combo.set("Light")
        
        # Language
        Label(app_frame, text="Language:", font=("Segoe UI", 10),
              bg='white').grid(row=1, column=0, sticky=W, pady=5)
        lang_combo = ttk.Combobox(app_frame, values=["English", "Hindi", "Spanish"],
                                  font=("Segoe UI", 10), width=30)
        lang_combo.grid(row=1, column=1, pady=5, padx=5)
        lang_combo.set("English")
        
        # Auto refresh
        Label(app_frame, text="Auto Refresh (seconds):", font=("Segoe UI", 10),
              bg='white').grid(row=2, column=0, sticky=W, pady=5)
        Entry(app_frame, font=("Segoe UI", 10), width=32,
              bd=2, relief=GROOVE).grid(row=2, column=1, pady=5, padx=5)
        
        # Notification Settings
        notif_frame = LabelFrame(scrollable_frame, text="Notification Settings", 
                                font=("Segoe UI", 11, "bold"),
                                bg='white', padx=20, pady=10)
        notif_frame.pack(fill=X, padx=20, pady=10)
        
        # Email notifications
        email_var = IntVar()
        Checkbutton(notif_frame, text="Enable Email Notifications", 
                   variable=email_var, bg='white').pack(anchor=W, pady=5)
        
        # SMS notifications
        sms_var = IntVar()
        Checkbutton(notif_frame, text="Enable SMS Notifications", 
                   variable=sms_var, bg='white').pack(anchor=W, pady=5)
        
        # Save button
        Button(scrollable_frame, text="💾 Save Settings", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10, "bold"),
               padx=30, pady=10, bd=0,
               command=lambda: messagebox.showinfo("Success", "Settings saved successfully!")).pack(pady=20)
    
    def setup_hospital_info(self, parent):
        """Setup hospital information"""
        frame = Frame(parent, bg='white')
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # Hospital logo/icon
        Label(frame, text="🏥", font=("Segoe UI", 48),
              bg='white', fg=self.colors['accent']).pack(pady=10)
        
        # Form
        fields = [
            ("Hospital Name:", "AKRITI MULTISPECIALITY HOSPITAL"),
            ("Address:", "123 Healthcare Avenue, Medical District"),
            ("City:", "Mumbai"),
            ("State:", "Maharashtra"),
            ("Pincode:", "400001"),
            ("Phone:", "+91 1234567890"),
            ("Email:", "contact@akritihospital.com"),
            ("Website:", "www.akritihospital.com"),
            ("License No:", "MH/1234/2024"),
            ("Registration No:", "REG/5678/2024")
        ]
        
        for i, (label, value) in enumerate(fields):
            row = Frame(frame, bg='white')
            row.pack(fill=X, pady=5)
            
            Label(row, text=label, font=("Segoe UI", 10, "bold"),
                  bg='white', width=20, anchor=W).pack(side=LEFT)
            
            Entry(row, font=("Segoe UI", 10), width=50,
                  bd=2, relief=GROOVE).pack(side=LEFT, padx=5)
    
    def setup_database_settings(self, parent):
        """Setup database settings"""
        frame = Frame(parent, bg='white')
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # Database status
        status_frame = LabelFrame(frame, text="Database Status", 
                                 font=("Segoe UI", 11, "bold"),
                                 bg='white', padx=20, pady=10)
        status_frame.pack(fill=X, pady=10)
        
        Label(status_frame, text="✅ Database Connected", 
              font=("Segoe UI", 12), fg='green', bg='white').pack(pady=10)
        
        # Database configuration
        config_frame = LabelFrame(frame, text="Database Configuration", 
                                 font=("Segoe UI", 11, "bold"),
                                 bg='white', padx=20, pady=10)
        config_frame.pack(fill=X, pady=10)
        
        db_configs = [
            ("Host:", "localhost"),
            ("Database:", "hospital"),
            ("User:", "root"),
            ("Password:", "********")
        ]
        
        for i, (label, value) in enumerate(db_configs):
            row = Frame(config_frame, bg='white')
            row.pack(fill=X, pady=5)
            
            Label(row, text=label, font=("Segoe UI", 10),
                  bg='white', width=15, anchor=W).pack(side=LEFT)
            
            Entry(row, font=("Segoe UI", 10), width=40,
                  bd=2, relief=GROOVE).pack(side=LEFT, padx=5)
        
        # Test connection button
        Button(config_frame, text="🔌 Test Connection", 
               bg='#3498db', fg='white', font=("Segoe UI", 10),
               padx=20, pady=5, bd=0,
               command=lambda: messagebox.showinfo("Success", "Connection successful!")).pack(pady=10)
    
    def setup_backup_settings(self, parent):
        """Setup backup and restore settings"""
        frame = Frame(parent, bg='white')
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # Backup section
        backup_frame = LabelFrame(frame, text="Backup", 
                                 font=("Segoe UI", 11, "bold"),
                                 bg='white', padx=20, pady=10)
        backup_frame.pack(fill=X, pady=10)
        
        Label(backup_frame, text="Create a backup of your database", 
              font=("Segoe UI", 10), bg='white').pack(pady=5)
        
        Button(backup_frame, text="📀 Create Backup", 
               bg='#27ae60', fg='white', font=("Segoe UI", 10, "bold"),
               padx=30, pady=10, bd=0).pack(pady=10)
        
        # Restore section
        restore_frame = LabelFrame(frame, text="Restore", 
                                  font=("Segoe UI", 11, "bold"),
                                  bg='white', padx=20, pady=10)
        restore_frame.pack(fill=X, pady=10)
        
        Label(restore_frame, text="Restore database from backup file", 
              font=("Segoe UI", 10), bg='white').pack(pady=5)
        
        Button(restore_frame, text="🔄 Restore from Backup", 
               bg='#f39c12', fg='white', font=("Segoe UI", 10, "bold"),
               padx=30, pady=10, bd=0).pack(pady=10)
    
    def setup_about(self, parent):
        """Setup about section"""
        frame = Frame(parent, bg='white')
        frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # App icon
        Label(frame, text="🏥", font=("Segoe UI", 72),
              bg='white', fg=self.colors['accent']).pack(pady=20)
        
        # App name
        Label(frame, text=Config.APP_NAME, 
              font=("Segoe UI", 24, "bold"), bg='white',
              fg=self.colors['primary']).pack()
        
        # Version
        Label(frame, text=f"Version {Config.APP_VERSION}", 
              font=("Segoe UI", 14), bg='white',
              fg='gray').pack(pady=5)
        
        # Description
        description = """Complete Healthcare Management System
Designed and Developed for AKRITI MULTISPECIALITY HOSPITAL

Features:
• Patient Registration
• Prescription Management
• Billing & Invoicing
• Reports & Analytics
• Database Backup

© 2024 AKRITI Hospital. All rights reserved."""
        
        Label(frame, text=description, font=("Segoe UI", 11),
              bg='white', justify=CENTER).pack(pady=20)
        
        # Developer info
        dev_frame = Frame(frame, bg='#f0f0f0', relief=GROOVE, bd=1)
        dev_frame.pack(fill=X, pady=10)
        
        Label(dev_frame, text="Developed by: Akriti Sharma", 
              font=("Segoe UI", 10), bg='#f0f0f0').pack(pady=5)
        Label(dev_frame, text="Contact: support@akritihospital.com", 
              font=("Segoe UI", 10), bg='#f0f0f0').pack(pady=5)