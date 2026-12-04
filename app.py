import os
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, flash
from datetime import date
from forms import RegistrationForm, LoginForm
from extensions import db, bcrypt
from models import User
from extensions import login_manager
from flask_login import login_required, current_user, login_user, logout_user
app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db.init_app(app)
bcrypt.init_app(app)
login_manager.init_app(app)
@app.route('/')
@app.route('/home')
@login_required
def home():

    return render_template('home.html', title='Home')
@app.route('/sign-up', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash("Account successfully created. Please login.")
        return redirect(url_for('login'))
    return render_template('sign-up.html', title='Sign Up', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter((User.username == form.login.data) | (User.email == form.login.data)).first()

        if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=True)
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/') and not next_page.startswith('//'):
                return redirect(next_page)
            return redirect(url_for('home'))

        flash("Invalid login details")

    return render_template('login.html', title='Login', form=form)
@app.route('/reset', methods=['POST', 'GET'])
def reset():
    return render_template('reset.html', title='Reset')

if __name__ == '__main__':
    app.run(debug=True, port=5001)

