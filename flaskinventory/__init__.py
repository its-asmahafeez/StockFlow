import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy


# Initialize Flask Application
app = Flask(__name__)


# Application Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

if not app.config['SECRET_KEY']:
    raise RuntimeError(
        "SECRET_KEY environment variable is not set. "
        "Please configure your SECRET_KEY before running the application."
    )


# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# Initialize SQLAlchemy
db = SQLAlchemy(app)


# Import Application Routes
from flaskinventory import routes


# Create Database Tables
with app.app_context():
    db.create_all()