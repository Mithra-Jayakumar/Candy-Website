from flask import Flask, render_template, request, redirect
import sqlite3
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)


# ---------------- DATABASE ---------------- #

def create_table():
    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        email TEXT,
        phone TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS cart(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT,
        price INTEGER,
        quantity INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        name TEXT,
        address TEXT,
        phone TEXT,
        payment TEXT,
        total INTEGER
    )
    """)

    conn.commit()
    conn.close()


create_table()


# ---------------- EMAIL ---------------- #

def send_email(receiver):
    sender = "nigilamithra@gmail.com"
    password = "wryuyxoewbxldgzc"

    subject = "Candy World - Order Confirmation"

    message = """
Hello Customer,

Thank you for shopping with Candy World 🍬.

Your order has been placed successfully.

Your order will be delivered soon.

Thank you!

Candy World
"""

    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)
    server.send_message(msg)
    server.quit()


# ---------------- HOME ---------------- #

@app.route("/")
def home():
    return render_template("register.html")


# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = request.form["password"]
    confirm = request.form["confirm"]

    if password != confirm:
        return "Password does not match"

    email = request.form["email"]
    phone = request.form["phone"]

    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users(username,password,email,phone) VALUES(?,?,?,?)",
        (username, password, email, phone)
    )

    conn.commit()
    conn.close()

    return redirect("/login")


# ---------------- LOGIN ---------------- #

@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cur.fetchone()

    conn.close()

    if user:
        return redirect("/loading")
    else:
        return "Invalid Username or Password"


# ---------------- LOADING ---------------- #

@app.route("/loading")
def loading():
    return render_template("loading.html")


# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------------- CATEGORY ---------------- #

@app.route("/category")
def category():
    return render_template("category.html")

# ---------------- CART ---------------- #

@app.route("/cart")
def cart():
    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM cart")
    items = cur.fetchall()

    total = 0
    for item in items:
        total += item[2] * item[3]

    conn.close()

    return render_template(
        "cart.html",
        items=items,
        total=total
    )


# ---------------- ADD TO CART ---------------- #

@app.route("/add_cart/<name>/<int:price>")
def add_cart(name, price):
    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM cart WHERE product_name=?",
        (name,)
    )

    item = cur.fetchone()

    if item:
        cur.execute(
            "UPDATE cart SET quantity = quantity + 1 WHERE product_name=?",
            (name,)
        )
    else:
        cur.execute(
            "INSERT INTO cart(product_name, price, quantity) VALUES(?,?,?)",
            (name, price, 1)
        )

    conn.commit()
    conn.close()

    return redirect("/cart")


# ---------------- INCREASE QUANTITY ---------------- #

@app.route("/increase/<int:id>")
def increase(id):
    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute(
        "UPDATE cart SET quantity = quantity + 1 WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/cart")


# ---------------- DECREASE QUANTITY ---------------- #

@app.route("/decrease/<int:id>")
def decrease(id):
    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute(
        "UPDATE cart SET quantity = quantity - 1 WHERE id=? AND quantity > 1",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/cart")


# ---------------- REMOVE ITEM ---------------- #

@app.route("/remove/<int:id>")
def remove(id):
    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM cart WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/cart")

# ---------------- CHECKOUT PAGE ---------------- #

@app.route("/checkout")
def checkout_page():
    return render_template("checkout.html")


# ---------------- CHECKOUT ---------------- #

@app.route("/checkout", methods=["POST"])
def checkout():

    name = request.form["name"]
    address = request.form["address"]
    phone = request.form["phone"]
    email = request.form["email"]
    payment = request.form["payment"]

    conn = sqlite3.connect("candy.db")
    cur = conn.cursor()

    # Calculate total from cart
    cur.execute("SELECT price, quantity FROM cart")
    items = cur.fetchall()

    total = 0
    for item in items:
        total += item[0] * item[1]

    # Save order
    cur.execute("""
        INSERT INTO orders
        (username, name, address, phone, payment, total)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        "Customer",
        name,
        address,
        phone,
        payment,
        total
    ))

    # Clear cart after successful order
    cur.execute("DELETE FROM cart")

    conn.commit()
    conn.close()
    
    # Send confirmation email
    #send_email(email)
    try:
        send_email(email)
        print("Email sent successfully")
    except Exception as e:
        print("Email Error:", e)
    
    return redirect("/confirmation")


# ---------------- CONFIRMATION ---------------- #

@app.route("/confirmation")
def confirmation():
    return render_template("confirmationpage.html")


# ---------------- RUN APP ---------------- #

if __name__ == "__main__":
    app.run(debug=True)