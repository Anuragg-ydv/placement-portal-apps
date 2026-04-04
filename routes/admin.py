from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

admin_bp = Blueprint('admin', __name__)

# @admin required decorator - sirf admin hi access kar sakta hai 
def admin_required(f):
    from functools import wraps
    @wraps(f)   # wraps = orginal function ki properties (jaise name, docstring) ko preserve karta hai
    def decorated(*args, **kwargs): # args or kwargs = jo bhi arguments original function ko chahiye hote hain, unko yahan se pass karna hai 
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────
@admin_bp.route('/dashboard')
@login_required  # pehle check — login hai?
@admin_required  #  phir check — admin hai?                                                    
def dashboard():
    from models import Student, Company, PlacementDrive, Application
    total_students  = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    total_apps = Application.query.count()

    pending_companies = Company.query.filter_by(approval_status='pending').all()
    pending_drives    = PlacementDrive.query.filter_by(status='pending').all()

    return render_template('admin/dashboard.html',
        total_students  = total_students,
        total_companies = total_companies,
        total_drives    = total_drives,
        total_apps      = total_apps,
        pending_companies = pending_companies,
        pending_drives    = pending_drives,
    )


# ─────────────────────────────────────────
# APPROVE / REJECT COMPANY
# ─────────────────────────────────────────
@admin_bp.route('/company/<int:id>/approve')
@login_required
@admin_required
def approve_company(id):
    from models import Company
    from models import db
    company = Company.query.get_or_404(id)
    company.approval_status = 'approved'
    db.session.commit()
    flash(f'{company.name} approved!', 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:id>/reject')
@login_required
@admin_required
def reject_company(id):
    from models import Company, db
    company = Company.query.get_or_404(id)
    company.approval_status = 'rejected'
    db.session.commit()
    flash(f'{company.name} rejected.', 'warning')
    return redirect(url_for('admin.companies'))

# blacklist karne ka matlab hai ki company ko access nahi milega, activate karne ka matlab hai ki access wapas mil jayega. is_active = False means blacklisted
@admin_bp.route('/company/<int:id>/blacklist')
@login_required
@admin_required
def blacklist_company(id):
    from models import Company, db
    company = Company.query.get_or_404(id)
    company.is_active = not company.is_active # toggle karo, agar pehle active tha toh blacklist ho jayega, agar pehle blacklisted tha toh active ho jayega 
    db.session.commit()
    status = 'blacklisted' if not company.is_active else 'activated'
    flash(f'{company.name} {status}.', 'warning')
    return redirect(url_for('admin.companies'))


# ─────────────────────────────────────────
# APPROVE / REJECT DRIVE
# ─────────────────────────────────────────
@admin_bp.route('/drive/<int:id>/approve')
@login_required
@admin_required
def approve_drive(id):
    from models import PlacementDrive, db
    drive = PlacementDrive.query.get_or_404(id)
    drive.status = 'approved'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" approved!', 'success')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drive/<int:id>/reject')
@login_required
@admin_required
def reject_drive(id):
    from models import PlacementDrive, db
    drive = PlacementDrive.query.get_or_404(id)
    drive.status = 'rejected'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" rejected.', 'warning')
    return redirect(url_for('admin.drives'))


# ─────────────────────────────────────────
# ALL STUDENTS
# ─────────────────────────────────────────
@admin_bp.route('/students')
@login_required
@admin_required
def students():
    from models import Student
    search = request.args.get('search', '') # search query ko URL se get karo, agar nahi hai toh empty string lo 
    if search:
        all_students = Student.query.filter(
            Student.name.ilike(f'%{search}%') |
            Student.email.ilike(f'%{search}%')
        ).all()
    else:
        all_students = Student.query.all()
    return render_template('admin/students.html',
                           students=all_students, search=search)


@admin_bp.route('/student/<int:id>/blacklist')
@login_required
@admin_required
def blacklist_student(id):
    from models import Student, db
    student = Student.query.get_or_404(id)
    student.is_active = not student.is_active
    db.session.commit()
    status = 'blacklisted' if not student.is_active else 'activated'
    flash(f'{student.name} {status}.', 'warning')
    return redirect(url_for('admin.students'))


@admin_bp.route('/student/<int:id>/delete')
@login_required
@admin_required
def delete_student(id):
    from models import Student, db
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted.', 'danger')
    return redirect(url_for('admin.students'))


# ─────────────────────────────────────────
# ALL COMPANIES
# ─────────────────────────────────────────
@admin_bp.route('/companies')
@login_required
@admin_required
def companies():
    from models import Company
    search = request.args.get('search', '')
    if search:
        all_companies = Company.query.filter(
            Company.name.ilike(f'%{search}%') |
            Company.email.ilike(f'%{search}%')
        ).all()
    else:
        all_companies = Company.query.all()
    return render_template('admin/companies.html',
                           companies=all_companies, search=search)


# ─────────────────────────────────────────
# ALL DRIVES
# ─────────────────────────────────────────
@admin_bp.route('/drives')
@login_required
@admin_required
def drives():
    from models import PlacementDrive
    all_drives = PlacementDrive.query.all()
    return render_template('admin/drives.html', drives=all_drives)


# ─────────────────────────────────────────
# ALL APPLICATIONS
# ─────────────────────────────────────────
@admin_bp.route('/applications')
@login_required
@admin_required
def applications():
    from models import Application
    all_apps = Application.query.all()
    return render_template('admin/applications.html', applications=all_apps)