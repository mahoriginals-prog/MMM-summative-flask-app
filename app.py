from flask import Flask, render_template, request, redirect, url_for, flash
import re
from database import get_db_connection, create_users_table

app = Flask(__name__)
app.secret_key = 'summative_secret_key'


def is_valid_email(email):
    """
    Validates email format using a simple regular expression.
    Returns a match object if valid, otherwise None.
    """
    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(email_pattern, email)


def validate_user_form(full_name, email, phone, bio):
    """
    Validates registration/update form input.
    Checks: all fields present, name length, email format,
    and phone number is numeric and at least 10 digits.
    Returns an error message string, or None if valid.
    """
    if not full_name or not email or not phone or not bio:
        return "All fields are required."

    if len(full_name) < 3:
        return "Full name must be at least 3 characters long."

    if not is_valid_email(email):
        return "Please enter a valid email address."

    if not phone.isdigit() or len(phone) < 10:
        return "Phone number must contain at least 10 digits."

    return None


@app.route("/")
def home():
    return redirect(url_for("register"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name").strip()
        email = request.form.get("email").strip()
        phone = request.form.get("phone").strip()
        bio = request.form.get("bio").strip()

        error = validate_user_form(full_name, email, phone, bio)

        if error:
            flash(error, "error")
            return render_template(
                "register.html",
                full_name=full_name, email=email, phone=phone, bio=bio
            )

        connection = get_db_connection()
        try:
            connection.execute(
                "INSERT INTO users (full_name, email, phone, bio) VALUES (?, ?, ?, ?)",
                (full_name, email, phone, bio)
            )
            connection.commit()
            flash("User registered successfully.", "success")
            return redirect(url_for("users"))
        except Exception:
            flash("This email address is already registered.", "error")
        finally:
            connection.close()

    return render_template("register.html")


@app.route("/users")
def users():
    connection = get_db_connection()
    users_list = connection.execute(
        "SELECT * FROM users ORDER BY id DESC"
    ).fetchall()
    connection.close()
    return render_template("users.html", users=users_list)


@app.route("/profile/<int:user_id>")
def profile(user_id):
    connection = get_db_connection()
    user = connection.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    connection.close()

    if user is None:
        flash("User not found.", "error")
        return redirect(url_for("users"))

    return render_template("profile.html", user=user)


@app.route("/update/<int:user_id>", methods=["GET", "POST"])
def update(user_id):
    connection = get_db_connection()
    user = connection.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()

    if user is None:
        connection.close()
        flash("User not found.", "error")
        return redirect(url_for("users"))

    if request.method == "POST":
        full_name = request.form.get("full_name").strip()
        email = request.form.get("email").strip()
        phone = request.form.get("phone").strip()
        bio = request.form.get("bio").strip()

        error = validate_user_form(full_name, email, phone, bio)

        if error:
            flash(error, "error")
            return render_template(
                "update.html", user=user,
                full_name=full_name, email=email, phone=phone, bio=bio
            )

        try:
            connection.execute(
                "UPDATE users SET full_name = ?, email = ?, phone = ?, bio = ? WHERE id = ?",
                (full_name, email, phone, bio, user_id)
            )
            connection.commit()
            flash("Profile updated successfully.", "success")
            return redirect(url_for("profile", user_id=user_id))
        except Exception:
            flash("This email address is already used by another user.", "error")
        finally:
            connection.close()

    connection.close()
    return render_template("update.html", user=user)


if __name__ == "__main__":
    create_users_table()
    import os
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)