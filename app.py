import streamlit as st
import matplotlib.pyplot as plt

from models import cities, dicts
from fetchers import all_jobs
from matcher import evaluation, filter_sort, stats, stats_type
from storage import load, save, delete, generate_csv

st.set_page_config(page_title="IT Job & Internship Matcher RO", layout="wide")

if "raw_jobs" not in st.session_state:
    st.session_state.raw_jobs = all_jobs()

# --- SIDEBAR: Profil și Filtre ---
st.sidebar.title("Profil și Filtre")

selected_skills = st.sidebar.multiselect(
    "Tehnologii cunoscute:",
    options=list(dicts.keys()),
    default=["Python", "Git", "SQL"]
)

selected_city = st.sidebar.selectbox(
    "Oraș / Mod de lucru:",
    options=["Toate"] + list(cities)
)

only_internship = st.sidebar.checkbox("Doar Internship / Junior", value=False)
min_score = st.sidebar.slider("Match Score minim (%):", 0, 100, 0, step=10)
keyword = st.sidebar.text_input("Caută după titlu sau companie:")

if st.sidebar.button("Actualizează lista de anunțuri"):
    st.session_state.raw_jobs = all_jobs()
    st.rerun()

# --- PROCESARE DATE ---
evaluated_jobs = evaluation(st.session_state.raw_jobs, selected_skills)
final_jobs = filter_sort(
    evaluated_jobs,
    city=selected_city,
    internship=only_internship,
    min_s=min_score,
    word=keyword
)

# --- HEADER & METRICI ---
st.title("Aggregator & Matcher — Joburi și Internship-uri IT")
st.write("Platformă de agregare și evaluare a compatibilității pentru oportunități IT din România și Remote.")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Anunțuri găsite", len(final_jobs))
col2.metric("Internship / Junior", len([j for j in final_jobs if j.type == "Internship"]))

avg_score = round(sum(j.match for j in final_jobs) / len(final_jobs), 1) if final_jobs else 0
col3.metric("Match Score Mediu", f"{avg_score}%")
col4.metric("Anunțuri Salvate", len(load()))

# --- TAB-URI ---
tab_jobs, tab_charts, tab_favorites = st.tabs([
    "Anunțuri Potrivite",
    "Analiza Pieței IT",
    "Anunțuri Favorite"
])

with tab_jobs:
    if final_jobs:
        st.download_button(
            label="Exportă rezultatele filtrate (CSV)",
            data=generate_csv(final_jobs),
            file_name="joburi_it_potrivite.csv",
            mime="text/csv"
        )

        for idx, job in enumerate(final_jobs):
            with st.container(border=True):
                st.subheader(f"{job.title} — {job.company}")

                tip_badge = f":green-background[**{job.type}**]" if job.type == "Internship" else f":blue-background[**{job.type}**]"
                st.write(f"{tip_badge} | Oraș: :violet[**{job.city}**] | Match Score: :orange[**{job.match}%**] | Sursă: :gray[**{job.source}**]")

                if job.technology:
                    tech_badges = []
                    green_badges = []
                    red_badges = []

                    for tech in sorted(list(job.technology)):
                        if tech in selected_skills:
                            green_badges.append(f":green-background[**{tech}**]")
                        else:
                            red_badges.append(f":red-background[{tech}]")

                    tech_badges = green_badges + red_badges
                    st.write("**Tehnologii:** " + " ".join(tech_badges))
                else:
                    st.write("**Tehnologii:** :gray[Nespecificate]")

                st.write(job.description[:250] + "...")

                btn_col1, btn_col2, _ = st.columns([1, 1.5, 4])
                with btn_col1:
                    st.link_button("Aplică", job.link, use_container_width=True)
                with btn_col2:
                    if st.button("Salvează la favorite", key=f"fav_{job.id_job}_{idx}", use_container_width=True):
                        if save(job):
                            st.success("Anunț salvat la favorite!")
                        else:
                            st.warning("Anunțul este deja salvat.")

with tab_charts:
    st.subheader("Statistici pe baza anunțurilor agregate")
    if st.session_state.raw_jobs:
        g_col1, g_col2 = st.columns(2)

        with g_col1:
            top_tech = stats(st.session_state.raw_jobs)[:8]
            if top_tech:
                names = [t[0] for t in top_tech]
                values = [t[1] for t in top_tech]
                fig1, ax1 = plt.subplots()
                ax1.barh(names[::-1], values[::-1], color="#2563EB")
                ax1.set_title("Top Tehnologii Cerute")
                ax1.set_xlabel("Număr de anunțuri")
                st.pyplot(fig1)

        with g_col2:
            distribution = stats_type(st.session_state.raw_jobs)
            fig2, ax2 = plt.subplots()
            ax2.pie(
                list(distribution.values()),
                labels=list(distribution.keys()),
                autopct="%1.1f%%",
                startangle=90
            )
            ax2.set_title("Raport Internship vs. Job Standard")
            st.pyplot(fig2)

with tab_favorites:
    st.subheader("Lista anunțurilor salvate")
    favorites_list = load()
    if favorites_list:
        for idx, fav in enumerate(favorites_list):
            with st.container(border=True):
                st.write(f"**{fav.get('title')}** — {fav.get('company')} ({fav.get('city')}) | Match: {fav.get('match')}%")
                
                f_col1, f_col2, _ = st.columns([1, 1, 5])
                with f_col1:
                    st.link_button("Deschide", fav.get("link", "#"), use_container_width=True)
                with f_col2:
                    if st.button("Elimină", key=f"del_{fav.get('id_job', idx)}_{idx}", use_container_width=True):
                        delete(fav.get("id_job"))
                        st.rerun()
    else:
        st.info("Nu ai salvat niciun anunț momentan.")