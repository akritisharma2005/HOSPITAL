# utils/__init__.py
"""
Utility modules for Hospital Management System
Contains helper functions, validators, and PDF generator
"""

from .helpers import Helpers
from .validators import Validators
from .pdf_generator import PDFGenerator

# Create instances for easy access
helpers = Helpers()
validators = Validators()
pdf_gen = PDFGenerator()

# Version info
__version__ = '1.0.0'
__author__ = 'Akriti Sharma'

# What to import when someone does: from utils import *
__all__ = ['helpers', 'validators', 'pdf_gen', 'Helpers', 'Validators', 'PDFGenerator']