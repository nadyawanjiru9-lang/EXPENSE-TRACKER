# Expense Tracker

Simple expense tracker: HTML/CSS/JS frontend, Flask backend, MySQL database.
Minimalistic white/blue theme with a light/dark mode toggle. Login + signup included.

## 1. Requirements

- Python 3.8+
- MySQL Server running locally (or accessible)

## 2. Set up the database

Open a MySQL shell (or MySQL Workbench / phpMyAdmin) and run the contents of `schema.sql`:

```bash
mysql -u root -p < schema.sql
```

This creates a database called `expense_tracker` with `users` and `expenses` tables.

## 3. Configure the app

Open `app.py` and edit the `DB_CONFIG` block near the top with your MySQL username/password:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_mysql_password",
    "database": "expense_tracker"
}
```

## 4. Install Python dependencies

Only two packages needed — Flask and the MySQL connector:

```bash
pip install -r requirements.txt
```

## 5. Run it

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

- Sign up for an account on the register page.
- Log in.
- Add expenses (title, category, amount, date).
- Delete expenses with the delete button.
- Toggle light/dark mode with the 🌙/☀️ button top-right (your preference is remembered).

## Project structure

```
expense-tracker/
├── app.py                 # Flask backend + API routes
├── schema.sql              # MySQL table setup
├── requirements.txt         # Flask + mysql-connector-python
├── templates/
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
└── static/
    ├── css/style.css        # theme (light/dark via CSS variables)
    └── js/
        ├── theme.js         # dark mode toggle
        └── app.js           # expense list/add/delete logic
```

## Notes

- Passwords are hashed with Werkzeug's `generate_password_hash` — never stored in plain text.
- Change `app.secret_key` in `app.py` to something random before deploying anywhere public.
- Currency is labeled "KES" in the UI (Kenyan Shillings) — just change the string in `static/js/app.js` (`currency()` function) if you want a different currency label.
