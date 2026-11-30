from flask import Flask, render_template, jsonify, request, session
from datetime import date


app = Flask(__name__)

@app.route('/')
@app.route('/home')
def home():

    return render_template('home.html', title='Home')

if __name__ == '__main__':
    app.run(debug=True, port=5001)

