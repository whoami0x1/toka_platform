from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SubmitField, PasswordField
from wtforms.validators import Length, Email, EqualTo, ValidationError, DataRequired
from extensions import db

class RegistrationForm(FlaskForm):
    email = StringField('Email Address', validators=[DataRequired(), Email()])
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)], render_kw={"placeholder": "Username"})
    password = PasswordField('Password', validators=[DataRequired(), Length(min=4)], render_kw={"placeholder": "Password"})
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')], render_kw={"placeholder": "Confirm Password"})
    submit = SubmitField('Create Account')

class LoginForm(FlaskForm):
    login = StringField('Email Address or Username', validators=[DataRequired(), Length(max=120)], render_kw={"placeholder": "Email Address or Username"})
    password = PasswordField('Password', validators=[DataRequired()], render_kw={"placeholder": "Password"})
    submit = SubmitField('Login')

class ForgotPasswordForm(FlaskForm):
    email = StringField('Email Address', validators=[DataRequired(), Email()], render_kw={"placeholder": "Email Address"})
    old_password = PasswordField('Old Password', validators=[DataRequired()], render_kw={"placeholder": "Old Password"})
    new_password = PasswordField('New Password', validators=[DataRequired()], render_kw={"placeholder": "New Password"})
    submit = SubmitField('Reset Password')



