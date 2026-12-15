# modules/__init__.py
"""
Application modules for Hospital Management System
Contains all major functional modules
"""

from .dashboard import DashboardModule
from .patient import PatientModule
from .prescription import PrescriptionModule
from .billing import BillingModule
from .reports import ReportsModule

# Module registry for dynamic loading
MODULES = {
    'dashboard': DashboardModule,
    'patient': PatientModule,
    'prescription': PrescriptionModule,
    'billing': BillingModule,
    'reports': ReportsModule
}

# Version info
__version__ = '1.0.0'
__all__ = ['DashboardModule', 'PatientModule', 'PrescriptionModule', 
           'BillingModule', 'ReportsModule', 'MODULES']

def get_module(module_name, parent, **kwargs):
    """
    Dynamically get a module instance
    Usage: module = get_module('dashboard', parent_frame)
    """
    if module_name in MODULES:
        return MODULES[module_name](parent, **kwargs)
    else:
        raise ValueError(f"Module {module_name} not found")