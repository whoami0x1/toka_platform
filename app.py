import os
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, flash, abort
from datetime import date
from forms import RegistrationForm, LoginForm
from extensions import db, bcrypt
from models import User, Workouts, Meal, Eating_plans, Article
from extensions import login_manager
from flask_login import login_required, current_user, login_user, logout_user
from sqlalchemy import func
import re
app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db.init_app(app)
bcrypt.init_app(app)
login_manager.init_app(app)
@app.route('/')
@app.route('/home', methods=['GET', 'POST'])
@login_required
def home():
    user_id = current_user.user_id
    today = date.today()
    is_paid = current_user.is_paid

    # Tick / untick a workout (sent by dashboard.js)
    if request.method == "POST":
        workout = Workouts.query.filter_by(
            workout_id=request.form["workout_id"], user_id=user_id
        ).first_or_404()
        workout.completed_on = today if request.form["done"] == "true" else None
        db.session.commit()
        return "", 204

    if not is_paid:
        if request.args.get("dashboard") == "json":
            abort(403)
        empty = {
            "goal": 0,
            "consumed": 0,
            "macros": {"protein": 0, "fat": 0, "carbs": 0},
            "today": today.weekday(),
            "workouts": [],
        }
        return render_template('home.html', title='Home', dashboard=empty, is_paid=False)

    # Nutrition: sum of calories eaten today, average grams per meal
    calories, protein, fat, carbs = (
        db.session.query(
            func.coalesce(func.sum(Meal.calories), 0),
            func.coalesce(func.avg(Meal.protein), 0),
            func.coalesce(func.avg(Meal.fat), 0),
            func.coalesce(func.avg(Meal.carbs), 0),
        )
        .filter(Meal.user_id == user_id, Meal.eaten_on == today)
        .one()
    )

    # Calorie goal = total_calories on the user's most recent eating plan
    plan = (
        Eating_plans.query.filter_by(user_id=user_id)
        .order_by(Eating_plans.eating_plans_id.desc())
        .first()
    )
    goal = plan.total_calories if plan and plan.total_calories else 0

    # Workouts scheduled for today (Monday = 0)
    workouts = (
        Workouts.query.filter_by(user_id=user_id, day_of_week=today.weekday())
        .order_by(Workouts.start_time)
        .all()
    )

    dashboard = {
        "goal": float(goal),
        "consumed": float(calories),
        "macros": {
            "protein": float(protein),
            "fat": float(fat),
            "carbs": float(carbs),
        },
        "today": today.weekday(),
        "workouts": [
            {
                "id": w.workout_id,
                "name": w.workout_name,
                "time": str(w.start_time)[:5] if w.start_time else "",
                "done": w.completed_on == today,
            }
            for w in workouts
        ],
    }

    # Live refresh: dashboard.js polls "/?dashboard=json"
    if request.args.get("dashboard") == "json":
        return jsonify(dashboard)
    return render_template('home.html', title='Home', dashboard=dashboard)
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

@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))
@app.route('/account', methods=['GET', 'POST'])
@login_required
def account():
    return render_template('account.html', title='Account')

@app.route('/articles')
@login_required
def articles():
    page = request.args.get('page', 1, type=int)
    pagination = Article.query.order_by(
        Article.date_published.desc(), Article.article_id.desc()
    ).paginate(page=page, per_page=9, error_out=False)
    return render_template('articles.html', title='Articles', pagination=pagination)

@app.route('/articles/<int:article_id>')
@login_required
def article(article_id):
    item = db.session.get(Article, article_id)
    if item is None:
        abort(404)
    paragraphs = [
        p.strip() for p in re.split(r"\n\s*\n", item.content) if p.strip()
    ]
    return render_template('article.html', title=item.title, article=item, paragraphs=paragraphs)

@app.route('/upgrade', methods=['GET', 'POST'])
@login_required
def upgrade():
    return render_template('upgrade.html', title='Upgrade')

if __name__ == '__main__':
    app.run(debug=True, port=5001)