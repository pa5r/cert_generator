# app.py
import os
import uuid
import qrcode
from datetime import datetime

# Import ReportLab for PDF generation
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import registerFont
from reportlab.pdfbase.ttfonts import TTFont

from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, current_app
from flask_sqlalchemy import SQLAlchemy

from config import Config

# --- APP SETUP ---
app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

# Ensure certificate folder exists
os.makedirs(app.config['CERTIFICATES_FOLDER'], exist_ok=True)


# --- DATABASE MODEL ---
class Certificate(db.Model):
    __tablename__ = 'certificates'
    id = db.Column(db.Integer, primary_key=True)
    cert_id = db.Column(db.String(50), unique=True, nullable=False)
    student_id = db.Column(db.String(50), unique=True, nullable=False)
    student_name = db.Column(db.String(255), nullable=False)
    college_name = db.Column(db.String(255), nullable=False)
    phone_no = db.Column(db.String(20), unique=True, nullable=False)
    domain = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    join_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    qr_code_data = db.Column(db.Text, nullable=False)
    cert_file_path = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Certificate {self.cert_id}>'


# --- UTILITY FUNCTIONS ---

def generate_ids():
    """Generates unique Certificate ID and Student ID."""
    cert_id = f"CERT-{datetime.now().year}-{str(uuid.uuid4())[:8].upper()}"
    student_id = f"STD-{str(uuid.uuid4())[:6].upper()}"
    return cert_id, student_id


def generate_certificate_pdf(data, cert_path):
    """
    Generates the certificate as a formal PDF document using ReportLab,
    with custom borders, fonts, structured layout, and specified elements,
    including actual image files for the logo, seal, and signature.
    """
    try:
        # Create a new PDF document in landscape letter size
        c = pdfcanvas.Canvas(cert_path, pagesize=landscape(letter))
        width, height = landscape(letter)
        
        # --- 1. AESTHETIC ENHANCEMENTS (Dual Border) ---
        
        # Outer Border (Gold/Orange for formality)
        c.setStrokeColorRGB(0.8, 0.6, 0.2) # Gold
        c.setLineWidth(10)
        c.rect(20, 20, width - 40, height - 40, stroke=1, fill=0)
        
        # Inner Border (Dark Blue for official look)
        c.setStrokeColorRGB(0, 0.33, 0.66) # Dark Blue
        c.setLineWidth(3)
        c.rect(30, 30, width - 60, height - 60, stroke=1, fill=0)
        
        # --- 2. COMPANY LOGOS (1.png on left, 4.png on right) ---
        logo_x, logo_y = 60, height - 100
        logo_size = 60
        LOGO_LEFT_PATH = os.path.join('static', 'images', '1.png')
        LOGO_RIGHT_PATH = os.path.join('static', 'images', '4.png') # New logo path

        # Draw Left Logo (1.png)
        c.drawImage(LOGO_LEFT_PATH, logo_x, logo_y, width=logo_size, height=logo_size)

        # Draw Right Logo (4.png) - positioned parallel to the first logo
        # Calculate x for right logo: width - (left logo's x-offset) - (logo size)
        right_logo_x = width - logo_x - logo_size 
        c.drawImage(LOGO_RIGHT_PATH, right_logo_x, logo_y, width=logo_size, height=logo_size)


        # --- 3. TITLE AND HEADER ---
        
        # Main Title (Moved from height - 105 to height - 130)
        c.setFont('Times-Bold', 40) 
        c.setFillColor(colors.darkblue)
        c.drawCentredString(width / 2, height - 130, "CERTIFICATE OF INTERNSHIP")
        
        # Subtitle (Moved from height - 155 to height - 180)
        c.setFont('Times-Italic', 20)
        c.setFillColor(colors.black)
        c.drawCentredString(width / 2, height - 180, "Proudly Presented To")

        # --- 4. STUDENT NAME (Highlight) ---
        c.setFont('Times-Bold', 48)
        c.setFillColor(colors.red)
        # Moved from height - 235 to height - 260
        c.drawCentredString(width / 2, height - 260, data['student_name'].upper())
        
        # --- 5. ACHIEVEMENT BODY (Bolding applied using <b> tags) ---
        
        # Formal Body Text - Bolding applied to dynamic details
        body_text = f"""
        This certifies that the above-named individual has successfully completed 
        a challenging and dedicated <b>{data['duration']}</b> internship 
        in the field of <b>{data['domain']}</b> at our organization.
        <br/><br/>
        The tenure of this internship commenced on <b>{data['join_date']}</b> and concluded on <b>{data['end_date']}</b>. 
        This certificate acknowledges their excellent proficiency, dedicated work, and profound contribution 
        demonstrated during their period of collaboration with <b>{data['college_name']}</b>.
        """
        
        styles = getSampleStyleSheet()
        style = styles['Normal']
        style.fontName = 'Times-Roman'
        style.fontSize = 14
        style.alignment = 1 # Center alignment
        style.leading = 22 # Line spacing
        
        p = Paragraph(body_text, style)
        
        # Text area width and drawing position
        text_area_width = width - 200
        p.wrapOn(c, text_area_width, 150)
        # Moved from height - 405 to height - 430
        p.drawOn(c, 100, height - 430) 
        
        # --- 6. QR CODE (Bottom Left - Adjusted Y position) ---
        
        QR_BASELINE_Y = 100 # MOVED DOWN (was 130)

        # QR Code Image 
        qr_img = qrcode.make(data['qr_code_data'])
        qr_size = 90
        qr_x = 60
        
        # Save QR code temporarily
        qr_filename = os.path.join(current_app.config['CERTIFICATES_FOLDER'], f"temp_qr_{data['student_id']}.png")
        qr_img.save(qr_filename)

        # Draw the QR code image onto the PDF
        c.drawImage(qr_filename, qr_x, QR_BASELINE_Y, width=qr_size, height=qr_size)
        
        # Verification Text (Below QR Code)
        c.setFont('Times-Bold', 10)
        c.drawString(qr_x, QR_BASELINE_Y - 15, "OFFICIAL VERIFICATION")
        c.setFont('Times-Roman', 9)
        c.drawString(qr_x, QR_BASELINE_Y - 28, f"Cert ID: {data['cert_id']}")
        c.drawString(qr_x, QR_BASELINE_Y - 38, f"Student ID: {data['student_id']}")
        
        # Cleanup temporary QR image file
        os.remove(qr_filename)
        
        # --- 7. SIGNATURE BLOCK & SEAL (Bottom Right) ---
        
        SIG_AREA_CENTER_Y = 100 # Reference Y for the entire block (kept constant)
        sig_x_center = width - 175
        SEAL_SIZE = 70 
        
        # Image Paths
        SEAL_PATH = os.path.join('static', 'images', '2.png')
        SIGNATURE_PATH = os.path.join('static', 'images', '3.png')
        
        # 7a. Draw Seal Image (2.png)
        seal_x = sig_x_center - 110 # Positioned to the left of the signature
        seal_y = SIG_AREA_CENTER_Y - 5 
        c.drawImage(SEAL_PATH, seal_x, seal_y, width=SEAL_SIZE, height=SEAL_SIZE, mask='auto') 
        
        # 7b. Draw Signature Image (3.png)
        sig_img_width = 150
        sig_img_height = 40
        sig_img_x = sig_x_center - (sig_img_width / 2)
        sig_img_y = SIG_AREA_CENTER_Y + 30 
        
        c.drawImage(SIGNATURE_PATH, sig_img_x, sig_img_y, width=sig_img_width, height=sig_img_height, mask='auto')
        
        # Authorized Signatory Name/Title 
        c.setFont('Times-Bold', 14)
        c.drawCentredString(sig_x_center, SIG_AREA_CENTER_Y - 10, "Mr. Tupakula Ganesh Reddy") # Placeholder Name
        c.setFont('Times-Roman', 10)
        c.drawCentredString(sig_x_center, SIG_AREA_CENTER_Y - 25, "Cheif Executive Officer")
        c.setFont('Times-Roman', 10)
        c.drawCentredString(sig_x_center, SIG_AREA_CENTER_Y - 35, "Valise technologies")
        
        # --- 8. ISSUANCE DATE (Bottom Center - Adjusted Y position) ---
        
        DATE_BASELINE_Y = 80 # MOVED UP (was 60) 

        c.setFont('Times-Bold', 12)
        c.drawCentredString(width / 2, DATE_BASELINE_Y, "Date of Issuance:")
        c.setFont('Times-Roman', 12)
        c.drawCentredString(width / 2, DATE_BASELINE_Y - 15, datetime.now().strftime("%B %d, %Y")) 

        # Save the PDF
        c.showPage()
        c.save()
        return True

    except Exception as e:
        # Added more informative print statement for debugging
        print(f"Error generating certificate PDF: {e}") 
        return False


# --- ROUTES ---

@app.route('/')
def index():
    """Default route redirects to user verification."""
    return redirect(url_for('user_verify'))

# --- ADMIN ROUTES ---

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == Config.ADMIN_USERNAME and password == Config.ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Logged in successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials. Try again.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/dashboard', methods=['GET'])
def admin_dashboard():
    if not session.get('admin_logged_in'):
        flash('Please log in to access the dashboard.', 'warning')
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

@app.route('/admin/generate', methods=['POST'])
def generate_certificate():
    if not session.get('admin_logged_in'):
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('admin_login'))

    try:
        data = request.form
        
        # Input Validation (Simple check, improve this in production)
        if not all([data.get(field) for field in ['student_name', 'college_name', 'phone_no', 'domain', 'duration', 'join_date', 'end_date']]):
            flash('All fields are required!', 'danger')
            return redirect(url_for('admin_dashboard'))

        # Check for unique constraints before generating (phone_no, student_id, cert_id)
        if Certificate.query.filter_by(phone_no=data['phone_no']).first():
            flash('Error: Phone number already exists in the database.', 'danger')
            return redirect(url_for('admin_dashboard'))
        
        # 1. Generate IDs
        cert_id, student_id = generate_ids()
        
        # 2. Define File Paths and QR Data
        # CHANGED: Filename now uses PDF extension
        filename = f"{student_id}.pdf"
        cert_path = os.path.join(app.config['CERTIFICATES_FOLDER'], filename)
        
        # Verification URL: Redirects to the verify page with the student_id as the query parameter
        verification_url = url_for('user_verify', query=student_id, _external=True)

        # 3. Prepare Data for Certificate Generation
        cert_data = {
            'cert_id': cert_id,
            'student_id': student_id,
            'student_name': data['student_name'],
            'college_name': data['college_name'],
            'phone_no': data['phone_no'],
            'domain': data['domain'],
            'duration': data['duration'],
            'join_date': data['join_date'],
            'end_date': data['end_date'],
            'qr_code_data': verification_url
        }

        # 4. Generate Certificate PDF (Function updated)
        if not generate_certificate_pdf(cert_data, cert_path):
            flash('Error generating certificate PDF. Check ReportLab and PIL configuration.', 'danger')
            return redirect(url_for('admin_dashboard'))

        # 5. Save to Database
        new_cert = Certificate(
            cert_id=cert_id,
            student_id=student_id,
            student_name=cert_data['student_name'],
            college_name=cert_data['college_name'],
            phone_no=cert_data['phone_no'],
            domain=cert_data['domain'],
            duration=cert_data['duration'],
            join_date=datetime.strptime(cert_data['join_date'], '%Y-%m-%d').date(),
            end_date=datetime.strptime(cert_data['end_date'], '%Y-%m-%d').date(),
            qr_code_data=cert_data['qr_code_data'],
            cert_file_path=cert_path
        )
        db.session.add(new_cert)
        db.session.commit()

        flash(f'Certificate generated successfully for {data["student_name"]} as PDF. Cert ID: {cert_id}', 'success')
        return redirect(url_for('admin_dashboard'))

    except Exception as e:
        db.session.rollback()
        flash(f'An unexpected error occurred: {e}', 'danger')
        return redirect(url_for('admin_dashboard'))

# --- USER ROUTES ---

@app.route('/verify', methods=['GET', 'POST'])
def user_verify():
    cert = None
    query = request.args.get('query') or request.form.get('query')

    if query:
        query = query.strip()
        # Search by Student ID, Certificate ID, or Phone No
        cert = Certificate.query.filter(
            (Certificate.student_id == query) | 
            (Certificate.cert_id == query) | 
            (Certificate.phone_no == query)
        ).first()

    if request.method == 'POST' and not cert and query:
        flash(f'Certificate not found for query: "{query}". Please check the ID or Phone Number.', 'danger')

    # Pass the certificate object to the template
    return render_template('user_verify.html', cert=cert, initial_query=query)

@app.route('/download/<student_id>')
def download_certificate(student_id):
    cert = Certificate.query.filter_by(student_id=student_id).first()
    if not cert:
        flash("Certificate not found or invalid link.", 'danger')
        return redirect(url_for('user_verify'))

    # The file is stored in 'static/certificates'
    filename = os.path.basename(cert.cert_file_path)

    # Flask will automatically handle the MIME type for PDF files.
    return send_from_directory(app.config['CERTIFICATES_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    with app.app_context():
        # Creates tables defined in the models if they don't exist
        db.create_all() 
    app.run(debug=True)
