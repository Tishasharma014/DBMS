# FoodLoop – Food Donation & Surplus Management System

A Flask + MySQL DBMS capstone project. It connects food donors with verified recipient organizations and records donation requests and collections.

## Features
- Role-based accounts: donor, recipient, administrator
- Organization verification workflow
- Create and browse surplus-food listings
- Search by category and pickup area
- Request, approve and reject donations
- Transactional approval and collection creation
- Admin dashboard and SQL reports
- SQL schema, function, procedure, triggers, indexes and test scripts

## Requirements
- Python 3.10+
- MySQL 8.0+
- VS Code (recommended)

## Setup
1. Install and start MySQL Server.
2. Create a database and tables by running `database/schema.sql` in MySQL Workbench.
3. Copy `.env.example` to `.env` and enter your MySQL connection details.
4. Create a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
5. Install packages: `pip install -r requirements.txt`
6. Run the SQL scripts in this order: `functions.sql`, `procedures.sql`, `triggers.sql`, `indexes.sql`.
7. Create an administrator using MySQL after generating a Werkzeug password hash in Python:
   ```python
   from werkzeug.security import generate_password_hash
   print(generate_password_hash("ChangeThisPassword!"))
   ```
   Then insert the hash (not the plain password):
   ```sql
   USE foodloop_db;
   INSERT INTO users(name,email,password_hash,role,account_status)
   VALUES('FoodLoop Admin','admin@foodloop.local','PASTE_HASH_HERE','admin','verified');
   ```
8. Start the app: `python app.py`
9. Open `http://127.0.0.1:5000`.

## First-time workflow
- Register one donor and one recipient organization.
- Sign in as administrator and verify each organization from the admin dashboard.
- Sign in as donor and publish a listing.
- Sign in as recipient and request the listing.
- Sign in as donor and approve the request.
- Check the recipient dashboard and admin reports.

## Important implementation notes
- This is an academic prototype, not a production food-safety certification or logistics service.
- Never list food that is unsafe, spoiled, previously served, or outside its usable period. Verify food condition and handling independently.
- The demo does not integrate live maps, SMS/email notifications, identity verification, or automatic expiry scheduling.
- For production, add CSRF protection, rate limiting, secure cookie settings, robust input validation, upload scanning, audit coverage, deployment secrets, backups, and formal organization verification.
- Change the development secret key and do not commit `.env` or real credentials.

## Suggested demo credentials
Create the admin account using the one-time instructions above. Create donor and recipient accounts through the registration page.
