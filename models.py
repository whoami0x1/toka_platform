from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    stripe_customer_id = db.Column(db.String(255), unique=True)

class Workouts(db.Model):
    workout_id = db.Column(db.Integer, primary_key=True)
    workout_name = db.Column(db.String(255), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    equipment = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)

class Eating_plans(db.Model):
    eating_plans_id = db.Column(db.Integer, primary_key=True)
    plan_name = db.Column(db.String(255), nullable=False)
    total_calories = db.Column(db.Integer)
    macros = db.Column(db.Numeric(12, 2))
    equipment = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)


