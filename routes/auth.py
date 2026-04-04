from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required

auth_bp = Blueprint('auth', __name__)   #bp = Ek group of routes jo alag file me hote hai

@auth_bp.route('/home')  # routes = url aur function ka connection
def home():
    return render_template('home.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    from models import db, Admin, Student, Company   #Imports andar kyun kiye? Kyunki circular import se bachne ke liye.
    from flask_login import current_user

    # Already logged in hai toh dashboard pe bhejo
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
     
    if request.method == 'POST':
        role = request.form.get('role')   # HTML form ka name = role wala field ka value lao
        username = request.form.get('username').strip()   # strip = space hatao agr galti se space aa gya hai toh
        password = request.form.get('password')
        user = None
        
        #Db me dhundho jaha pehla username match kre pehla result lo
        if role == 'admin':
            user = Admin.query.filter_by(username=username).first()

        elif role == 'student':
            user = Student.query.filter_by(email=username).first()
            if user is None:
                flash('No student found with this email.', 'danger')
                return redirect(url_for('auth.login'))
            if not user.is_active:
                flash('Account blacklisted. Contact admin.', 'danger')
                return redirect(url_for('auth.login'))

        elif role == 'company':
            user = Company.query.filter_by(email=username).first()
            if user is None:
                flash('No company found with this email.', 'danger')
                return redirect(url_for('auth.login'))
            if user.approval_status == 'pending':
                flash('Pending admin approval.', 'warning')
                return redirect(url_for('auth.login'))
            if user.approval_status == 'rejected':
                flash('Registration rejected by admin.', 'danger')
                return redirect(url_for('auth.login'))
            if not user.is_active:
                flash('Account blacklisted.', 'danger')
                return redirect(url_for('auth.login'))

        else:
            flash('Please select a role.', 'danger')
            return redirect(url_for('auth.login'))

        # Password check
        if user and check_password_hash(user.password, password):
            login_user(user)  # Flask-Login ko bata do "yeh user login ho gaya" — session mein store ho jaata hai.
            flash(f'Welcome, {username}!', 'success')
            if role == 'admin':   return redirect(url_for('admin.dashboard'))
            if role == 'company': return redirect(url_for('company.dashboard'))
            if role == 'student': return redirect(url_for('student.dashboard'))
        else:
            flash('Wrong password. Try again.', 'danger')

    return render_template('auth/login.html')

#Registration raute, get method pr form dikhana hai ,post method pr form se data lena hai aur db me save krna hai 
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    from models import db, Student, Company

    if request.method == 'POST':
        role     = request.form.get('role')
        email    = request.form.get('email')
        password = request.form.get('password')
        confirm  = request.form.get('confirm_password')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.register'))

        if role == 'student':
            if Student.query.filter_by(email=email).first():
                flash('Email already registered.', 'danger')
                return redirect(url_for('auth.register'))
            db.session.add(Student(
                name       = request.form.get('name'),
                email      = email,
                password   = generate_password_hash(password),
                phone      = request.form.get('phone'),
                department = request.form.get('department'),
                cgpa       = float(request.form.get('cgpa') or 0),
            ))
            db.session.commit()  
            flash('Registered successfully! You can now login.', 'success')
            return redirect(url_for('auth.login'))

        elif role == 'company':
            if Company.query.filter_by(email=email).first():
                flash('Email already registered.', 'danger')
                return redirect(url_for('auth.register'))
            db.session.add(Company(
                name       = request.form.get('name'),
                email      = email,
                password   = generate_password_hash(password),
                hr_contact = request.form.get('hr_contact'),
                website    = request.form.get('website'),
            ))
            db.session.commit()   # commit krne pr record DB me save ho jata hai
            flash('Registered! Wait for admin approval.', 'warning')
            return redirect(url_for('auth.login'))

        else:
            flash('Invalid role selected.', 'danger')

    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required    # ye ek decorator hai , agar koi bina login ke logout krta hai to usko seddha login page pr bhej deta hai
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('auth.login'))