# Aggregator & Matcher — Joburi și Internship-uri IT

Aplicație web dezvoltată în Python și **Streamlit** care agregă automat oportunități IT (joburi și internship-uri) din România și Remote din multiple surse publice și calculează un **Match Score** personalizat în funcție de tehnologiile cunoscute de utilizator.

---

## Funcționalități Principale

* **Agregare Multi-Sursă:** Colectează anunțuri în timp real din 4 surse diferite (API-uri JSON și feed-uri RSS):
  * **PeViitor.ro API** (joburi și internship-uri IT din România)
  * **Remotive API** (oportunități remote în zona *Software Development* / EMEA / Worldwide)
  * **Arbeitnow API** (anunțuri tech filtrabile după cuvinte-cheie)
  * **WeWorkRemotely RSS** (parsing XML/HTML cu `BeautifulSoup`)
* **Clasificare Automată (Job vs. Internship):** Detectează automat rolurile de tip *Internship / Junior / Entry-Level / Practică* pe baza cuvintelor-cheie din titlu și descriere.
* **Sistem de Matching & Scoring:** Extrage tehnologiile cerute din fiecare anunț (Python, C/C++, Java, JavaScript, SQL, Linux, Docker, Cybersecurity, Cloud etc.) și calculează procentul de compatibilitate cu skill-urile selectate de utilizator.
* **Filtrare și Sortare Dinamică:** Permite filtrarea după oraș (*București, Cluj-Napoca, Iași, Timișoara, Brașov, Remote*), tipul poziției (doar Internship/Junior), scorul minim de potrivire și cuvinte-cheie în titlu sau companie.
* **Vizualizarea Pieței IT:** Generează grafice (`Matplotlib`) cu topul celor mai cerute tehnologii și distribuția dintre pozițiile de tip Internship și Job Standard.
* **Salvare Favorite & Export CSV:** Permite salvarea anunțurilor de interes într-un fișier local (`favorites.json`) și exportarea rezultatelor filtrate în format `.csv`.

---

## Arhitectura Proiectului

```text
Proiect_Python_Hackademy/
├── app.py           # Interfața grafică (Streamlit), filtrele din sidebar, metrici și tab-uri
├── fetchers.py      # Colectarea și normalizarea datelor din API-uri și RSS (requests, BeautifulSoup)
├── models.py        # Modelele OOP (Job, Internship), curățarea HTML și detecția tehnologiilor
├── matcher.py       # Calculul Match Score-ului, filtrarea, sortarea și agregarea statisticilor
├── storage.py       # Persistența anunțurilor favorite (JSON) și generarea fișierelor CSV
├── favorites.json   # Fișier generat local pentru stocarea anunțurilor salvate
├── requirements.txt # Fișier ce contine toate modulele necesare
└── README.md        # Documentația proiectului
```

**Instalare și Rulare Locală**

1. Clonează repository-ul:
```bash
git clone git@github.com:lucamihaicristea/Proiect_Python_Hackademy.git
cd Proiect_Python_Hackademy
```
2. Instalează modulele necesare:
```bash
pip install -r requirements.txt
```
3. Pornește aplicația:
```bash
streamlit run app.py
```


