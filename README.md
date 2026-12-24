# Medicare Multispeciality Hospital Management System

A desktop-based Hospital Management System built with **Python, Tkinter, and MySQL**. The application provides a graphical interface for managing patient records, prescriptions, billing, reports, and system settings.

## Features

- **Dashboard** – overview of hospital activity and recent patient information.
- **Patient Management** – add, view, search, update, and delete patient records.
- **Prescription Management** – manage prescription details and generate prescription PDFs.
- **Billing & Invoicing** – create patient bills and manage payment information.
- **Reports & Analytics** – view patient, financial, prescription, and summary reports.
- **Settings** – access general, hospital, database, backup, and application information settings.
- **PDF generation** – create printable documents using ReportLab.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Tkinter / ttk | Desktop graphical user interface |
| MySQL | Database |
| mysql-connector-python | Python–MySQL connectivity |
| ReportLab | PDF generation |
| Matplotlib | Charts and analytics |
| tkcalendar | Date selection |
| Pillow | Image support |

## Project Structure

```text
HOSPITAL/
├── assets/
│   ├── logo.png
│   └── styles/
│       └── theme.py
├── database/
│   └── schema.sql
├── hospital/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   └── requirement.txt
├── modules/
│   ├── billing.py
│   ├── dashboard.py
│   ├── patient.py
│   ├── prescription.py
│   ├── reports.py
│   └── settings.py
├── utils/
│   ├── helpers.py
│   ├── pdf_generator.py
│   └── validators.py
└── README.md
```

## Requirements

Before running the application, make sure you have:

- Windows, macOS, or Linux
- Python installed
- MySQL Server running
- A MySQL database named `hospital`
- The database tables required by the application (`patients` and `medicines`, along with the additional tables/columns used by the modules)

> **Database note:** `database/schema.sql` contains database alterations and additional table definitions. It is not a complete fresh-install schema for every table used by the application. Apply it only after the base `patients` and `medicines` tables have been created and after checking the SQL statements against your MySQL version.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/akritisharma2005/HOSPITAL.git
cd HOSPITAL
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv
```

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install Python dependencies

The dependency file is located at `hospital/requirement.txt`.

```bash
pip install -r hospital/requirement.txt
```

### 4. Configure MySQL

1. Start MySQL Server.
2. Create a database named `hospital`.
3. Create the base tables required by the application.
4. Review and apply `database/schema.sql` where appropriate.
5. Configure the database connection in `hospital/config.py`.

**Security:** Do not commit database passwords, API keys, or other credentials to GitHub. Use local environment variables or a private local configuration file for credentials. If a real password has already been pushed to a public repository, change that password immediately; deleting it from the latest file does not remove it from Git history.

### 5. Run the application

From the repository's root folder, run:

```bash
python hospital/main.py
```

## Usage

After the database is configured and the application starts, use the navigation tabs to access:

1. Dashboard
2. Patient Management
3. Prescription
4. Billing
5. Reports
6. Settings

The application uses MySQL to store and retrieve hospital records. PDF prescriptions are generated through the PDF generation utility.

## Important Notes

- Keep your MySQL service running while using the application.
- Back up your database regularly.
- Do not upload real patient information, generated prescription PDFs, database backups, or credentials to a public repository.
- This project is intended for educational and demonstration purposes. It should not be used with real patient data or in a production healthcare environment without appropriate security, privacy, testing, and compliance work.

## Author

**Akriti Sharma**

GitHub: [@akritisharma2005](https://github.com/akritisharma2005)

## License

No license has been specified yet. Unless a license is added to this repository, standard copyright applies and others do not automatically have permission to reuse, modify, or distribute the code.
