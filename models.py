from extensions import db
from flask_login import UserMixin
from extensions import login_manager


class User(db.Model, UserMixin):
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    stripe_customer_id = db.Column(db.String(255), unique=True)

    def get_id(self):
        return str(self.user_id)

    def __repr__(self):
        return f"User(id={self.user_id}, username='{self.username}', email='{self.email}')"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

class Workouts(db.Model):
    workout_id = db.Column(db.Integer, primary_key=True)
    workout_name = db.Column(db.String(255), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    equipment = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)

    def __repr__(self):
        return (
            f"Workouts(id={self.workout_id}, name='{self.workout_name}', "
            f"duration={self.duration}, equipment='{self.equipment}', user_id={self.user_id})"
        )


class Eating_plans(db.Model):
    eating_plans_id = db.Column(db.Integer, primary_key=True)
    plan_name = db.Column(db.String(255), nullable=False)
    total_calories = db.Column(db.Integer)
    macros = db.Column(db.Numeric(12, 2))
    equipment = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)

    def __repr__(self):
        return (
            f"Eating_plans(id={self.eating_plans_id}, name='{self.plan_name}', "
            f"calories={self.total_calories}, macros={self.macros}, "
            f"equipment='{self.equipment}', user_id={self.user_id})"
        )


class Article(db.Model):
    article_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    start_date = db.Column(db.DateTime, server_default=db.func.now())
    date_published = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    def __repr__(self):
        return (
            f"Article(id={self.article_id}, title='{self.title}', "
            f"start_date='{self.start_date}', date_published='{self.date_published}')"
        )


class Subscription(db.Model):
    subscription_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.article_id'), nullable=False)
    stripe_subscription_id = db.Column(db.String(255), nullable=False, unique=True)
    start_date = db.Column(db.DateTime, server_default=db.func.now())
    end_date = db.Column(db.DateTime)
    subscription_status = db.Column(db.Boolean, nullable=False, default=False)

    def __repr__(self):
        return (
            f"Subscription(id={self.subscription_id}, user_id={self.user_id}, "
            f"article_id={self.article_id}, start_date='{self.start_date}', "
            f"end_date='{self.end_date}', active={self.subscription_status})"
        )


class Comment(db.Model):
    comment_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.article_id'), nullable=False)
    comment_text = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    def __repr__(self):
        return (
            f"Comment(id={self.comment_id}, user_id={self.user_id}, "
            f"article_id={self.article_id}, created_at='{self.created_at}')"
        )


class Upvote(db.Model):
    upvote_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.article_id'), nullable=False)

    __table_args__ = (db.UniqueConstraint('user_id', 'article_id'),)

    def __repr__(self):
        return f"Upvote(id={self.upvote_id}, user_id={self.user_id}, article_id={self.article_id})"