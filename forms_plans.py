from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DecimalField, SelectField, TimeField, SubmitField
from wtforms.validators import DataRequired, InputRequired, NumberRange, Length, Optional

DAYS = [
    (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'), (3, 'Thursday'),
    (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday'),
]


class WorkoutForm(FlaskForm):
    workout_name = StringField('Workout name', validators=[DataRequired(), Length(max=255)])
    duration = IntegerField('Duration (minutes)', validators=[InputRequired(), NumberRange(min=1, max=600)])
    equipment = StringField('Equipment', validators=[DataRequired(), Length(max=255)])
    day_of_week = SelectField('Day', choices=DAYS, coerce=int)
    start_time = TimeField('Start time', validators=[DataRequired()])
    submit = SubmitField('Add workout')


class EatingPlanForm(FlaskForm):
    plan_name = StringField('Plan name', validators=[DataRequired(), Length(max=255)])
    total_calories = IntegerField('Daily calorie goal', validators=[InputRequired(), NumberRange(min=500, max=10000)])
    macros = DecimalField('Macros (g, optional)', validators=[Optional(), NumberRange(min=0)])
    submit = SubmitField('Add eating plan')


class MealForm(FlaskForm):
    meal_name = StringField('Meal', validators=[DataRequired(), Length(max=255)])
    calories = IntegerField('Calories', validators=[InputRequired(), NumberRange(min=0, max=10000)])
    protein = DecimalField('Protein (g)', validators=[InputRequired(), NumberRange(min=0)])
    fat = DecimalField('Fat (g)', validators=[InputRequired(), NumberRange(min=0)])
    carbs = DecimalField('Carbs (g)', validators=[InputRequired(), NumberRange(min=0)])
    submit = SubmitField('Log meal')