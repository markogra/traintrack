
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import URL
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from models import db, Zaposleni, Obuka




app = Flask(__name__)

# KONFIGURACIJA
app.config["SECRET_KEY"] = "neka-tajna-vrednost"

app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    "mysql+pymysql",
    username="root",
    password="",
    host="127.0.0.1",
    port=3306,
    database="traintrack",
    query={"charset": "utf8mb4"}
)


# INICIJALIZACIJA
db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


# UČITAVANJE KORISNIKA
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Zaposleni, int(user_id))


# OSNOVNE RUTE
@app.route("/")
def base():
    return render_template("base.html")


@app.route("/pocetna")
def pocetna():
    return render_template("pocetna.html")


# PREGLED ZAPOSLENIH
@app.route("/zaposleni")
@login_required
def zaposleni():

    if current_user.uloga != "hr":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    upit = db.select(Zaposleni).order_by(
        Zaposleni.prezime.asc(),
        Zaposleni.ime.asc()
    )

    svi_zaposleni = db.session.scalars(upit).all()

    return render_template("zaposleni.html", zaposleni=svi_zaposleni)


@app.route("/zaposleni/dodaj", methods=["POST"])
@login_required
def dodaj_zaposlenog():
  if current_user.uloga != "hr":
    return "Nemate dozvolu za pristup ovoj stranici"


  ime = request.form.get("ime", "").strip()
  prezime = request.form.get("prezime", "").strip()
  email = request.form.get("email", "").strip()
  korisnicko_ime = request.form.get("korisnicko_ime", "").strip()
  lozinka = request.form.get("lozinka", "")
  radno_mesto = request.form.get("radno_mesto", "").strip()

  if not all([ime, prezime, email, korisnicko_ime, lozinka]):
      flash("Popunite sva obavezna polja.")
      return redirect(url_for("zaposleni"))

  if len(korisnicko_ime) < 4 or len(lozinka) < 8:
      flash("Korisničko ime mora imati najmanje 4, a lozinka 8 karaktera.")
      return redirect(url_for("zaposleni"))

  postojeci = db.session.execute(
      db.select(Zaposleni).where(
          (Zaposleni.korisnicko_ime == korisnicko_ime) |
          (Zaposleni.email == email)
      )
  ).scalar_one_or_none()

  if postojeci:
      flash("Korisničko ime ili email već postoje.")
      return redirect(url_for("zaposleni"))

  novi_zaposleni = Zaposleni(
      ime=ime,
      prezime=prezime,
      email=email,
      korisnicko_ime=korisnicko_ime,
      lozinka_hash=generate_password_hash(lozinka),
      radno_mesto=radno_mesto,
      uloga="zaposleni"
  )

  db.session.add(novi_zaposleni)
  db.session.commit()

  flash("Zaposleni je uspešno dodat!")

  return redirect(url_for("zaposleni"))

  # BRISANJE ZAPOSLENOG
@app.route("/zaposleni/obrisi/<int:id>", methods=["POST"])
@login_required
def obrisi_zaposlenog(id):

  if current_user.uloga != "hr":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  zaposleni = db.session.get(Zaposleni, id)

  if zaposleni is None:
      flash("Zaposleni nije pronađen.")
      return redirect(url_for("zaposleni"))

  if zaposleni.sifra_zaposlenog == current_user.sifra_zaposlenog:
      flash("Ne možete obrisati sopstveni nalog.")
      return redirect(url_for("zaposleni"))

  if zaposleni.uloga != "zaposleni":
      flash("Možete brisati samo naloge zaposlenih.")
      return redirect(url_for("zaposleni"))

  db.session.delete(zaposleni)
  db.session.commit()

  flash("Zaposleni je uspešno obrisan.")

  return redirect(url_for("zaposleni"))


# LOGIN
@app.route("/login", methods=["GET", "POST"])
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

        return render_template(
            "login.html",
            greska="Pogrešno korisničko ime ili lozinka."
        )

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(url_for("login"))


# HR DASHBOARD
@app.route("/hr-dashboard")
@login_required
def hr_dashboard():

    if current_user.uloga != "hr":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    return render_template("hr_dashboard.html")


# ZAPOSLENI DASHBOARD
@app.route("/zaposleni-dashboard")
@login_required
def zaposleni_dashboard():

    if current_user.uloga != "zaposleni":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    return render_template("zaposleni_dashboard.html")


@app.route("/obuke")
@login_required
def obuke():

  if current_user.uloga != "hr":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  sve_obuke = db.session.scalars(
      db.select(Obuka).order_by(Obuka.sifra_obuke.desc())
  ).all()

  return render_template("obuke.html", obuke=sve_obuke)

@app.route("/obuke/<int:sifra_obuke>")
@login_required
def detalji_obuke(sifra_obuke):
    if current_user.uloga != "hr":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    obuka = db.session.get(Obuka, sifra_obuke)

    if obuka is None:
        return "Obuka nije pronađena.", 404

    return render_template("detalji_obuke.html", obuka=obuka)

if __name__ == "__main__":
    app.run(debug=True)
