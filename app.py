import os
from flask import Flask, render_template, jsonify, request, session, redirect, url_for, flash, abort
from datetime import date, datetime, timezone
from dotenv import load_dotenv
load_dotenv()
import stripe
from forms import RegistrationForm, LoginForm
from forms_plans import WorkoutForm, EatingPlanForm, MealForm, DAYS
from extensions import db, bcrypt
from models import User, Workouts, Meal, Eating_plans, Article, Subscription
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
stripe.api_key = os.environ.get("STRIPE_SECRET_KEY")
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

@app.route('/plans', methods=['GET', 'POST'])
@login_required
def plans():
    if not current_user.is_paid:
        return redirect(url_for('upgrade'))

    user_id = current_user.user_id
    workout_form = WorkoutForm(prefix='workout')
    plan_form = EatingPlanForm(prefix='plan')
    meal_form = MealForm(prefix='meal')

    if workout_form.submit.data and workout_form.validate_on_submit():
        db.session.add(Workouts(
            workout_name=workout_form.workout_name.data,
            duration=workout_form.duration.data,
            equipment=workout_form.equipment.data,
            day_of_week=workout_form.day_of_week.data,
            start_time=workout_form.start_time.data,
            user_id=user_id,
        ))
        db.session.commit()
        flash('Workout added.', 'success')
        return redirect(url_for('plans'))

    if plan_form.submit.data and plan_form.validate_on_submit():
        db.session.add(Eating_plans(
            plan_name=plan_form.plan_name.data,
            total_calories=plan_form.total_calories.data,
            macros=plan_form.macros.data,
            user_id=user_id,
        ))
        db.session.commit()
        flash('Eating plan added. Your calorie goal is updated.', 'success')
        return redirect(url_for('plans'))

    if meal_form.submit.data and meal_form.validate_on_submit():
        db.session.add(Meal(
            meal_name=meal_form.meal_name.data,
            calories=meal_form.calories.data,
            protein=meal_form.protein.data,
            fat=meal_form.fat.data,
            carbs=meal_form.carbs.data,
            eaten_on=date.today(),
            user_id=user_id,
        ))
        db.session.commit()
        flash('Meal logged.', 'success')
        return redirect(url_for('plans'))

    workouts = (
        Workouts.query.filter_by(user_id=user_id)
        .order_by(Workouts.day_of_week, Workouts.start_time)
        .all()
    )
    eating_plans = (
        Eating_plans.query.filter_by(user_id=user_id)
        .order_by(Eating_plans.eating_plans_id.desc())
        .all()
    )
    meals = (
        Meal.query.filter_by(user_id=user_id, eaten_on=date.today())
        .order_by(Meal.meal_id.desc())
        .all()
    )
    return render_template(
        'plans.html',
        title='My plans',
        workout_form=workout_form,
        plan_form=plan_form,
        meal_form=meal_form,
        workouts=workouts,
        eating_plans=eating_plans,
        meals=meals,
        days=dict(DAYS),
    )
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

def save_subscription(sub, user):
    period_end = sub.get('current_period_end') or sub['items']['data'][0]['current_period_end']
    row = Subscription.query.filter_by(stripe_subscription_id=sub['id']).first()
    if row is None:
        row = Subscription(user_id=user.user_id, stripe_subscription_id=sub['id'])
        db.session.add(row)
    row.subscription_status = sub['status'] in ('active', 'trialing')
    row.end_date = datetime.fromtimestamp(period_end, tz=timezone.utc).replace(tzinfo=None)
    db.session.commit()


@app.route('/create-checkout-session', methods=['POST'])
@login_required
def create_checkout_session():
    if current_user.is_paid:
        return redirect(url_for('home'))
    if not current_user.stripe_customer_id:
        customer = stripe.Customer.create(
            email=current_user.email,
            metadata={'user_id': str(current_user.user_id)},
        )
        current_user.stripe_customer_id = customer.id
        db.session.commit()
    checkout = stripe.checkout.Session.create(
        mode='subscription',
        customer=current_user.stripe_customer_id,
        client_reference_id=str(current_user.user_id),
        line_items=[{'price': os.environ.get('STRIPE_PRICE_ID'), 'quantity': 1}],
        success_url=url_for('upgrade_success', _external=True) + '?session_id={CHECKOUT_SESSION_ID}',
        cancel_url=url_for('upgrade', _external=True),
    )
    return redirect(checkout.url, code=303)


@app.route('/upgrade/success')
@login_required
def upgrade_success():
    session_id = request.args.get('session_id')
    if session_id and not current_user.is_paid:
        try:
            checkout = stripe.checkout.Session.retrieve(session_id, expand=['subscription']).to_dict()
            if (
                checkout.get('client_reference_id') == str(current_user.user_id)
                and checkout.get('payment_status') in ('paid', 'no_payment_required')
                and checkout.get('subscription')
            ):
                save_subscription(checkout['subscription'], current_user)
        except stripe.StripeError:
            pass
    return render_template('upgrade_success.html', title='Upgrade', paid=current_user.is_paid)


@app.route('/stripe-webhook', methods=['POST'])
def stripe_webhook():
    try:
        event = stripe.Webhook.construct_event(
            request.get_data(),
            request.headers.get('Stripe-Signature'),
            os.environ.get('STRIPE_WEBHOOK_SECRET'),
        ).to_dict()
    except (ValueError, stripe.SignatureVerificationError):
        return '', 400

    kind = event['type']
    obj = event['data']['object']

    if kind == 'checkout.session.completed' and obj.get('mode') == 'subscription':
        user = db.session.get(User, int(obj['client_reference_id']))
        if user:
            save_subscription(stripe.Subscription.retrieve(obj['subscription']).to_dict(), user)
    elif kind in ('customer.subscription.updated', 'customer.subscription.deleted'):
        user = User.query.filter_by(stripe_customer_id=obj['customer']).first()
        if user:
            save_subscription(obj, user)
    return '', 200


@app.route('/billing-portal', methods=['POST'])
@login_required
def billing_portal():
    if not current_user.stripe_customer_id:
        return redirect(url_for('upgrade'))
    portal = stripe.billing_portal.Session.create(
        customer=current_user.stripe_customer_id,
        return_url=url_for('account', _external=True),
    )
    return redirect(portal.url, code=303)

if __name__ == '__main__':
    app.run(debug=True, port=5001)