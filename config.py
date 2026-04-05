import os

class Config:
    SECRET_KEY = 'placementportal2026'  # Secret key flask session aur cookies ko encryt karne ke liye 
    SQLALCHEMY_DATABASE_URI = 'sqlite:///placement.db'  #ye batata hai ki database kaha store hoga aur uska type kya hoga
    SQLALCHEMY_TRACK_MODIFICATIONS = False  #False rakha kyunki yeh unnecessary memory use karta hai aur SQLAlchemy khud warning deta hai ise False rakhne ki. Performance better rehti hai.
    UPLOAD_FOLDER = 'static/uploads'  