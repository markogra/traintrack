from flask import Flask, render_template, request, redirect, url_for
from sqlalchemy import URL
from models import db, Zaposleni


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
  "mysql+pymysql",
  username="root",
  password="",
  host="127.0.0.1",
  port=3306,
  database="traintrack",
  query={"charset":"utf8mb4"}
)

db.init_app(app)



@app.route("/")
def pocetna():
  return render_template("pocetna.html")


@app.route("/zaposleni")
def zaposleni():
  upit = db.select(Zaposleni).order_by(Zaposleni.prezime.asc(), Zaposleni.ime.asc())
  svi_zaposleni = db.session.scalars(upit).all()
  return render_template("zaposleni.html", zaposleni=svi_zaposleni)
