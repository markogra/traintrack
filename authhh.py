
from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import LoginManager, login_user, logout_user
from werkzeug.security import check_password_hash

from models import db, Zaposleni


# Blueprint za autentifikaciju
auth = Blueprint("auth", __name__)


# Flask-Login objekat
login_manager = LoginManager()

login_manager.login_view = "auth.login"


# Učitavanje korisnika iz baze
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Zaposleni, int(user_id))


# LOGIN
@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        korisnicko_ime = request.form.get("korisnicko_ime")
        lozinka = request.form.get("lozinka")

        korisnik = db.session.execute(
            db.select(Zaposleni).where(
                Zaposleni.korisnicko_ime == korisnicko_ime
            )
        ).scalar_one_or_none()

        if korisnik and check_password_hash(korisnik.lozinka_hash, lozinka):

            login_user(korisnik)

            if korisnik.uloga == "hr":
                return redirect(url_for("hr_dashboard"))

            return redirect(url_for("zaposleni_dashboard"))

        return render_template("login.html", greska="Pogrešno korisničko ime ili lozinka.")

    return render_template("login.html")


# LOGOUT
@auth.route("/logout")
def logout():

    logout_user()

    return redirect(url_for("auth.login"))
