
from flask import Flask, render_template, request,redirect,url_for,make_response
import sqlite3

app = Flask(__name__)


# STEP 1: Create the database and customers table
def create_table():
    conn = sqlite3.connect("customers.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()
create_table()
# STEP 2: Home page


    
@app.route("/")
def home():

    conn = sqlite3.connect("customers.db")
    cursor = conn.cursor()

    # Count all registered customers
    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]

    # Get the five most recent customers
    cursor.execute("""
        SELECT * FROM customers
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_customers = cursor.fetchall()

    conn.close()

    return render_template(
        "home.html",
        username="kelly",
        total_customers=total_customers,
        recent_customers=recent_customers
    )



    

# STEP 3: About page
@app.route("/about")
def about():
    return render_template("about.html")


# STEP 4: Contact page
@app.route("/contact")
def contact():
    return "Contact us for more information"


# STEP 5: Register customers

@app.route("/customers", methods=["GET", "POST"])
def customers():

    error = None

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()

        if not name or not email:
            error = "All fields are required."

        elif "@" not in email or "." not in email:
            error = "Please enter a valid email address."

        else:
            conn = sqlite3.connect("customers.db")
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO customers (name, email) VALUES (?, ?)",
                (name, email)
            )

            conn.commit()
            conn.close()

            return redirect(url_for("view_customers"))

    return render_template("customers.html", error=error)

# STEP 6: View all customers

    
@app.route("/view_customers")
def view_customers():

    search = request.args.get("search", "")

    conn = sqlite3.connect("customers.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM customers
        WHERE name LIKE ? OR email LIKE ?
    """, ("%" + search + "%", "%" + search + "%"))

    customers = cursor.fetchall()

    conn.close()

    return render_template(
        "view_customers.html",
        customers=customers,
        search=search
    )

# STEP 7: Edit customer information
@app.route("/edit_customer/<int:customer_id>", methods=["GET", "POST"])
def edit_customer(customer_id):

    conn = sqlite3.connect("customers.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]

        cursor.execute(
            "UPDATE customers SET name = ?, email = ? WHERE id = ?",
            (name, email, customer_id)
        )

        conn.commit()
        conn.close()

        return "Customer updated successfully!"

    cursor.execute(
        "SELECT * FROM customers WHERE id = ?",
        (customer_id,)
    )

    customer = cursor.fetchone()

    conn.close()

    if customer is None:
        return "Customer not found", 404

        return render_template("edit_customer.html", customer=customer)
    return redirect(url_for("view customer"))


@app.route("/delete_customer/<int:customer_id>", methods=["POST"])
def delete_customer(customer_id):

    conn = sqlite3.connect("customers.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM customers WHERE id = ?",
        (customer_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("view_customer"))

@app.route("/export_customers")
def export_customers():

    import csv
    import io

    conn = sqlite3.connect("customers.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()

    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID", "Name", "Email"])

    writer.writerows(customers)

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=customers.csv"
    response.headers["Content-Type"] = "text/csv"

    return response

# STEP 8: Run the application
if __name__ == "__main__":
    app.run(debug=True)
