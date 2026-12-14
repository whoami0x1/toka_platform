## ToKa Platform OS
ToKa fitness is a company that are offering a range of different services including personal training sessions, advice about fitness training, and advice about healthy living. ToKa fitness wants to grow their business by offering a new digital solution that offers a range of different features, all of which will support their aim of encouraging existing customers to use more of the services provided by ToKa fitness, provide access to digital content to support customers with their training and healthy lifestyle, and provide information and advice about fitness training and healthy living.

The following repository includes this digital solution with instructions for set-up listed below.

## Setup

**1. Clone the repo and open the folder**
```bash
git clone https://github.com/whoami0x1/toka_platform.git
cd toka_platform
```

**2. Create and activate a virtual environment**
```bash
python -m venv .venv
```
- PowerShell: `.venv\Scripts\activate`
  (if blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first)
- Git Bash: `source .venv/Scripts/activate`
- Mac/Linux: `source .venv/bin/activate`

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Create your environment file**
Copy `.env.example` to `.env` (the app will not run without it):
- PowerShell: `copy .env.example .env`
- Git Bash: `cp .env.example .env`

Open `.env` and replace each placeholder with a real value:
- `SECRET_KEY`: generate one with
  ```bash
  python -c "import secrets; print(secrets.token_hex(32))"
  ```
- Stripe keys: shared privately in the Teams chat with those who need them (a publishable key and a secret key, in test mode).

**5. Create the database and add sample articles**
```bash
python init_db.py
python seed_articles.py
```

## Run
```bash
python app.py
```
or
```bash
flask --app app run
```
Then open the address shown in the terminal (usually http://127.0.0.1:5000).

## Paid features with Stripe test mode
The paid-tier subscription uses Stripe in test mode, with the keys you added to `.env` above. To make a test payment use:
- Card number: `4242 4242 4242 4242`
- Any future expiry date
- Any CVC
