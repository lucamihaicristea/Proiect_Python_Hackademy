#calcularea scorului de potrivire pentru fiecare job din lista de joburi
#primeste lista de obiecte Job / Internship si skils
#defineste o functie interna care modifică atributul job.match direct pe obiect și întoarce același job
# map aplică update pe fiecare element din lists, iar apoi list o transformă în listă normala
def evaluation(lists, skills):
    def update(job):
        job.matching_score(skills)
        return job

    return list(map(update, lists))


#filter_sort ia o listă de anunțuri deja evaluate (lists) și îți întoarce doar anunțurile care respectă toate filtrele active, ordonate de la cel mai mare scor de potrivire (match) la cel mai mic.
#criteria întoarce True dacă anunțul trece de toate condițiile active, sau False dacă trebuie eliminat
#list(filter(criteria, lists)) păstrează doar anunțurile pentru care criteria(job) a întors True
#sorted(filter_job, key=lambda j: j.match, reverse=True): Sortează lista filtrată după j.match (key=lambda j: j.match), de la cel mai mare scor la cel mai mic (reverse=True
def filter_sort( lists, city, internship, min_s, word=""):
    def criteria(job):
        if city != "Toate" and city.lower() not in job.city.lower():
            return False
        if internship and job.type != "Internship":
            return False
        if job.match < min_s:
            return False
        if word:
            w = word.lower().strip()
            if w not in job.title.lower() and w not in job.company.lower():
                return False
        return True

    filter_job = list(filter(criteria, lists))

    sort_job = sorted(filter_job, key=lambda j: j.match, reverse=True)
    return sort_job


#Numără în câte anunțuri apare fiecare tehnologie din job.technology
#freq.items() transformă dicționarul în perechi (tehnologie, numar)
#sorted(..., key=lambda pair: pair[1], reverse=True) le sortează descrescător după număr (pair[1]). 
def stats(lists):
    freq = {}
    for job in lists:
        for tech in job.technology:
            if tech in freq:
                freq[tech] += 1
            else:
                freq[tech] = 1
    return sorted(freq.items(), key=lambda pair: pair[1], reverse=True)



#Numără câte anunțuri au j.type == "Internship" și câte au j.type == "Job"
#întoarce un dicționar gata de folosit
def stats_type(lists):
    nr_internship = len([j for j in lists if j.type == "Internship"])
    nr_job = len([j for j in lists if j.type == "Job"])
    return {"Internship / Junior": nr_internship, "Job Standard": nr_job}