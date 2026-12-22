from auth import login_manager

from werkzeug.security import generate_password_hash
from app import app
from models import db, Zaposleni

with app.app_context():

    korisnici = [
        {
            "ime": "Petar",
            "prezime": "Petrović",
            "email": "petar.petrovic@primer.rs",
            "korisnicko_ime": "ppetrovic",
            "radno_mesto": "HR menadžer",
            "uloga": "hr"
        },
        {
            "ime": "Milan",
            "prezime": "Nikolić",
            "email": "milan.nikolic@primer.rs",
            "korisnicko_ime": "mnikolic",
            "radno_mesto": "Programer",
            "uloga": "zaposleni"
        }
    ]

    for podaci in korisnici:

        novi = Zaposleni(
            ime=podaci["ime"],
            prezime=podaci["prezime"],
            email=podaci["email"],
            korisnicko_ime=podaci["korisnicko_ime"],
            lozinka_hash=generate_password_hash("Test123!"),
            radno_mesto=podaci["radno_mesto"],
            uloga=podaci["uloga"]
        )

        db.session.add(novi)

    db.session.commit()

    print("Uspešno dodata dva korisnika!")