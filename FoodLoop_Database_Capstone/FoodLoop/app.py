from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

def get_db():
    return mysql.connector.connect(**app.config["DB_CONFIG"])

def query_db(sql, params=(), one=False):
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        rows = cur.fetchone() if one else cur.fetchall()
        return rows
    finally:
        cur.close()
        conn.close()

def execute_db(sql, params=()):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapped(*args, **kwargs):
            if session.get("role") not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorator

@app.context_processor
def inject_user():
    return {"current_user": session.get("name"), "current_role": session.get("role")}

@app.route("/")
def index():
    stats = query_db("""
        SELECT
          (SELECT COUNT(*) FROM donations) AS donations,
          (SELECT COUNT(*) FROM users WHERE role='donor' AND account_status='verified') AS donors,
          (SELECT COUNT(*) FROM collections) AS collections
    """, one=True)
    featured = query_db("""
        SELECT d.*, c.category_name, u.name AS donor_name
        FROM donations d
        JOIN food_categories c ON c.category_id=d.category_id
        JOIN users u ON u.user_id=d.donor_id
        WHERE d.status='available' AND d.use_by_at > NOW()
        ORDER BY d.created_at DESC LIMIT 3
    """)
    return render_template("index.html", stats=stats, featured=featured)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")
        phone = request.form.get("phone", "").strip()
        org_name = request.form.get("organization_name", "").strip()
        address = request.form.get("address", "").strip()
        if not all([name, email, password, role, org_name, address]) or role not in ("donor", "recipient"):
            flash("Complete all required fields and choose a valid account type.", "danger")
            return render_template("register.html")
        if len(password) < 8:
            flash("Use a password with at least 8 characters.", "danger")
            return render_template("register.html")
        conn = get_db()
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO users(name,email,password_hash,phone,role) VALUES(%s,%s,%s,%s,%s)",
                        (name,email,generate_password_hash(password),phone,role))
            uid = cur.lastrowid
            cur.execute("""INSERT INTO organizations(user_id,organization_name,address,verification_status)
                           VALUES(%s,%s,%s,'pending')""", (uid,org_name,address))
            conn.commit()
            flash("Account created. An administrator must verify your organization before it can make or request donations.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            conn.rollback()
            flash("That email address is already registered.", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = query_db("SELECT * FROM users WHERE email=%s AND is_active=1", (email,), one=True)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    uid, role = session["user_id"], session["role"]
    if role == "admin":
        stats = query_db("""
            SELECT (SELECT COUNT(*) FROM users) users_count,
                   (SELECT COUNT(*) FROM donations) donations_count,
                   (SELECT COUNT(*) FROM donation_requests WHERE status='pending') pending_count,
                   (SELECT COUNT(*) FROM collections) collections_count
        """, one=True)
        pending = query_db("""SELECT o.organization_id,o.organization_name,o.verification_status,u.name,u.email
                              FROM organizations o JOIN users u ON u.user_id=o.user_id
                              WHERE o.verification_status='pending' ORDER BY o.created_at""")
        return render_template("admin_dashboard.html", stats=stats, pending=pending)
    if role == "donor":
        donations = query_db("""SELECT d.*,c.category_name FROM donations d JOIN food_categories c
                                ON c.category_id=d.category_id WHERE d.donor_id=%s
                                ORDER BY d.created_at DESC""", (uid,))
        counts = query_db("""SELECT COUNT(*) total,
                             SUM(status='available') available,
                             SUM(status='reserved') reserved
                             FROM donations WHERE donor_id=%s""", (uid,), one=True)
        return render_template("donor_dashboard.html", donations=donations, counts=counts)
    requests = query_db("""SELECT r.*,d.food_name,d.pickup_area,u.name donor_name
                           FROM donation_requests r JOIN donations d ON d.donation_id=r.donation_id
                           JOIN users u ON u.user_id=d.donor_id
                           WHERE r.recipient_id=%s ORDER BY r.created_at DESC""", (uid,))
    return render_template("recipient_dashboard.html", requests=requests)

@app.route("/donations")
def donations():
    category = request.args.get("category", "")
    area = request.args.get("area", "").strip()
    sql = """SELECT d.*,c.category_name,u.name donor_name
             FROM donations d JOIN food_categories c ON c.category_id=d.category_id
             JOIN users u ON u.user_id=d.donor_id
             WHERE d.status='available' AND d.use_by_at > NOW()"""
    params = []
    if category:
        sql += " AND d.category_id=%s"; params.append(category)
    if area:
        sql += " AND d.pickup_area LIKE %s"; params.append(f"%{area}%")
    sql += " ORDER BY d.use_by_at ASC"
    rows = query_db(sql, tuple(params))
    cats = query_db("SELECT * FROM food_categories ORDER BY category_name")
    return render_template("donations.html", donations=rows, categories=cats, selected_category=category, area=area)

@app.route("/donations/new", methods=["GET", "POST"])
@roles_required("donor")
def new_donation():
    if request.method == "POST":
        fields = ["food_name","category_id","quantity","unit","food_type","prepared_at","use_by_at","pickup_address","pickup_area","description"]
        data = {f: request.form.get(f, "").strip() for f in fields}
        if not all(data.values()):
            flash("Please complete every field.", "danger")
        else:
            verified = query_db("""SELECT o.verification_status FROM organizations o
                                   WHERE o.user_id=%s""", (session["user_id"],), one=True)
            if not verified or verified["verification_status"] != "verified":
                flash("Your organization must be verified before publishing donations.", "warning")
            else:
                try:
                    execute_db("""INSERT INTO donations
                    (donor_id,category_id,food_name,description,quantity,unit,food_type,prepared_at,use_by_at,
                     pickup_address,pickup_area,status)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'available')""",
                    (session["user_id"], int(data["category_id"]), data["food_name"], data["description"],
                     float(data["quantity"]), data["unit"], data["food_type"], data["prepared_at"],
                     data["use_by_at"], data["pickup_address"], data["pickup_area"]))
                    flash("Donation published successfully.", "success")
                    return redirect(url_for("dashboard"))
                except (ValueError, Error):
                    flash("Could not save donation. Check the entered values and date format.", "danger")
    cats = query_db("SELECT * FROM food_categories ORDER BY category_name")
    return render_template("new_donation.html", categories=cats)

@app.route("/donations/<int:donation_id>")
def donation_detail(donation_id):
    item = query_db("""SELECT d.*,c.category_name,u.name donor_name
                       FROM donations d JOIN food_categories c ON c.category_id=d.category_id
                       JOIN users u ON u.user_id=d.donor_id WHERE d.donation_id=%s""",
                    (donation_id,), one=True)
    if not item: abort(404)
    return render_template("donation_detail.html", item=item)

@app.route("/donations/<int:donation_id>/request", methods=["POST"])
@roles_required("recipient")
def request_donation(donation_id):
    item = query_db("SELECT * FROM donations WHERE donation_id=%s AND status='available' AND use_by_at>NOW()",
                    (donation_id,), one=True)
    if not item:
        flash("This donation is no longer available.", "warning")
        return redirect(url_for("donations"))
    org = query_db("SELECT verification_status FROM organizations WHERE user_id=%s",
                   (session["user_id"],), one=True)
    if not org or org["verification_status"] != "verified":
        flash("Your organization must be verified before requesting donations.", "warning")
        return redirect(url_for("donation_detail", donation_id=donation_id))
    try:
        execute_db("""INSERT INTO donation_requests(donation_id,recipient_id,requested_quantity,message,status)
                      VALUES(%s,%s,%s,%s,'pending')""",
                   (donation_id, session["user_id"], min(float(item["quantity"]), float(request.form.get("quantity", 0))),
                    request.form.get("message","").strip()))
        flash("Request submitted. The donor will review it.", "success")
    except Error:
        flash("A request could not be submitted. Check the quantity and try again.", "danger")
    return redirect(url_for("dashboard"))

@app.route("/donor/requests")
@roles_required("donor")
def donor_requests():
    rows = query_db("""SELECT r.*,d.food_name,u.name recipient_name,u.email recipient_email
                       FROM donation_requests r JOIN donations d ON d.donation_id=r.donation_id
                       JOIN users u ON u.user_id=r.recipient_id WHERE d.donor_id=%s
                       ORDER BY r.created_at DESC""", (session["user_id"],))
    return render_template("donor_requests.html", requests=rows)

@app.route("/requests/<int:request_id>/<action>", methods=["POST"])
@roles_required("donor")
def update_request(request_id, action):
    if action not in ("approve", "reject"): abort(400)
    conn = get_db()
    try:
        conn.start_transaction()
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT r.*,d.donor_id,d.status donation_status,d.quantity
                       FROM donation_requests r JOIN donations d ON d.donation_id=r.donation_id
                       WHERE r.request_id=%s FOR UPDATE""", (request_id,))
        row = cur.fetchone()
        if not row or row["donor_id"] != session["user_id"] or row["status"] != "pending":
            conn.rollback()
            flash("Request not found or already processed.", "warning")
        elif action == "approve" and row["donation_status"] != "available":
            conn.rollback()
            flash("This donation is no longer available.", "warning")
        elif action == "approve" and float(row["requested_quantity"]) > float(row["quantity"]):
            conn.rollback()
            flash("Requested quantity exceeds the available quantity.", "danger")
        else:
            new_status = "approved" if action == "approve" else "rejected"
            cur.execute("UPDATE donation_requests SET status=%s, reviewed_at=NOW() WHERE request_id=%s",
                        (new_status, request_id))
            if action == "approve":
                cur.execute("UPDATE donations SET status='reserved' WHERE donation_id=%s", (row["donation_id"],))
                cur.execute("""INSERT INTO collections(request_id,collection_status)
                               VALUES(%s,'scheduled')""", (request_id,))
            conn.commit()
            flash(f"Request {new_status}.", "success")
        cur.close()
    except Error:
        conn.rollback()
        flash("The request could not be processed.", "danger")
    finally:
        conn.close()
    return redirect(url_for("donor_requests"))

@app.route("/admin/organizations/<int:org_id>/<action>", methods=["POST"])
@roles_required("admin")
def verify_organization(org_id, action):
    if action not in ("verify", "reject"): abort(400)
    status = "verified" if action == "verify" else "rejected"
    execute_db("UPDATE organizations SET verification_status=%s,verified_at=NOW() WHERE organization_id=%s",
               (status, org_id))
    flash(f"Organization {status}.", "success")
    return redirect(url_for("dashboard"))

@app.route("/reports")
@roles_required("admin")
def reports():
    by_category = query_db("""SELECT c.category_name,COUNT(d.donation_id) donation_count,
                             COALESCE(SUM(d.quantity),0) total_quantity
                             FROM food_categories c LEFT JOIN donations d ON d.category_id=c.category_id
                             GROUP BY c.category_id,c.category_name ORDER BY donation_count DESC""")
    by_status = query_db("SELECT status,COUNT(*) total FROM donations GROUP BY status")
    recent = query_db("""SELECT DATE(created_at) report_date,COUNT(*) donations
                         FROM donations GROUP BY DATE(created_at) ORDER BY report_date DESC LIMIT 7""")
    return render_template("reports.html", by_category=by_category, by_status=by_status, recent=recent)

@app.errorhandler(403)
def forbidden(_): return render_template("error.html", code=403, message="You do not have permission to view this page."), 403

@app.errorhandler(404)
def not_found(_): return render_template("error.html", code=404, message="The page you requested could not be found."), 404

if __name__ == "__main__":
    app.run(debug=True)
