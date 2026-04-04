from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
import os
from werkzeug.utils import secure_filename

student_bp = Blueprint('student', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def student_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('Student access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────
@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    from models import PlacementDrive, Application
    approved_drives = PlacementDrive.query.filter_by(status='approved').all() # sirf approved drives hi dikhao dashboard pr
    my_applications = Application.query.filter_by(student_id=current_user.id).all() # current student ke applications ko filter karo, taki unko pata chale ki unhone kaha kaha apply kiya hai 
    applied_drive_ids = [a.drive_id for a in my_applications] # only applied drive ids
    return render_template('student/dashboard.html',
        drives  = approved_drives,
        my_applications = my_applications,
        applied_ids = applied_drive_ids,
    )


# ─────────────────────────────────────────
# APPLY FOR DRIVE
# ─────────────────────────────────────────
@student_bp.route('/apply/<int:drive_id>')
@login_required
@student_required
def apply(drive_id):
    from models import PlacementDrive, Application, db

    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.status != 'approved':
        flash('This drive is not open for applications.', 'danger')
        return redirect(url_for('student.dashboard'))

    # Check duplicate application
    existing = Application.query.filter_by(
        student_id=current_user.id,
        drive_id=drive_id
    ).first() 

    if existing:
        flash('You have already applied for this drive.', 'warning')
        return redirect(url_for('student.dashboard'))

    application = Application(
        student_id = current_user.id,
        drive_id   = drive_id,
    )
    db.session.add(application)
    db.session.commit()
    flash(f'Successfully applied for {drive.job_title}!', 'success')
    return redirect(url_for('student.dashboard'))


# ─────────────────────────────────────────
# VIEW APPLICATION HISTORY
# ─────────────────────────────────────────
@student_bp.route('/history')
@login_required
@student_required
def history():
    from models import Application
    my_applications = Application.query.filter_by(
        student_id=current_user.id
    ).order_by(Application.applied_at.desc()).all()
    return render_template('student/history.html', applications=my_applications)


# ─────────────────────────────────────────
# EDIT PROFILE
# ─────────────────────────────────────────
@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@student_required
def profile():
    from models import Student, db

    if request.method == 'POST':
        current_user.name = request.form.get('name')
        current_user.phone = request.form.get('phone')
        current_user.department = request.form.get('department')
        current_user.cgpa = float(request.form.get('cgpa') or 0)

        # Resume upload
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(f"resume_{current_user.id}_{file.filename}")
                upload_folder = os.path.join('static', 'uploads') # resume uploads ke liye ek folder banao static ke andar 
                os.makedirs(upload_folder, exist_ok=True) # folder nahi hai toh bana do 
                file.save(os.path.join(upload_folder, filename))
                current_user.resume = filename

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student.profile'))

    return render_template('student/profile.html')