# Online Job Portal System

A complete Job Portal Web Application built with Python (Flask) and MySQL.

## Features
- **Modern Premium UI:** Uses glassmorphism and stunning aesthetics.
- **Roles:** Employer and Job Seeker
- **Employer:** Can post jobs and view applicants.
- **Job Seeker:** Can view all available jobs and apply in one click.
- **Dashboard:** Role-based personalized dashboards.

## Setup Instructions

1. **Install Dependencies:**
   Make sure you have Python installed. Run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Setup:**
   Ensure you have a MySQL server running locally.
   - You can use tools like XAMPP, WAMP, or MySQL Workbench.
   - Run the provided `database.sql` script into your MySQL server to set up the `job_portal` database and its tables.

3. **Configure Database Credentials:**
   Open `app.py` and modify the Database Configuration section explicitly tailored to your MySQL setup (Host, DB_USER, DB_PASSWORD). Default is root and no password.

4. **Run Application:**
   Run the Flask server:
   ```bash
   python app.py
   ```
   Open your browser and navigate to `http://127.0.0.1:5000/`.
