# traintrack
trainTrack – Sistem za upravljanje obukama zaposlenih

Opis projekta

TrainTrack je web aplikacija namenjena upravljanju obukama zaposlenih unutar jedne kompanije.

Aplikacija omogućava HR službi da kreira obuke, dodaje edukativne materijale i testove znanja, kao i da dodeljuje obuke zaposlenima. Zaposleni putem svog naloga mogu da pristupe dodeljenim obukama, pregledaju materijale, polažu testove i ostvare sertifikat nakon uspešno završene obuke.

Cilj aplikacije je da pojednostavi proces organizacije, sprovođenja i praćenja internih obuka zaposlenih.

Funkcionalnosti:

HR
Prijava na sistem putem korisničkog naloga.
Pregled HR kontrolne table.
Pregled i kreiranje obuka.
Definisanje naziva, opisa, tipa i prolaznog procenta obuke.
Dodavanje edukativnih materijala u PDF i MP4 formatu.
Kreiranje pitanja sa četiri ponuđena odgovora.
Označavanje tačnog odgovora i definisanje broja bodova.
Dodeljivanje obuka zaposlenima.
Definisanje roka za završetak obuke.
Pregled dodeljenih obuka.

Zaposleni
Prijava na sistem putem korisničkog naloga.
Pregled ličnih podataka.
Pregled dodeljenih obuka.
Pristup materijalima za obuku.
Polaganje testa znanja sa vremenskim ograničenjem.
Automatsko izračunavanje ostvarenog procenta uspešnosti.
Provera da li je ostvaren potreban prolazni procenat.
Pregled i štampanje sertifikata nakon uspešno položene obuke.


pip install -r requirements.txt za instalaciju spoljnih biblioteka 

flask --app app run --debug za pokretanje aplikacije
