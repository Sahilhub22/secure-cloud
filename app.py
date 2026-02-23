from flask import Flask, request, redirect, session, render_template, send_file
import sqlite3
import os
from encryption import encrypt_file, decrypt_file

app = Flask(__name__)
app.secret_key = "supersecretkey"

os.makedirs("storage", exist_ok=True)
os.makedirs("uploads", exist_ok=True)


# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]

        conn=sqlite3.connect("users.db")
        cursor=conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username,password) VALUES (?,?)",
                (username,password)
            )
            conn.commit()
            return redirect("/login")

        except:
            return "User already exists"

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]

        conn=sqlite3.connect("users.db")
        cursor=conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username,password)
        )

        user=cursor.fetchone()

        if user:

            session["user"]=username
            os.makedirs("storage/"+username, exist_ok=True)

            return redirect("/dashboard")

        else:
            return "Invalid login"

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():

    if "user" not in session:
        return redirect("/login")

    username=session["user"]

    user_folder="storage/"+username
    os.makedirs(user_folder, exist_ok=True)

    if request.method=="POST":

        file=request.files["file"]

        path="uploads/"+file.filename

        file.save(path)

        encrypted_file=encrypt_file(path)

        new_path=user_folder+"/"+file.filename+".enc"

        os.rename(encrypted_file,new_path)

    files=os.listdir(user_folder)

    return render_template(
        "dashboard.html",
        username=username,
        files=files
    )


# DECRYPT
@app.route("/decrypt", methods=["POST"])
def decrypt():

    username=session["user"]

    file=request.form["file"]

    path="storage/"+username+"/"+file

    decrypted_file=decrypt_file(path)

    return send_file(decrypted_file, as_attachment=True)


# LOGOUT
@app.route("/logout")
def logout():

    session.pop("user",None)

    return redirect("/login")


# HOME
@app.route("/")
def home():
    return redirect("/login")


if __name__=="__main__":
    app.run(debug=True)