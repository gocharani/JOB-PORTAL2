from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_this_app'

# Database Configuration
DB_NAME = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        try:
            conn = get_db_connection()
            with conn:
                cursor = conn.cursor()
                sql = "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)"
                cursor.execute(sql, (name, email, password, role))
            conn.close()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered!', 'danger')
        except Exception as e:
            flash(f'An error occurred: {str(e)}', 'danger')
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "SELECT * FROM users WHERE email = ?"
        cursor.execute(sql, (email,))
        user = cursor.fetchone()
        conn.close()

        if user and user['password'] == password:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_role'] = user['role']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!', 'danger')

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login to access the dashboard.', 'warning')
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    role = session['user_role']
    conn = get_db_connection()
    
    if role == 'Employer':
        cursor = conn.cursor()
        sql = "SELECT * FROM jobs WHERE employer_id = ? ORDER BY posted_at DESC"
        cursor.execute(sql, (user_id,))
        employer_jobs = cursor.fetchall()
        
        # Fetch applications for these jobs
        sql_apps = """
            SELECT a.id, u.id as applicant_id, u.name as applicant_name, u.email, u.resume_link, u.about_me, a.status, j.title as job_title, a.applied_at 
            FROM applications a
            JOIN users u ON a.user_id = u.id
            JOIN jobs j ON a.job_id = j.id
            WHERE j.employer_id = ?
            ORDER BY a.applied_at DESC
        """
        cursor.execute(sql_apps, (user_id,))
        applications = cursor.fetchall()
            
        # Calculate metrics
        shortlisted_count = sum(1 for app in applications if app['status'] == 'Shortlisted')
        pending_count = sum(1 for app in applications if app['status'] == 'Pending')
        conn.close()
        return render_template('dashboard.html', jobs=employer_jobs, applications=applications, shortlisted_count=shortlisted_count, pending_count=pending_count)
    
    else: # Seeker
        cursor = conn.cursor()
        sql_apps = """
            SELECT j.title, j.company, j.description, a.status, a.applied_at 
            FROM applications a
            JOIN jobs j ON a.job_id = j.id
            WHERE a.user_id = ?
            ORDER BY a.applied_at DESC
        """
        cursor.execute(sql_apps, (user_id,))
        applied_jobs = cursor.fetchall()
        conn.close()
        return render_template('dashboard.html', applied_jobs=applied_jobs)

@app.route('/update_application/<int:app_id>', methods=['POST'])
def update_application(app_id):
    if 'user_id' not in session or session.get('user_role') != 'Employer':
        return redirect(url_for('login'))
    
    status = request.form.get('status')
    conn = get_db_connection()
    with conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE applications SET status = ? WHERE id = ?", (status, app_id))
    conn.close()
    flash(f'Application status updated to {status}!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/post_job', methods=['GET', 'POST'])
def post_job():
    if 'user_id' not in session or session.get('user_role') != 'Employer':
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('home'))

    if request.method == 'POST':
        title = request.form.get('title')
        company = request.form.get('company')
        description = request.form.get('description')
        employer_id = session['user_id']

        conn = get_db_connection()
        with conn:
            cursor = conn.cursor()
            sql = "INSERT INTO jobs (employer_id, title, company, description) VALUES (?, ?, ?, ?)"
            cursor.execute(sql, (employer_id, title, company, description))
        conn.close()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('post_job.html')

@app.route('/jobs')
def job_listings():
    conn = get_db_connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM jobs ORDER BY posted_at DESC"
    cursor.execute(sql)
    jobs = cursor.fetchall()
    
    applied_job_ids = []
    if 'user_id' in session and session.get('user_role') == 'Seeker':
        sql_applied = "SELECT job_id FROM applications WHERE user_id = ?"
        cursor.execute(sql_applied, (session['user_id'],))
        applied = cursor.fetchall()
        applied_job_ids = [a['job_id'] for a in applied]
            
    conn.close()
    return render_template('jobs.html', jobs=jobs, applied_job_ids=applied_job_ids)

@app.route('/apply/<int:job_id>', methods=['POST'])
def apply_job(job_id):
    if 'user_id' not in session or session.get('user_role') != 'Seeker':
        flash('Please login as a Job Seeker to apply.', 'warning')
        return redirect(url_for('login'))

    user_id = session['user_id']
    conn = get_db_connection()
    try:
        with conn:
            cursor = conn.cursor()
            sql = "INSERT INTO applications (user_id, job_id) VALUES (?, ?)"
            cursor.execute(sql, (user_id, job_id))
        flash('Successfully applied for the job!', 'success')
    except sqlite3.IntegrityError:
        flash('You have already applied for this job.', 'info')
    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'danger')
    finally:
        conn.close()

    return redirect(url_for('job_listings'))

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        flash('Please login to access your profile.', 'warning')
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    role = session['user_role']
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form.get('name')
        about_me = request.form.get('about_me')
        
        with conn:
            cursor = conn.cursor()
            if role == 'Seeker':
                resume_link = request.form.get('resume_link')
                cursor.execute("UPDATE users SET name=?, about_me=?, resume_link=? WHERE id=?", (name, about_me, resume_link, user_id))
            else:
                company_name = request.form.get('company_name')
                cursor.execute("UPDATE users SET name=?, about_me=?, company_name=? WHERE id=?", (name, about_me, company_name, user_id))
                
        session['user_name'] = name
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
        
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user_data = cursor.fetchone()
    conn.close()
    
    return render_template('profile.html', user=user_data)

if __name__ == '__main__':
    app.run(debug=True)
