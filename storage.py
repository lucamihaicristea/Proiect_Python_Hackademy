#storage.py se ocupă de salvare/citire/ștergere în fișierul favorites.json și de exportul în format CSV


import json
import csv
import io
import os

favorites = "favorites.json"

#Încearcă să încarce lista de anunțuri salvate și să o întoarcă sub formă de listă de dicționare Python.
def load():
    if not os.path.exists(favorites):
        return []
    with open(favorites, "r", encoding="utf-8") as file:
        content = file.read()
        if not content.strip():
            return []
        return json.loads(content)

#Adaugă un anunț la favorite (fără duplicate)
#json.dumps(..., indent=4, ensure_ascii=False) formatează JSON-ul (cu indentare 4) și păstrează diacriticele
def save(job):
    favorite = load()
    ids = [item["id_job"] for item in favorite]
    if job.id_job in ids:
        return False

    favorite.append(job.to_dict())
    with open(favorites, "w", encoding="utf-8") as file:
        text_json = json.dumps(favorite, indent=4, ensure_ascii=False)
        file.write(text_json)
    return True

#Șterge un anunț după id_job
def delete(id_job):
    favorite = load()
    favorite_update = [item for item in favorite if item["id_job"] != id_job]
    with open(favorites, "w", encoding="utf-8") as file:
        file.write(json.dumps(favorite_update, indent=4, ensure_ascii=False))


#Creează un fișier text

def generate_csv(lists):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Tip", "Titlu", "Companie", "Oras", "Match Score (%)", "Tehnologii", "Sursa", "Link"])  #Scrie rândul de antet


    #Pentru fiecare job din lists, transformă setul job.technology într-un șir ordonat și scrie un rând cu atributele anunțului.
    for job in lists:
        tech_str = ", ".join(sorted(list(job.technology)))
        writer.writerow([
            job.type,
            job.title,
            job.company,
            job.city,
            job.match,
            tech_str,
            job.source,
            job.link
        ])
