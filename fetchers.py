import requests
from bs4 import BeautifulSoup
from models import Job, Internship, clean

keywords = ("intern", "internship", "junior", "jr", "entry", "trainee", "practică", "practica", "student")
def is_internship(title, description=""):
    text = (title + " " + description[:200]).lower()
    for w in keywords:
        if w in text:
            return True
    return False


def the_city(location):
    if not location:
        return "Remote"
    loc = location.lower()
    if "bucharest" in loc or "bucuresti" in loc or "bucurești" in loc:
        return "București"
    if "cluj" in loc:
        return "Cluj-Napoca"
    if "iasi" in loc or "iași" in loc:
        return "Iași"
    if "timisoara" in loc or "timișoara" in loc:
        return "Timișoara"
    if "brasov" in loc or "brașov" in loc:
        return "Brașov"
    if "romania" in loc or "românia" in loc:
        return "România (Remote / Hybrid)"
    return "Remote"


def create_object(id_job, title, company, city, description, link, source):
    if is_internship(title, description):
        return Internship(id_job, title, company, city, description, link, source)
    return Job(id_job, title, company, city, description, link, source)


def fetch_remote(limit=80):
    url = "https://remotive.com/api/remote-jobs?category=software-dev"
    lists = []
    response = requests.get( url )
    if response.status_code == 200:
        data = response.json()
        ads = data["jobs"] if "jobs" in data else []
        for i in ads:
            region = (i["candidate_required_location"] or "").lower()
            regions = [k for k in ("worldwide", "europe", "romania", "anywhere", "emea") if k in region]
            if len(regions) > 0:
                cities = the_city(region)
                obj = create_object(
                    id_job=f"rem_{i.get('id')}",
                    title=i.get("title"),
                    company=i.get("company_name"),
                    city=cities,
                    description=i.get("description"),
                    link=i.get("url"),
                    source="Remotive API"
                    )
                
                lists.append(obj)
                if len(lists) >= limit:
                    break
    return lists


def fetch_arbeitnow(limit=80):
    url = "https://www.arbeitnow.com/api/job-board-api"
    lists = []
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        ads = data.get("data")
        for i in ads:
            title = i.get("title")
            words = ("developer", "engineer", "python", "software", "intern", "data", "security")
            matches = [k for k in words if k in title.lower()]
            if len( matches ) > 0:
                cities = "Remote" if i.get("remote") else the_city(i.get("location", ""))
                obj = create_object(
                    id_job=f"arb_{i.get('slug')[:20]}",
                    title=title,
                    company=i.get("company_name", "Tech Company"),
                    city=cities,
                    description=i.get("description"),
                    link=i.get("url", "https://www.arbeitnow.com"),
                    source="Arbeitnow API"
                )

                lists.append(obj)
                if len(lists) >= limit:
                    break
    return lists


def scrape_rss_weworkremotely(limit=80):
    url = "https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss"
    lists = []
    #headers = {"User-Agent": "Mozilla/5.0"} ,headers=headers
    response = requests.get(url, timeout=8)
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, "html.parser")
        items = soup.find_all("item")
        idx = 0
        for i in items[:limit]:
            f_title = i.find("title").text
            link = i.find("link").text
            desc = i.find("description").text
            if ":" in f_title:
                company, title = f_title.split(":", 1)
            else:
                company, title = "WWR Partner", f_title

            obj = create_object(
                id_job=f"wwr_{idx}",
                title=title,
                company=company,
                city="Remote",
                description=desc,
                link=link,
                source="WWR RSS (BeautifulSoup)"
                )
            lists.append(obj)
            idx += 1

    return lists


def fetch_peviitor_ro(limit=200):
    queries = ("developer", "software", "python", "java", "intern", "data", "security")
    lists = []
    seen_urls = []
    idx = 0

    for q in queries:
        url = f"https://api.peviitor.ro/v1/search/?q={q}"
        response = requests.get(url, timeout=8)
        if response.status_code == 200:
            data = response.json()
            ads = data["response"]["docs"] if "response" in data else []

            for i in ads:
                link = i.get("url", "")
                if link != "" and link not in seen_urls:
                    seen_urls.append(link)

                    title = i.get("title", "IT Developer")
                    company = i.get("company", "Companie IT România")

                    raw_loc = []
                    if i.get("city"):
                        raw_loc = raw_loc + i.get("city")
                    if i.get("location"):
                        raw_loc = raw_loc + i.get("location")
                    loc_str = ", ".join(raw_loc)
                    city = the_city(loc_str)

                    desc = f"{title} - {company} ({loc_str})."
                    if i.get("tags"):
                        desc = desc + " Tehnologii: " + ", ".join(i.get("tags"))
                    if i.get("workmode"):
                        desc = desc + " Mod de lucru: " + i.get("workmode")

                    obj = create_object(
                        id_job=f"pvr_{idx}",
                        title=title,
                        company=company,
                        city=city,
                        description=desc,
                        link=link,
                        source="PeViitor.ro API"
                    )
                    lists.append(obj)
                    idx += 1

                if len(lists) >= limit:
                    break

        if len(lists) >= limit:
            break

    return lists


def all_jobs():
    all_lists = []
    all_lists = fetch_remote(limit=30) + fetch_arbeitnow(limit=30) + scrape_rss_weworkremotely(limit=30) + fetch_peviitor_ro(limit=150)
    return all_lists