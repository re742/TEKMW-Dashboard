from flask import Flask, render_template, request, redirect, session, flash, url_for
import jaydebeapi
import smtplib
from email.mime.text import MIMEText
from random import randint
from werkzeug.security import generate_password_hash, check_password_hash
import config
import time
import re
import os
import dropbox
from werkzeug.utils import secure_filename
from datetime import timedelta
from config import ALLOWED_EXTENSIONS
from flask import Flask, render_template, request, redirect, session, flash, url_for
from werkzeug.utils import secure_filename
import jaydebeapi
from db_utils import insert_upload_record
from dropbox_utils import upload_to_dropbox, delete_from_dropbox
from datetime import datetime
import os
from flask import flash, redirect, url_for, session, request
from flask import Flask, render_template, request, redirect, session, url_for, flash
from db_utils import insert_upload_record, get_uploads_by_email, delete_upload_record
from db_utils import insert_upload_record
from datetime import datetime
from flask import send_file

# Initialize Flask application
app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.permanent_session_lifetime = timedelta(minutes=30)

# Configure upload folder
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB file size limit

UPLOAD_FOLDER = 'uploads'  # Local folder where temp files will be stored

# Create the folder if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Database Utilities
def get_db_connection():
    try:
        return jaydebeapi.connect(
            config.DB_DRIVER,
            config.DB_URL,
            [config.DB_USER, config.DB_PASSWORD],
            config.DB_JAR
        )
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        raise

def create_tables():
    """Create required database tables"""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {config.TABLE_NAME} (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                first_name VARCHAR(50),
                last_name VARCHAR(50),
                email VARCHAR(100) UNIQUE,
                password VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Uploads table
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {config.UPLOADS_TABLE_NAME} (
                id BIGINT  AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(100),
                file_name VARCHAR(255),
                file_url VARCHAR(500),
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("✅ Database tables verified/created")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        raise
    finally:
        if conn:
            conn.close()

            # Email Utilities
def send_email(recipient, subject, message):
    try:
        msg = MIMEText(message)
        msg['Subject'] = subject
        msg['From'] = config.EMAIL_ADDRESS
        msg['To'] = recipient

        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            # print("DEBUG: Starting TLS..")
            server.login(config.EMAIL_ADDRESS, config.EMAIL_PASSWORD)
            # print(f"DEBUG: Logged in as {config.EMAIL_ADDRESS}")  # ✅
            server.send_message(msg)
            # print(f"✅ Email successfully sent to {recipient}")  # ✅

        return True
    except Exception as e:
        print(f"❌ Email sending failed: {e}")
        return False
    
    

# Authentication Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            firstname = request.form['firstname'].strip()
            lastname = request.form['lastname'].strip()
            email = request.form['email'].lower().strip()
            password = request.form['password']
            confirm_password = request.form['confirm_password']

            # Step 1: Basic validation
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                flash("Invalid email format.", "error")
                return render_template('register.html', firstname=firstname, lastname=lastname, email=email)
            
        
            if password != confirm_password:
                flash("Passwords do not match!", "error")
                return render_template('register.html', firstname=firstname, lastname=lastname, email=email)

            if len(password) < 8:
                flash("Password must be at least 8 characters.", "error")
                return render_template('register.html', firstname=firstname, lastname=lastname, email=email)

            conn = get_db_connection()
            cursor = conn.cursor()

            # Step 2: Check if email already registered
            cursor.execute(f"SELECT id FROM {config.TABLE_NAME} WHERE email = ?", (email,))
            if cursor.fetchone():
                flash("Email already registered. Please login.", "info")
                return redirect(url_for('login'))

            # Step 3: Generate OTP and store in session
            otp = str(randint(100000, 999999))
            session['registration_otp'] = otp
            session['registration_data'] = {
                'firstname': firstname,
                'lastname': lastname,
                'email': email,
                'password_hash': generate_password_hash(password)
            }
            session['otp_expiry'] = time.time() + 300  # 5 min expiry

            # Step 4: Send OTP email with debug print
            print(f"DEBUG - Generated OTP for {email}: {otp}")
            email_sent = send_email(email, 'TEKMW OTP Verification', f'Your OTP is {otp}')

            if not email_sent:
                print(f"DEBUG - Email failed to send to {email}")
                flash("Failed to send OTP. Please try again.", "error")
                return render_template('register.html', firstname=firstname, lastname=lastname, email=email)

            print(f"DEBUG - OTP email successfully sent to {email}")
            flash("OTP sent to your email. Please verify.", "success")
            return redirect(url_for('verify_otp', purpose='register', email=email))

        except Exception as e:
            print(f"❌ Registration error: {str(e)}")
            flash("An error occurred during registration.", "error")
        finally:
            if 'conn' in locals():
                conn.close()

    return render_template('register.html')


@app.route('/verify_otp/forgot/<email>', methods=['GET', 'POST'])
def verify_otp_forgot(email):
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        stored_otp = session.get('otp')
        stored_email = session.get('otp_email')

        if entered_otp == stored_otp and email == stored_email:
            flash("OTP verified! Please reset your password.", "success")
            return redirect(url_for('reset_password', email=email))
        else:
            flash("Invalid OTP. Please try again.", "error")

    return render_template('otp_verify.html', purpose='forgot', email=email)



@app.route('/reset_password/<email>', methods=['GET', 'POST'])
def reset_password(email):
    email = email.lower().strip()  # Ensure it's normalized

    if request.method == 'POST':
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template('reset_password.html', email=email)

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return render_template('reset_password.html', email=email)

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            hashed_password = generate_password_hash(password)
            cursor.execute(f"UPDATE {config.TABLE_NAME} SET password = ? WHERE email = ?", (hashed_password, email))
            conn.commit()
            flash("Password reset successful. Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            print("Reset error:", e)
            flash("Error resetting password.", "error")
        finally:
            conn.close()

    return render_template('reset_password.html', email=email)


@app.route('/verify_otp/<purpose>', methods=['GET', 'POST'])
def verify_otp(purpose):
    email = request.args.get('email')
    if not email:
        flash("Email missing in request.", "error")
        return redirect(url_for('index'))

    if request.method == 'POST':
        entered_otp = request.form['otp']
        
        # Choose correct session key based on purpose
        if purpose == 'register':
            actual_otp = session.get('registration_otp')
            expiry = session.get('otp_expiry', 0)
        elif purpose == 'reset':
            actual_otp = session.get('otp')
            expiry = session.get('otp_expiry', 0)
        else:
            flash("Invalid purpose.", "error")
            return redirect(url_for('index'))

        if time.time() > expiry:
            flash("OTP expired. Please try again.", "error")
            return redirect(url_for('forgot_password') if purpose == 'reset' else url_for('register'))

        if entered_otp == actual_otp:
            if purpose == 'register':
                # complete registration
                data = session.get('registration_data')
                if data:
                    try:
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        # cursor.execute(
                        #     f"INSERT INTO {config.TABLE_NAME} (firstname, lastname, email, password) VALUES (?, ?, ?, ?)",
                        #     (data['firstname'], data['lastname'], data['email'], data['password_hash'])
                        # )
                        cursor.execute(
                              f"INSERT INTO {config.TABLE_NAME} (first_name, last_name, email, password) VALUES (?, ?, ?, ?)",
                             (data['firstname'], data['lastname'], data['email'], data['password_hash'])
                         )

                        conn.commit()
                        session.pop('registration_otp', None)
                        session.pop('registration_data', None)
                        session.pop('otp_expiry', None)
                        flash("Registration successful!", "success")
                        return redirect(url_for('login'))
                    finally:
                        conn.close()
            elif purpose == 'reset':
                flash("OTP verified! Please reset your password.", "success")
                return redirect(url_for('reset_password', email=email))
        else:
            flash("Incorrect OTP.", "error")

    return render_template('otp_verify.html', purpose=purpose, email=email)

@app.route('/resend_otp/<purpose>/<email>')
def resend_otp(purpose, email):
    if purpose == 'register':
        otp = str(randint(100000, 999999))
        session['registration_otp'] = otp
        session['otp_expiry'] = time.time() + 300

        send_email(email, 'TEKMW OTP Verification', f'Your new OTP is: {otp}')
        flash("OTP resent successfully.", "success")
        return redirect(url_for('verify_otp', purpose='register', email=email))

    elif purpose == 'reset':
        otp = str(randint(100000, 999999))
        session['otp'] = otp
        session['otp_email'] = email
        session['otp_expiry'] = time.time() + 300

        send_email(email, "TEKMW OTP for Password Reset", f"Your new OTP is: {otp}")
        flash("OTP resent successfully.", "success")
        return redirect(url_for('verify_otp', purpose='reset', email=email))

    flash("Invalid purpose for OTP resend.", "error")
    return redirect(url_for('index'))

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         email = request.form['email'].lower().strip()
#         password = request.form['password']

#         conn = get_db_connection()
#         try:
#             cursor = conn.cursor()
#             cursor.execute(
#                 f"SELECT id, password FROM {config.TABLE_NAME} WHERE email = ?", 
#                 (email,)
#             )
#             user = cursor.fetchone()
            
#             if user and check_password_hash(user[1], password):
#                 session['user_id'] = user[0]
#                 session['email'] = email
#                 session.permanent = True
#                 flash('Login successful!', 'success')
#                 return redirect(url_for('dashboard'))
#             else:
#                 flash('Invalid email or password.', 'error')
#         except Exception as e:
#             print(f"Login error: {e}")
#             flash("Login failed. Please try again.", "error")
#         finally:
#             conn.close()
    
#     return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].lower().strip()
        password = request.form['password']

        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            # Fetch id, password, and first_name from database
            cursor.execute(
                f"SELECT id, password, first_name FROM {config.TABLE_NAME} WHERE email = ?", 
                (email,)
            )
            user = cursor.fetchone()
            
            if user and check_password_hash(user[1], password):
                session['user_id'] = user[0]
                session['email'] = email
                session['first_name'] = user[2]   # ✅ store first_name in session
                session.permanent = True
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password.', 'error')
        except Exception as e:
            print(f"Login error: {e}")
            flash("Login failed. Please try again.", "error")
        finally:
            conn.close()
    
    return render_template('login.html')


@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']

        # Check if the email is in DB
        conn = get_db_connection()
        curs = conn.cursor()
        # curs.execute("SELECT * FROM users WHERE email = ?", (email,))
        curs.execute(f"SELECT * FROM {config.TABLE_NAME} WHERE email = ?", (email,))

        user = curs.fetchone()

        if not user:
            flash("Email not found. Please register.")
            return redirect('/forgot_password')

        # Generate OTP and store it in session
        otp = str(randint(100000, 999999))
        session['otp'] = otp
        session['otp_email'] = email
        session['otp_expiry'] = time.time() + 300  # 5 min expiry

        # Send OTP to email
        send_email(email, "TEKMW OTP for Password Reset", f"Your OTP is: {otp}")
        flash("OTP sent to your email")

        # Redirect to OTP verification
        # return redirect(f'/verify_otp/forgot/{email}')
        return redirect(url_for('verify_otp', purpose='reset', email=email))
    return render_template('forgot_password.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))

from flask import make_response

@app.route('/dashboard')
def dashboard():
    if 'email' not in session:
        flash('Please log in to access the dashboard', 'error')
        return redirect(url_for('login'))

    email = session['email']
    uploads = get_uploads_by_email(email)
    
    # Ensure fresh load
    response = make_response(render_template('dashboard.html', uploads=uploads, email=email))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# def is_allowed(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# from flask import request, session, flash, redirect, url_for
# from werkzeug.utils import secure_filename
# from datetime import datetime
# import dropbox
# from config import DROPBOX_UPLOAD_FOLDER, ALLOWED_EXTENSIONS
# from dropbox_utils import get_fresh_access_token
# from db_utils import insert_upload_record



# @app.route('/upload', methods=['POST'])
# def upload_file():
#     if 'email' not in session:
#         flash("⚠️ Login required.", "warning")
#         return redirect(url_for("dashboard"))

#     email = session['email']
#     file = request.files.get('file')
#     print("Received file upload request.")

#     if not file or file.filename.strip() == '':
#         flash("⚠️ No file selected.", "warning")
#         return redirect(url_for("dashboard"))

#     original_filename = secure_filename(file.filename)
#     ext = original_filename.rsplit('.', 1)[-1].lower()
#     print(f"Original filename: {original_filename}, Extension: {ext}")


#     if ext not in ALLOWED_EXTENSIONS:
#         flash("❌ Only CSV, JSON, XML, or Excel files are allowed.", "error")
#         print("File extension not allowed.")
#         return redirect(url_for("dashboard"))

#     try:
#         print("Attempting to get fresh Dropbox access token...")
#         access_token = get_fresh_access_token()
#         if not access_token:
#             flash("❌ Dropbox access token refresh failed.", "error")
#             print("Failed to get fresh Dropbox access token.")
#             return redirect(url_for("dashboard"))

#         print("Successfully retrieved access token. Initializing Dropbox client.")
#         dbx = dropbox.Dropbox(access_token)
#         username_prefix = email.split('@')[0]
#         dropbox_filename = f"{username_prefix}_{original_filename}"
#         dropbox_path = f"{DROPBOX_UPLOAD_FOLDER}/{dropbox_filename}"

#         print(f"Attempting to upload file to Dropbox path: {dropbox_path}")
#         dbx.files_upload(file.read(), dropbox_path, mode=dropbox.files.WriteMode.overwrite)
#         print("File successfully uploaded to Dropbox.")

#         print("Creating or retrieving shared link...")
#         try:
#             shared_link_metadata = dbx.sharing_create_shared_link_with_settings(dropbox_path)
#             print("Successfully created a new shared link.")
#         except dropbox.exceptions.ApiError as e:
#             if e.error.is_shared_link_already_exists():
#                 print("Shared link already exists. Retrieving existing link.")
#                 links = dbx.sharing_list_shared_links(path=dropbox_path, direct_only=True).links
#                 shared_link_metadata = links[0] if links else None
#             else:
#                 raise
        
#         if shared_link_metadata is None:
#             flash("❌ Dropbox link creation failed.", "error")
#             print("Dropbox link metadata is None.")
#             return redirect(url_for("dashboard"))

#         file_url = shared_link_metadata.url.replace("?dl=0", "?dl=1")
#         print(f"Shared link URL generated: {file_url}")

#         print("Attempting to insert record into the database...")
#         uploaded_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
#         status = insert_upload_record(email, original_filename, file_url, uploaded_at)
#         print(f"Database insertion status: {status}")

#         if status == "success":
#             flash("✅ File uploaded successfully.", "success")
#         elif status == "duplicate":
#             flash("⚠️ Duplicate file. Already uploaded.", "warning")
#         else:
#             flash("❌ File upload failed due to a server error.", "error")

#     except Exception as e:
#         print("An error occurred during upload or database insertion:")
#         print("Upload error:", e)
#         flash("❌ Upload failed. Try again.", "error")

#     print("Redirecting to dashboard.")
#     return redirect(url_for("dashboard"))


@app.route('/delete_file/<filename>', methods=['POST'])
def delete_file(filename):
    if 'email' not in session:
        flash("Login required", "error")
        return redirect(url_for('login'))

    email = session['email']

    try:
        # Delete from Dropbox
        delete_from_dropbox(filename)

        # Delete from H2 DB
        if delete_upload_record(email, filename):
            flash(f"{filename} deleted successfully", "success")
        else:
            flash("File not found or already deleted", "error")

    except Exception as e:
        flash(f"Error deleting file: {str(e)}", "error")

    return redirect(url_for('dashboard'))

@app.route('/mapper_service', methods=['GET'])
def mapper_service():
    file_url = request.args.get('file_url')

    if not file_url:
        flash("No file selected for processing.", "error")
        return redirect(url_for('dashboard'))

    try:
        # 👉 Your logic goes here
        # Example: generate a processed file from uploaded file
        output_file_name = "output_" + os.path.basename(file_url)
        output_file_path = os.path.join("generated_outputs", output_file_name)

        # Make sure directory exists
        os.makedirs("generated_outputs", exist_ok=True)

        # For now, just create a dummy output file
        with open(output_file_path, "w") as f:
            f.write(f"Generated output for file: {file_url}\n")

        flash(f"Output file generated: {output_file_name}", "success")
        return send_file(output_file_path, as_attachment=True)

    except Exception as e:
        flash(f"Error generating output: {str(e)}", "error")
        return redirect(url_for('dashboard'))

    
if __name__ == '__main__':
 create_tables()   # ✅ call here
app.run(debug=True)








