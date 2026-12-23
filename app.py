
from flask import Flask, render_template, request, redirect, url_for, flash, session
from sqlalchemy import URL
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)
import os
from models import db, Zaposleni, Obuka, Materijal, DodelaObuke, Pitanje, PonudjeniOdgovor
from datetime import date
import time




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

  dodele = db.session.execute(
      db.select(DodelaObuke, Obuka)
      .join(
          Obuka,
          DodelaObuke.sifra_obuke == Obuka.sifra_obuke
      )
      .where(
          DodelaObuke.sifra_zaposlenog == current_user.sifra_zaposlenog
      )
      .order_by(DodelaObuke.rok.asc())
  ).all()

  return render_template(
      "zaposleni_dashboard.html",
      dodele=dodele
  )


@app.route("/obuke")
@login_required
def obuke():

  if current_user.uloga != "hr":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  sve_obuke = db.session.scalars(
      db.select(Obuka).order_by(Obuka.sifra_obuke.desc())
  ).all()

  return render_template("obuke.html", obuke=sve_obuke)

@app.route("/kreiraj_obuku", methods=["POST"])
@login_required
def kreiraj_obuku():

  if current_user.uloga != "hr":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  naziv = request.form.get("naziv_obuke", "").strip()
  opis = request.form.get("opis", "").strip()
  tip = request.form.get("tip_obuke", "").strip()
  procenat = request.form.get("prolazni_procenat", "").strip()

  if not naziv or not procenat:
      flash("Naziv obuke i prolazni procenat su obavezni.")
      return redirect(url_for("obuke"))

  try:
    procenat = int(procenat)
  except ValueError:
    flash("Prolazni procenat mora biti broj.")
    return redirect(url_for("obuke"))

  if procenat < 1 or procenat > 100:
    flash("Prolazni procenat mora biti između 1 i 100.")
    return redirect(url_for("obuke"))

  nova_obuka = Obuka(
    naziv_obuke=naziv,
    opis=opis,
    tip_obuke=tip,
    prolazni_procenat=procenat
  )
  db.session.add(nova_obuka)
  db.session.commit()

  flash("Obuka je uspešno kreirana!")

  return redirect(url_for("obuke"))

@app.route("/kreiraj_pitanje/<int:sifra_obuke>", methods=["POST"])
@login_required
def kreiraj_pitanje(sifra_obuke):

    if current_user.uloga != "hr":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    obuka = db.session.get(Obuka, sifra_obuke)

    if obuka is None:
        return "Obuka nije pronađena.", 404

    tekst = request.form.get("tekst_pitanja", "").strip()
    bodovi = request.form.get("bodovi", "").strip()

    odgovori = [
        request.form.get("odgovor_1", "").strip(),
        request.form.get("odgovor_2", "").strip(),
        request.form.get("odgovor_3", "").strip(),
        request.form.get("odgovor_4", "").strip()
    ]

    tacan_odgovor = request.form.get("tacan_odgovor")

    if not tekst or not bodovi or any(not odgovor for odgovor in odgovori):
        flash("Popunite pitanje i sva četiri odgovora.")
        return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

    try:
        bodovi = int(bodovi)
    except ValueError:
        flash("Broj bodova mora biti broj.")
        return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

    if bodovi < 1:
        flash("Pitanje mora imati najmanje jedan bod.")
        return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

    if tacan_odgovor not in ["1", "2", "3", "4"]:
        flash("Morate označiti tačan odgovor.")
        return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

    novo_pitanje = Pitanje(
        sifra_obuke=sifra_obuke,
        tekst_pitanja=tekst,
        bodovi=bodovi
    )

    db.session.add(novo_pitanje)

    # Prvo čuvamo pitanje da bi dobilo svoj ID.
    db.session.flush()

    for i, odgovor in enumerate(odgovori, start=1):

        novi_odgovor = PonudjeniOdgovor(
            sifra_pitanja=novo_pitanje.sifra_pitanja,
            tekst_odgovora=odgovor,
            tacan=(str(i) == tacan_odgovor)
        )

        db.session.add(novi_odgovor)

    db.session.commit()

    flash("Pitanje i odgovori su uspešno dodati!")

    return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

@app.route("/obuke/<int:sifra_obuke>")
@login_required
def detalji_obuke(sifra_obuke):

    if current_user.uloga != "hr":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    obuka = db.session.get(Obuka, sifra_obuke)

    if obuka is None:
        return "Obuka nije pronađena.", 404

    uploads_folder = os.path.join(app.static_folder, "uploads")

    dostupni_fajlovi = [
        f for f in os.listdir(uploads_folder)
        if os.path.isfile(os.path.join(uploads_folder, f))
        and os.path.splitext(f)[1].lower() in [".pdf", ".mp4"]
    ]

    return render_template(
        "detalji_obuke.html",
        obuka=obuka,
        dostupni_fajlovi=dostupni_fajlovi
    )

@app.route("/obuke/<int:sifra_obuke>/materijali/dodaj", methods=["POST"])
@login_required
def dodaj_materijal(sifra_obuke):
  if current_user.uloga != "hr":
    return "Nemate dozvolu za pristup ovoj stranici.", 403

  obuka = db.session.get(Obuka, sifra_obuke)

  if obuka is None:
    return "Obuka nije pronađena.", 404

  naziv = request.form.get("naziv_materijala", "").strip()
  fajl = request.form.get("fajl", "").strip()

  uploads_folder = os.path.join(app.static_folder, "uploads")

  dozvoljeni_fajlovi = [
      f for f in os.listdir(uploads_folder)
      if os.path.isfile(os.path.join(uploads_folder, f))
      and os.path.splitext(f)[1].lower() in [".pdf", ".mp4"]
  ]

  if not naziv or fajl not in dozvoljeni_fajlovi:
      flash("Unesite naziv i izaberite ispravan fajl.", "error")
      return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

  ekstenzija = os.path.splitext(fajl)[1].lower()

  tip = "pdf" if ekstenzija == ".pdf" else "video"

  novi_materijal = Materijal(
      sifra_obuke=sifra_obuke,
      naziv_materijala=naziv,
      tip_materijala=tip,
      putanja_fajla="uploads/" + fajl
  )

  db.session.add(novi_materijal)
  db.session.commit()

  flash("Materijal je uspešno dodat obuci!", "success")

  return redirect(url_for("detalji_obuke", sifra_obuke=sifra_obuke))

@app.route("/moja-obuka/<int:sifra_dodele>")
@login_required
def moja_obuka(sifra_dodele):

    if current_user.uloga != "zaposleni":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    dodela = db.session.get(DodelaObuke, sifra_dodele)

    if dodela is None:
        return "Dodela obuke nije pronađena.", 404

    if dodela.sifra_zaposlenog != current_user.sifra_zaposlenog:
        return "Nemate dozvolu za pristup ovoj obuci.", 403

    if dodela.status == "zavrsena":
        return "Ova obuka je već završena.", 403

    obuka = db.session.get(Obuka, dodela.sifra_obuke)

    return render_template(
        "moja_obuka.html",
        obuka=obuka,
        dodela=dodela
    )



    if current_user.uloga != "zaposleni":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

    dodela = db.session.get(DodelaObuke, sifra_dodele)

    if dodela is None:
      return "Dodela obuke nije pronađena.", 404

    if dodela.sifra_zaposlenog != current_user.sifra_zaposlenog:
      return "Nemate dozvolu za pristup ovoj obuci.", 403

    if dodela.status == "zavrsena":
      return "Ova obuka je već završena.", 403

    obuka = db.session.get(Obuka, dodela.sifra_obuke)

    return render_template(
        "moja_obuka.html",
        obuka=obuka,
        dodela=dodela
    )

@app.route("/moja-obuka/<int:sifra_dodele>/test")
@login_required
def test_obuke(sifra_dodele):

    if current_user.uloga != "zaposleni":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    # Pronalazimo dodelu obuke
    dodela = db.session.get(DodelaObuke, sifra_dodele)

    if dodela is None:
        return "Dodela obuke nije pronađena.", 404

    # Proveravamo vlasništvo nad obukom
    if dodela.sifra_zaposlenog != current_user.sifra_zaposlenog:
        return "Nemate dozvolu za pristup ovoj obuci.", 403

    if dodela.status == "zavrsena":
        return "Ova obuka je već završena.", 403

    # Učitavamo obuku
    obuka = db.session.get(Obuka, dodela.sifra_obuke)

    # Učitavamo pitanja
    pitanja = db.session.scalars(
        db.select(Pitanje)
        .where(Pitanje.sifra_obuke == obuka.sifra_obuke)
        .order_by(Pitanje.sifra_pitanja.asc())
    ).all()

    if not pitanja:
        return "Za ovu obuku još nisu dodata pitanja.", 400

    # Ukupno vreme: 30 sekundi po pitanju
    ukupno_vreme = len(pitanja) * 30

    # Čuvamo vreme početka testa u sesiji
    kljuc_vremena = f"test_start_{sifra_dodele}"

    if kljuc_vremena not in session:
        session[kljuc_vremena] = time.time()

    # Računamo preostalo vreme
    proteklo_vreme = time.time() - session[kljuc_vremena]
    preostalo_sekundi = max(0, int(ukupno_vreme - proteklo_vreme))

    return render_template(
        "test_obuke.html",
        obuka=obuka,
        dodela=dodela,
        pitanja=pitanja,
        preostalo_sekundi=preostalo_sekundi
    )

@app.route("/dodela-obuka")
@login_required
def dodela_obuka():

  if current_user.uloga != "hr":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  zaposleni = db.session.scalars(
      db.select(Zaposleni)
      .where(Zaposleni.uloga == "zaposleni")
      .order_by(Zaposleni.prezime.asc())
  ).all()

  obuke = db.session.scalars(
      db.select(Obuka).order_by(Obuka.naziv_obuke.asc())
  ).all()

  sve_dodele = db.session.execute(
      db.select(DodelaObuke, Zaposleni, Obuka)
      .join(
          Zaposleni,
          DodelaObuke.sifra_zaposlenog == Zaposleni.sifra_zaposlenog
      )
      .join(
          Obuka,
          DodelaObuke.sifra_obuke == Obuka.sifra_obuke
      )
      .order_by(DodelaObuke.sifra_dodele.desc())
  ).all()

  return render_template(
      "dodela_obuka.html",
      zaposleni=zaposleni,
      obuke=obuke,
      dodele=sve_dodele,
      today=date.today().isoformat()
  )


@app.route("/dodela-obuka/kreiraj", methods=["POST"])
@login_required
def kreiraj_dodelu_obuke():

  if current_user.uloga != "hr":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  sifra_zaposlenog = request.form.get("sifra_zaposlenog", "").strip()
  sifra_obuke = request.form.get("sifra_obuke", "").strip()
  rok = request.form.get("rok", "").strip()

  if not sifra_zaposlenog or not sifra_obuke or not rok:
      flash("Popunite sva polja.")
      return redirect(url_for("dodela_obuka"))

  try:
      sifra_zaposlenog = int(sifra_zaposlenog)
      sifra_obuke = int(sifra_obuke)
      rok = date.fromisoformat(rok)
  except ValueError:
      flash("Uneti podaci nisu ispravni.")
      return redirect(url_for("dodela_obuka"))

  osoba = db.session.get(Zaposleni, sifra_zaposlenog)
  obuka = db.session.get(Obuka, sifra_obuke)

  if osoba is None or osoba.uloga != "zaposleni":
      flash("Izabrani zaposleni ne postoji.")
      return redirect(url_for("dodela_obuka"))

  if obuka is None:
      flash("Izabrana obuka ne postoji.")
      return redirect(url_for("dodela_obuka"))

  if rok < date.today():
      flash("Rok ne može biti u prošlosti.")
      return redirect(url_for("dodela_obuka"))

  postojeca_dodela = db.session.scalar(
      db.select(DodelaObuke).where(
          DodelaObuke.sifra_zaposlenog == sifra_zaposlenog,
          DodelaObuke.sifra_obuke == sifra_obuke,
          DodelaObuke.status.in_(["dodeljena", "u_toku"])
      )
  )

  if postojeca_dodela:
      flash("Ova obuka je već dodeljena zaposlenom.")
      return redirect(url_for("dodela_obuka"))

  nova_dodela = DodelaObuke(
      sifra_zaposlenog=sifra_zaposlenog,
      sifra_obuke=sifra_obuke,
      datum_dodele=date.today(),
      rok=rok,
      status="dodeljena"
  )

  db.session.add(nova_dodela)
  db.session.commit()

  flash("Obuka je uspešno dodeljena zaposlenom!")

  return redirect(url_for("dodela_obuka"))

@app.route("/moja-obuka/<int:sifra_dodele>/posalji-odgovor", methods=["POST"])
@login_required
def posalji_odgovor(sifra_dodele):

  if current_user.uloga != "zaposleni":
      return "Nemate dozvolu za pristup ovoj stranici.", 403

  # Pronalazimo dodelu obuke
  dodela = db.session.get(DodelaObuke, sifra_dodele)

  if dodela is None:
      return "Dodela obuke nije pronađena.", 404

  # Proveravamo da li obuka pripada zaposlenom
  if dodela.sifra_zaposlenog != current_user.sifra_zaposlenog:
      return "Nemate dozvolu za pristup ovoj obuci.", 403

  if dodela.status == "zavrsena":
      return "Ova obuka je već završena.", 403

  obuka = db.session.get(Obuka, dodela.sifra_obuke)

  # Učitavamo sva pitanja za obuku
  pitanja = db.session.scalars(
      db.select(Pitanje)
      .where(Pitanje.sifra_obuke == obuka.sifra_obuke)
  ).all()

  if not pitanja:
      return "Test nema pitanja.", 400

  # Proveravamo vreme početka testa
  kljuc_vremena = f"test_start_{sifra_dodele}"
  vreme_pocetka = session.get(kljuc_vremena)

  if vreme_pocetka is None:
      return "Test nije pravilno pokrenut.", 400

  ukupno_vreme = len(pitanja) * 30
  proteklo_vreme = time.time() - vreme_pocetka

  # Dozvoljavamo 5 sekundi tolerancije za slanje zahteva
  if proteklo_vreme > ukupno_vreme + 5:
      session.pop(kljuc_vremena, None)
      return "Vreme za testiranje je isteklo.", 400

  # Računamo ukupan broj mogućih bodova
  ukupno_bodova = sum(pitanje.bodovi for pitanje in pitanja)

  osvojeni_bodovi = 0

  # Proveravamo svaki odgovor zaposlenog
  for pitanje in pitanja:

    odgovor_id = request.form.get(
        f"pitanje_{pitanje.sifra_pitanja}"
    )

    if not odgovor_id:
        continue

    try:
        odgovor_id = int(odgovor_id)
    except ValueError:
        continue

    odgovor = db.session.get(PonudjeniOdgovor, odgovor_id)

    # Proveravamo da li odgovor pripada konkretnom pitanju
    if odgovor is None:
        continue

    if odgovor.sifra_pitanja != pitanje.sifra_pitanja:
        continue

    if odgovor.tacan:
        osvojeni_bodovi += pitanje.bodovi

  # Računamo procenat uspešnosti
  procenat = round(
      (osvojeni_bodovi / ukupno_bodova) * 100, 2
  ) if ukupno_bodova > 0 else 0

  # Proveravamo da li je zaposleni položio test
  polozio = procenat >= obuka.prolazni_procenat

  # Ažuriramo podatke o dodeli obuke
  dodela.procenat = procenat
  dodela.polozio = polozio
  dodela.status = "zavrsena"
  dodela.datum_zavrsetka = date.today()

  # Sertifikat se dodeljuje samo ako je test položen
  if polozio:
      dodela.broj_sertifikata = (
          f"TT-{sifra_dodele}-{date.today():%Y%m%d}"
      )

  db.session.commit()

  # Brišemo vreme početka testa
  session.pop(kljuc_vremena, None)

  # Obaveštavamo zaposlenog o rezultatu
  if polozio:
      flash(
          f"Čestitamo! Položili ste test sa {procenat}% uspešnosti.",
          "success"
      )
  else:
      flash(
          f"Niste položili test. Ostvarili ste {procenat}%, "
          f"a potrebno je {obuka.prolazni_procenat}%.",
          "error"
      )

  return redirect(url_for("zaposleni_dashboard"))

@app.route("/sertifikat/<int:sifra_dodele>")
@login_required
def pogledaj_sertifikat(sifra_dodele):

    if current_user.uloga != "zaposleni":
        return "Nemate dozvolu za pristup ovoj stranici.", 403

    # Pronalazimo dodelu obuke
    dodela = db.session.get(DodelaObuke, sifra_dodele)

    if dodela is None:
        return "Dodela obuke nije pronađena.", 404

    # Proveravamo da li sertifikat pripada zaposlenom
    if dodela.sifra_zaposlenog != current_user.sifra_zaposlenog:
        return "Nemate dozvolu za pristup ovom sertifikatu.", 403

    # Proveravamo da li je test položen
    if not dodela.polozio:
        return "Za ovu obuku nije izdat sertifikat.", 403

    obuka = db.session.get(Obuka, dodela.sifra_obuke)

    return render_template(
        "sertifikat.html",
        dodela=dodela,
        obuka=obuka
    )

if __name__ == "__main__":
    app.run(debug=True)
