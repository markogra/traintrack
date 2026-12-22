from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin



db = SQLAlchemy()


class Zaposleni(UserMixin, db.Model):
    __tablename__ = "zaposleni"

    sifra_zaposlenog = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(50), nullable=False)
    prezime = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    korisnicko_ime = db.Column(db.String(50), nullable=False)
    lozinka_hash = db.Column(db.String(255), nullable=False)
    radno_mesto = db.Column(db.String(100), nullable=True)
    uloga = db.Column(db.String(20), nullable=False)

    def get_id(self):
        return str(self.sifra_zaposlenog)

class Obuka(db.Model):
    __tablename__ = "obuke"

    sifra_obuke = db.Column(db.Integer, primary_key=True)
    naziv_obuke = db.Column(db.String(150), nullable=False)
    opis = db.Column(db.String(500), nullable=True)
    tip_obuke = db.Column(db.String(50), nullable=True)
    prolazni_procenat = db.Column(db.Integer, nullable=False)

    materijali = db.relationship("Materijal", backref="obuka")
    pitanja = db.relationship("Pitanje", backref="obuka")

class Materijal(db.Model):
    __tablename__ = "materijali"

    sifra_materijala = db.Column(db.Integer, primary_key=True)
    sifra_obuke = db.Column(db.Integer, db.ForeignKey("obuke.sifra_obuke"), nullable=False)
    naziv_materijala = db.Column(db.String(150), nullable=False)
    tip_materijala = db.Column(db.String(30), nullable=True)
    putanja_fajla = db.Column(db.String(300), nullable=False)


class Pitanje(db.Model):
    __tablename__ = "pitanja"

    sifra_pitanja = db.Column(db.Integer, primary_key=True)
    sifra_obuke = db.Column(db.Integer, db.ForeignKey("obuke.sifra_obuke"), nullable=False)
    tekst_pitanja = db.Column(db.String(500), nullable=False)
    bodovi = db.Column(db.Integer, nullable=False)

    ponudjeni_odgovori = db.relationship("PonudjeniOdgovor", backref="pitanje")

class PonudjeniOdgovor(db.Model):
    __tablename__ = "ponudjeni_odgovori"

    sifra_odgovora = db.Column(db.Integer, primary_key=True)
    sifra_pitanja = db.Column(db.Integer, db.ForeignKey("pitanja.sifra_pitanja"), nullable=False)
    tekst_odgovora = db.Column(db.String(300), nullable=False)
    tacan = db.Column(db.Boolean, nullable=False)


class DodelaObuke(db.Model):
    __tablename__ = "dodele_obuka"

    sifra_dodele = db.Column(db.Integer, primary_key=True)
    sifra_zaposlenog = db.Column(db.Integer, db.ForeignKey("zaposleni.sifra_zaposlenog"), nullable=False)
    sifra_obuke = db.Column(db.Integer, db.ForeignKey("obuke.sifra_obuke"), nullable=False)
    datum_dodele = db.Column(db.Date, nullable=False)
    rok = db.Column(db.Date, nullable=False)
    status = db.Column(db.Enum("dodeljena", "u_toku", "zavrsena", name="status_dodele"), nullable=False)
    procenat = db.Column(db.Numeric(5, 2), nullable=True)
    polozio = db.Column(db.Boolean, nullable=True)
    datum_zavrsetka = db.Column(db.Date, nullable=True)
    broj_sertifikata = db.Column(db.String(30), nullable=True)