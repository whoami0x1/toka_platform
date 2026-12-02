import os
from flask import Flask, render_template, jsonify, request, session
from datetime import date
from forms import RegistrationForm, LoginForm
from extensions import db, bcrypt
app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db.init_app(app)
bcrypt.init_app(app)
@app.route('/')
@app.route('/home')
def home():

    return render_template('home.html', title='Home')
@app.route('/sign-up', methods=['GET', 'POST'])
def signup():
    form = RegistrationForm()
    return render_template('sign-up.html', title='Sign Up', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    return render_template('login.html', title='Login', form=form)

@app.route('/reset', methods=['POST', 'GET'])
def reset():
    return render_template('reset.html', title='Reset')

if __name__ == '__main__':
    app.run(debug=True, port=5001)

