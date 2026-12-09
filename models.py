#definește constantele de bază (cities, dicts), o funcție de curățare a textului (clean) și cele două clase Job și Internship (unde Internship moștenește din Job)

from bs4 import BeautifulSoup

cities = ("București", "Cluj-Napoca", "Iași", "Timișoara", "Brașov", "Remote")

dicts = {
    "Python": ["python", "django", "flask", "fastapi"],
    "C/C++": ["c++", "c/c++", "embedded"],
    "Java": ["java", "spring"],
    "JavaScript": ["javascript", "js", "node", "react", "angular", "vue"],
    "SQL": ["sql", "mysql", "postgresql", "oracle", "database"],
    "Git": ["git", "github", "gitlab"],
    "Linux": ["linux", "ubuntu", "bash"],
    "Docker": ["docker", "kubernetes", "ci/cd"],
    "HTML/CSS": ["html", "css", "tailwind"],
    "Cybersecurity": ["security", "cyber", "pentest", "network", "soc"],
    "Cloud (AWS/Azure)": ["aws", "azure", "gcp", "cloud"],
    "Data / AI": ["machine learning", "ai", "pandas", "numpy", "pytorch", "tensorflow"],
    "C# / .NET": ["c#", ".net", "dotnet", "asp.net"],
    "Networking": ["network", "networking", "tcp/ip", "dns", "vpn", "cisco"],
    "Mobile (iOS/Android)": ["android", "ios", "swift", "kotlin", "flutter", "react native"],
    "Go / Rust": ["golang", "rust"]
}


#BeautifulSoup(text, "html.parser") și .get_text(separator=" ") transformă textul HTML într-un text curat, fără tag-uri
# iar " ".join(...split()) elimină spațiile multiple și le înlocuiește cu un singur spațiu.
def clean(text):
    if not text:
        return ""
    soup = BeautifulSoup(text, "html.parser")
    clean_t = soup.get_text(separator=" ")
    return " ".join(clean_t.split())


class Job:
    def __init__(self, id_job, title, company, city, description, link, source):
        self.id_job = str(id_job)
        self.title = title.strip()
        self.company = company.strip()
        if city:
            self.city = city.strip()
        else:
            self.city = "Remote"
        self.description = clean(description)
        self.link = link
        self.source = source
        self.type = "Job"
        self.technology = self.knowledge()
        self.match = 0.0

    #Detectarea tehnologiilor cerute în anunț
    def knowledge(self):
        found = set()
        text = (self.title + " " + self.description).lower()

        for name, synonyms in dicts.items():
            for c in synonyms:
                if c in text:
                    found.add( name )
                    break
        return found

    #Calculul procentului de potrivire
    def matching_score(self, skills ):
        if not skills:
            self.match = 0.0
            return self.match

        skill = set(skills)
        common = self.technology.intersection( skill )

        if len(self.technology) > 0:
            score = (len(common) / len(self.technology)) * 100
            self.match = int(score * 10 ) / 10
        else:
            self.match = 0.0

        return self.match


    #Transformă obiectul Job într-un dicționar necesar pentru salvarea în JSON
    def to_dict(self):
        return {
            "id_job": self.id_job,
            "title": self.title,
            "company": self.company,
            "city": self.city,
            "description": self.description[:300] + "...",
            "link": self.link,
            "source": self.source,
            "type": self.type,
            "technology": list(self.technology),
            "match": self.match
        }


   #Cum se afișează obiectul ca text
    def __str__(self):
        return f"[{self.type}] {self.title} @ {self.company} ({self.city}) - Match: {self.match}%"
    
    #Permite compararea job1 > job2 după self.match
    def __gt__(self, other):
        return self.match > other.match

    #Verifică egalitatea a două anunțuri
    def __eq__(self, other ):
        if type(other) != Job and type(other) != Internship:
            return False
        return self.id_job == other.id_job

#subclasă a lui Job
class Internship(Job):
    def __init__(self, id_job, title, company, city, description, link, source, level="Entry-Level / Internship"):
        super().__init__(id_job, title, company, city, description, link, source)
        self.type = "Internship"
        self.level = level

    def to_dict(self):
        data = super().to_dict()
        data["level"] = self.level
        return data

    def __str__(self):
        return f"[INTERNSHIP] {self.title} @ {self.company} ({self.city}) - Match: {self.match}%"