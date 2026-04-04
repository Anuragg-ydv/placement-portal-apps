from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime

company_bp = Blueprint('company', __name__)


def company_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'company':
            flash('Company access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────
@company_bp.route('/dashboard')
@login_required
@company_required
def dashboard():
    from models import PlacementDrive, Application
    drives = PlacementDrive.query.filter_by(company_id=current_user.id).all()
    drive_data = []
    for drive in drives: # loops es liye lagaya kuki har drive ke sath uske applicants ka count chahiye tha.
        count = Application.query.filter_by(drive_id=drive.id).count()
        drive_data.append({'drive': drive, 'applicant_count': count})
    return render_template('company/dashboard.html', drive_data=drive_data)


# ─────────────────────────────────────────
# CREATE DRIVE
# ─────────────────────────────────────────
@company_bp.route('/drive/create', methods=['GET', 'POST'])
@login_required
@company_required
def create_drive():
    from models import PlacementDrive, db

    if current_user.approval_status != 'approved':
        flash('You must be approved by admin before creating drives.', 'danger')
        return redirect(url_for('company.dashboard'))

    if request.method == 'POST':
        deadline_str = request.form.get('deadline')
        try:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
        except ValueError:
            flash('Invalid deadline date.', 'danger')
            return redirect(url_for('company.create_drive'))

        drive = PlacementDrive(
            company_id      = current_user.id,
            job_title       = request.form.get('job_title'),
            job_description = request.form.get('job_description'),
            eligibility     = request.form.get('eligibility'),
            salary          = request.form.get('salary'),
            location        = request.form.get('location'),
            deadline        = deadline,
        )
        db.session.add(drive)
        db.session.commit()
        flash('Drive created! Waiting for admin approval.', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('company/create_drive.html')


# ─────────────────────────────────────────
# EDIT DRIVE
# ─────────────────────────────────────────
@company_bp.route('/drive/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@company_required
def edit_drive(id):
    from models import PlacementDrive, db
    drive = PlacementDrive.query.get_or_404(id)

    if drive.company_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))

    if request.method == 'POST':
        drive.job_title       = request.form.get('job_title')
        drive.job_description = request.form.get('job_description')
        drive.eligibility     = request.form.get('eligibility')
        drive.salary          = request.form.get('salary')
        drive.location        = request.form.get('location')
        deadline_str          = request.form.get('deadline')
        try:
            drive.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
        except ValueError:
            flash('Invalid deadline date.', 'danger')
            return redirect(url_for('company.edit_drive', id=id))
        drive.status = 'pending'
        db.session.commit()
        flash('Drive updated! Waiting for admin approval.', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('company/create_drive.html', drive=drive)


# ─────────────────────────────────────────
# DELETE DRIVE
# ─────────────────────────────────────────
@company_bp.route('/drive/<int:id>/delete')
@login_required
@company_required
def delete_drive(id):
    from models import PlacementDrive, db
    drive = PlacementDrive.query.get_or_404(id)
    if drive.company_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))
    db.session.delete(drive)
    db.session.commit()
    flash('Drive deleted.', 'warning')
    return redirect(url_for('company.dashboard'))


# ─────────────────────────────────────────
# CLOSE DRIVE
# ─────────────────────────────────────────
@company_bp.route('/drive/<int:id>/close')
@login_required
@company_required
def close_drive(id):
    from models import PlacementDrive, db
    drive = PlacementDrive.query.get_or_404(id)
    if drive.company_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))
    drive.status = 'closed'
    db.session.commit()
    flash('Drive closed.', 'secondary')
    return redirect(url_for('company.dashboard'))


# ─────────────────────────────────────────
# VIEW APPLICANTS
# ─────────────────────────────────────────
@company_bp.route('/drive/<int:id>/applicants')
@login_required
@company_required
def applicants(id):
    from models import PlacementDrive, Application
    drive = PlacementDrive.query.get_or_404(id)
    if drive.company_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))
    apps = Application.query.filter_by(drive_id=id).all()
    return render_template('company/applicants.html', drive=drive, applications=apps)


# ─────────────────────────────────────────
# UPDATE APPLICATION STATUS
# ─────────────────────────────────────────
@company_bp.route('/application/<int:id>/update', methods=['POST'])
@login_required
@company_required
def update_status(id):
    from models import Application, db
    app = Application.query.get_or_404(id)
    new_status = request.form.get('status')
    if new_status in ['shortlisted', 'selected', 'rejected', 'applied']:
        app.status = new_status
        db.session.commit()
        flash('Application status updated.', 'success')
    return redirect(url_for('company.applicants', id=app.drive_id))