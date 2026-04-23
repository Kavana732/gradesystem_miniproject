from flask import Flask, render_template, request, redirect, session
import json

app = Flask(__name__)
app.secret_key = "secret123"

# -------- LOAD DATA --------
def load_students():
    with open("students.json") as f:
        return json.load(f)

def save_students(data):
    with open("students.json", "w") as f:
        json.dump(data, f, indent=4)

def load_users():
    with open("users.json") as f:
        return json.load(f)

# -------- GRADE LOGIC --------
def calculate_grade(marks):
    if marks >= 90:
        return "A", "Pass"
    elif marks >= 75:
        return "B", "Pass"
    elif marks >= 60:
        return "C", "Pass"
    else:
        return "F", "Fail"

# -------- LOGIN --------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        users = load_users()["users"]

        username = request.form["username"]
        password = request.form["password"]

        for user in users:
            if user["username"] == username and user["password"] == password:
                session["user"] = username
                session["role"] = user["role"]

                if user["role"] == "Admin":
                    return redirect("/admin")
                elif user["role"] == "Teacher":
                    return redirect("/teacher")
                else:
                    return redirect("/student")

    return render_template("login.html")

# -------- ADMIN --------
@app.route("/admin")
def admin():
    data = load_students()
    return render_template("admin.html", students=data["students"])

# -------- TEACHER --------
@app.route("/teacher", methods=["GET", "POST"])
def teacher():
    data = load_students()

    if request.method == "POST":
        student_id = int(request.form["id"])
        marks = int(request.form["marks"])

        for s in data["students"]:
            if s["id"] == student_id:
                grade, status = calculate_grade(marks)
                s["marks"] = marks
                s["grade"] = grade
                s["status"] = status

        save_students(data)

    return render_template("teacher.html", students=data["students"])

# -------- STUDENT --------
@app.route("/student")
def student():
    data = load_students()
    return render_template("student.html", students=data["students"])

# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# -------- RUN --------
if __name__ == "__main__":
    app.run(debug=True)