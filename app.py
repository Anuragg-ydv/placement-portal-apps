from flask import Flask, redirect, url_for
from flask_login import LoginManager
from models import db

login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id):
    from models import Admin, Student, Company
    if user_id.startswith('admin-'):
        return Admin.query.get(int(user_id.split('-')[1]))
    elif user_id.startswith('student-'):
        return Student.query.get(int(user_id.split('-')[1]))
    elif user_id.startswith('company-'):
        return Company.query.get(int(user_id.split('-')[1]))
    return None


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'placementportal2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    from routes.auth    import auth_bp
    from routes.admin   import admin_bp
    from routes.company import company_bp
    from routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp,   url_prefix='/admin')
    app.register_blueprint(company_bp, url_prefix='/company')
    app.register_blueprint(student_bp, url_prefix='/student')
    
    @app.route('/')
    def index():
        return redirect(url_for('auth.home'))

    with app.app_context():
        db.create_all()
        _create_admin()

    return app
    with app.app_context():
        db.create_all()
        _create_admin()

    return app


def _create_admin():
    from models import Admin
    from werkzeug.security import generate_password_hash
    if not Admin.query.first():
        db.session.add(Admin(
            username='admin',
            password=generate_password_hash('admin123')
        ))
        db.session.commit()
        print('✅ Admin created: username=admin  password=admin123')


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)