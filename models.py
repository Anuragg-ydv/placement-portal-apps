from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class Admin(UserMixin, db.Model):
    __tablename__ = 'admin'
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role     = db.Column(db.String(10), default='admin')
    def get_id(self): return f"admin-{self.id}"


class Student(UserMixin, db.Model):
    __tablename__ = 'student'
    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(100), nullable=False)
    email        = db.Column(db.String(100), unique=True, nullable=False)
    password     = db.Column(db.String(200), nullable=False)
    phone        = db.Column(db.String(15))
    department   = db.Column(db.String(100))
    cgpa         = db.Column(db.Float, default=0.0)
    resume       = db.Column(db.String(200))
    is_active    = db.Column(db.Boolean, default=True)
    role         = db.Column(db.String(10), default='student')
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    applications = db.relationship('Application', backref='student', lazy=True)
    def get_id(self): return f"student-{self.id}"


class Company(UserMixin, db.Model):
    __tablename__ = 'company'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(150), nullable=False)
    email           = db.Column(db.String(100), unique=True, nullable=False)
    password        = db.Column(db.String(200), nullable=False)
    hr_contact      = db.Column(db.String(100))
    website         = db.Column(db.String(200))
    description     = db.Column(db.Text)
    approval_status = db.Column(db.String(20), default='pending')
    is_active       = db.Column(db.Boolean, default=True)
    role            = db.Column(db.String(10), default='company')
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    drives          = db.relationship('PlacementDrive', backref='company', lazy=True)
    def get_id(self): return f"company-{self.id}"


class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    id              = db.Column(db.Integer, primary_key=True)
    company_id      = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    job_title       = db.Column(db.String(150), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    eligibility     = db.Column(db.Text)
    salary          = db.Column(db.String(50))
    location        = db.Column(db.String(100))
    deadline        = db.Column(db.DateTime, nullable=False)
    status          = db.Column(db.String(20), default='pending')
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    applications    = db.relationship('Application', backref='drive', lazy=True)


class Application(db.Model):
    __tablename__ = 'application'
    id         = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id   = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    status     = db.Column(db.String(20), default='applied')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )