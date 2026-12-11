## ToKa Platform OS 
ToKa fitness is a company that are offering a range of different services including personal training sessions, advice about fitness training, and advice about healthy living. ToKa fitness wants to grow their business by offering a new digital solution that offers a range of different features, all of which will support their aim of encouraging existing customers to use more of the services provided by ToKa fitness, provide access to digital content to support customers with their training and healthy lifestyle, and provide information and advice about fitness training and healthy living. 

The following repository includes this digital solution with instructions for set-up listed below:

## Setup
1. Install [Poetry](https://python-poetry.org/docs/#installation)
2. Clone the repo and install dependencies:
```bash
git clone https://github.com/whoami0x1/toka_platform.git
install poetry: pip install poetry
install packages: poetry install
navigate to python3 terminal: (type python3 in terminal)
create the database: 
with app.app_context():
    db.create_all()
add sample articles in normal git bash terminal: poetry run python seed_articles.py
```

## Run

```bash
poetry run python app.py
```
or

```bash
poetry run flask --app app run
```

## Example env: .env.example
The app will not run without the following placeholders in the example.env being filled with real values. You must copy the .env.example over to a .env file and replace the placeholders assigned to each API key there with your own.

## Paid Features with Stripe Test mode
The paid-tier subscription uses Stripe in test mode. As mentioned above, Stripe API keys are stored within `.env.example` which you must add to .env with real values. To try and make a payment use the test card:
Card number: 4242 4242 4242 4242,
any future expiry, any CVV.


