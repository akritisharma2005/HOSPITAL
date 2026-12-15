# utils/pdf_generator.py
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from datetime import datetime
import os

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_styles()
    
    def setup_styles(self):
        """Setup custom styles"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Title'],
            fontSize=20,
            textColor=colors.HexColor('#2980b9'),
            alignment=1,
            spaceAfter=20
        )
        
        self.heading_style = ParagraphStyle(
            'Heading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=10,
            fontName='Helvetica-Bold'
        )
        
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=5
        )
        
        self.small_style = ParagraphStyle(
            'Small',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.gray
        )
    
    def generate_prescription(self, patient_data, medicines, filename=None):
        """Generate prescription PDF with all details"""
        if not filename:
            patient_name = patient_data.get('patient_name', 'Unknown').replace(' ', '_')
            filename = f"Prescription_{patient_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=72)
        elements = []
        
        # Hospital Header
        elements.append(Paragraph("MEDICARE MULTISPECIALITY HOSPITAL", self.title_style))
        elements.append(Paragraph("GREEN Avenue, UNA District, City  CHINTPURNI- 177110", self.normal_style))
        elements.append(Paragraph("Phone: +91 9882210522 | Email: contact@akritihospital.com", self.normal_style))
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Paragraph("=" * 80, self.normal_style))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Prescription Title
        elements.append(Paragraph("MEDICAL PRESCRIPTION", self.heading_style))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Patient Information Section
        elements.append(Paragraph("<b>PATIENT INFORMATION</b>", self.heading_style))
        
        patient_info = [
            f"<b>Patient ID:</b> PID{patient_data.get('id', 'N/A'):04d}" if isinstance(patient_data.get('id'), int) else f"<b>Patient ID:</b> {patient_data.get('id', 'N/A')}",
            f"<b>Patient Name:</b> {patient_data.get('patient_name', 'N/A')}",
            f"<b>Age:</b> {patient_data.get('age', 'N/A')} years",
            f"<b>Gender:</b> {patient_data.get('gender', 'N/A')}",
            f"<b>Blood Group:</b> {patient_data.get('blood_group', 'N/A')}",
            f"<b>Contact:</b> {patient_data.get('country_code', '')} {patient_data.get('contact', 'N/A')}",
            f"<b>Address:</b> {patient_data.get('address', 'N/A')}"
        ]
        
        for info in patient_info:
            elements.append(Paragraph(info, self.normal_style))
        elements.append(Spacer(1, 0.1 * inch))
        
        # Vitals Section
        if patient_data.get('weight') or patient_data.get('height') or patient_data.get('blood_pressure'):
            elements.append(Paragraph("<b>PATIENT VITALS</b>", self.heading_style))
            
            vitals_info = []
            if patient_data.get('weight'):
                vitals_info.append(f"<b>Weight:</b> {patient_data['weight']} kg")
            if patient_data.get('height'):
                vitals_info.append(f"<b>Height:</b> {patient_data['height']} cm")
            if patient_data.get('blood_pressure'):
                vitals_info.append(f"<b>Blood Pressure:</b> {patient_data['blood_pressure']} mmHg")
            
            vitals_text = " | ".join(vitals_info)
            elements.append(Paragraph(vitals_text, self.normal_style))
            elements.append(Spacer(1, 0.1 * inch))
        
        # Doctor Information
        elements.append(Paragraph("<b>DOCTOR INFORMATION</b>", self.heading_style))
        
        doctor_info = [
            f"<b>Doctor Name:</b> Dr. {patient_data.get('doctor_name', 'N/A')}",
            f"<b>Registration No:</b> {patient_data.get('doctor_reg', 'N/A')}",
            f"<b>Diagnosis:</b> {patient_data.get('diagnosis', 'N/A')}"
        ]
        
        for info in doctor_info:
            elements.append(Paragraph(info, self.normal_style))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Prescription Details
        elements.append(Paragraph("<b>PRESCRIPTION DETAILS</b>", self.heading_style))
        
        prescription_info = []
        if patient_data.get('issue_date'):
            prescription_info.append(f"<b>Issue Date:</b> {patient_data['issue_date']}")
        if patient_data.get('expiry_date'):
            prescription_info.append(f"<b>Expiry Date:</b> {patient_data['expiry_date']}")
        if patient_data.get('side_effect'):
            prescription_info.append(f"<b>Side Effects:</b> {patient_data['side_effect']}")
        
        if prescription_info:
            for info in prescription_info:
                elements.append(Paragraph(info, self.normal_style))
            elements.append(Spacer(1, 0.1 * inch))
        
        # Medicines Table
        elements.append(Paragraph("<b>PRESCRIBED MEDICINES</b>", self.heading_style))
        
        table_data = [["S.No", "Medicine Name", "Dose", "Frequency", "Duration", "Price (₹)"]]
        total = 0
        serial = 1
        
        for med in medicines:
            table_data.append([
                str(serial),
                med.get('medicine_name', ''),
                med.get('dose', ''),
                med.get('frequency', ''),
                med.get('duration', ''),
                f"₹{float(med.get('price', 0)):.2f}"
            ])
            total += float(med.get('price', 0))
            serial += 1
        
        table_data.append(["", "", "", "", "<b>TOTAL</b>", f"<b>₹{total:.2f}</b>"])
        
        table = Table(table_data, colWidths=[0.5*inch, 2.2*inch, 0.8*inch, 1.2*inch, 1.0*inch, 1.0*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2980b9')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -2), 1, colors.black),
            ('GRID', (0, -1), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.2 * inch))
        
        # Additional Instructions
        if patient_data.get('instructions'):
            elements.append(Paragraph("<b>Special Instructions:</b>", self.heading_style))
            elements.append(Paragraph(patient_data['instructions'], self.normal_style))
            elements.append(Spacer(1, 0.1 * inch))
        
        # Standard Instructions
        elements.append(Paragraph("<b>General Instructions:</b>", self.heading_style))
        elements.append(Paragraph("• Take medicines as prescribed by the doctor", self.normal_style))
        elements.append(Paragraph("• Complete the full course of medication", self.normal_style))
        elements.append(Paragraph("• Store medicines in a cool, dry place", self.normal_style))
        elements.append(Paragraph("• Follow up after completing the course", self.normal_style))
        
        elements.append(Spacer(1, 0.5 * inch))
        
        # Signature
        signature_frame = Table([["", ""]], colWidths=[3*inch, 2*inch])
        signature_frame.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ]))
        
        elements.append(Paragraph("_" * 30, self.normal_style))
        elements.append(Paragraph("Doctor's Signature", self.normal_style))
        
        # Date
        elements.append(Spacer(1, 0.1 * inch))
        elements.append(Paragraph(f"Date: {datetime.now().strftime('%d-%m-%Y')}", self.normal_style))
        
        # Footer
        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", 
                                 self.small_style))
        elements.append(Paragraph("This is a computer generated prescription", self.small_style))
        
        # Build PDF
        doc.build(elements)
        return filename
    
    def generate_bill(self, patient_data, medicines, filename=None):
        """Generate bill PDF"""
        if not filename:
            patient_name = patient_data.get('patient_name', 'Unknown').replace(' ', '_')
            filename = f"Bill_{patient_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        elements = []
        
        elements.append(Paragraph("MEDICARE MULTISPECIALITY HOSPITAL", self.title_style))
        elements.append(Paragraph("TAX INVOICE", self.heading_style))
        elements.append(Spacer(1, 0.2 * inch))
        
        elements.append(Paragraph(f"Bill Date: {datetime.now().strftime('%d-%m-%Y')}", self.normal_style))
        elements.append(Paragraph(f"Patient Name: {patient_data.get('patient_name', 'N/A')}", self.normal_style))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Bill content here...
        
        doc.build(elements)
        return filename