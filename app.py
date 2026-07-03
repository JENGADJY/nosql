"""
App Streamlit — Catalogue de disquaire (MongoDB)

Usage :
    pip install streamlit pymongo pandas --break-system-packages
    streamlit run app.py
"""

import pandas as pd
import requests
import streamlit as st
from pymongo import MongoClient

import queries as q

st.set_page_config(page_title="Catalogue Disquaire", page_icon="🎵", layout="wide")

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "vinylshop"
API_BASE_URL = "http://localhost:5000"

# Requêtes exposées via l'API REST (api.py) plutôt qu'en accès direct à Mongo.
# Les 10 autres requêtes restent en accès direct (queries.py) : le prof a
# demandé 5 endpoints max, pas 15.
API_BACKED_KEYS = {"genre", "store_stock", "top_rated", "count_genre", "stock_by_store"}


@st.cache_resource
def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]


db = get_db()

st.title("🎵 Catalogue de disquaire — MongoDB")
st.caption(f"Base : `{DB_NAME}` · Collections : `records`, `stores`")

# Barre latérale : liste des requêtes disponibles
QUERY_LABELS = {
    "1. Disques par genre": "genre",
    "2. Stock d'une boutique": "store_stock",
    "3. Disques les mieux notés": "top_rated",
    "4. Disques jamais commentés": "no_reviews",
    "5. Pressage le moins cher d'un album": "cheapest",
    "6. Stock total par boutique": "stock_by_store",
    "7. Recherche d'un morceau": "search_track",
    "8. Nombre de références par genre": "count_genre",
    "9. Disques par décennie": "by_decade",
    "10. Pressages rares": "rare",
    "11. Avis les plus récents": "recent_reviews",
    "12. Genres forts par boutique": "genre_by_store",
    "13. Labels les plus représentés": "top_labels",
    "14. Ruptures de stock": "out_of_stock",
    "15. Durée moyenne par genre": "avg_duration",
}

choice = st.sidebar.radio("Choisir une requête", list(QUERY_LABELS.keys()))
key = QUERY_LABELS[choice]

st.subheader(choice)
if key in API_BACKED_KEYS:
    st.caption("🔌 Cette requête passe par l'API REST (api.py)")
else:
    st.caption("🗄️ Accès direct MongoDB (queries.py)")

# --- Dispatch vers la bonne requête, avec ses éventuels paramètres -----------

if key == "genre":
    genres = sorted({g for r in db.records.find({}, {"genre": 1})
                      for g in r.get("genre", [])})
    genre = st.selectbox("Genre", genres)
    if genre:
        resp = requests.get(f"{API_BASE_URL}/api/records", params={"genre": genre})
        results = resp.json()
        st.dataframe(pd.DataFrame(results).drop(columns=["_id"], errors="ignore"))

elif key == "store_stock":
    stores = {s["name"]: str(s["_id"]) for s in db.stores.find()}
    store_name = st.selectbox("Boutique", list(stores.keys()))
    if store_name:
        resp = requests.get(f"{API_BASE_URL}/api/stores/{stores[store_name]}/stock")
        results = resp.json()
        st.dataframe(pd.DataFrame(results))

elif key == "top_rated":
    limit = st.slider("Nombre de résultats", 1, 20, 10)
    resp = requests.get(f"{API_BASE_URL}/api/records/top-rated", params={"limit": limit})
    results = resp.json()
    df = pd.DataFrame([
        {"Titre": r["_id"]["title"], "Artiste": r["_id"]["artist"],
         "Note moyenne": round(r["avgRating"], 2), "Nb avis": r["nbReviews"]}
        for r in results
    ])
    st.dataframe(df)

elif key == "no_reviews":
    results = q.records_without_reviews(db)
    st.dataframe(pd.DataFrame(results))

elif key == "cheapest":
    titles = sorted({r["title"] for r in db.records.find({}, {"title": 1})})
    title = st.selectbox("Album", titles)
    if title:
        results = q.cheapest_pressing(db, title)
        st.dataframe(pd.DataFrame(results))

elif key == "stock_by_store":
    resp = requests.get(f"{API_BASE_URL}/api/stats/stock-by-store")
    results = resp.json()
    st.dataframe(pd.DataFrame(results))
    if results:
        st.bar_chart(pd.DataFrame(results).set_index("store")["totalUnits"])

elif key == "search_track":
    keyword = st.text_input("Mot-clé dans le titre du morceau")
    if keyword:
        results = q.search_track(db, keyword)
        st.dataframe(pd.DataFrame(results))

elif key == "count_genre":
    resp = requests.get(f"{API_BASE_URL}/api/stats/genres")
    results = resp.json()
    df = pd.DataFrame(results).rename(columns={"_id": "genre"})
    st.dataframe(df)
    if not df.empty:
        st.bar_chart(df.set_index("genre")["count"])

elif key == "by_decade":
    decade = st.selectbox("Décennie", [1950, 1960, 1970, 1980, 1990, 2000, 2010])
    results = q.records_by_decade(db, decade)
    st.dataframe(pd.DataFrame(results))

elif key == "rare":
    results = q.rare_pressings(db)
    st.dataframe(pd.DataFrame(results))

elif key == "recent_reviews":
    limit = st.slider("Nombre d'avis", 1, 20, 10)
    results = q.most_recent_reviews(db, limit)
    rows = [
        {"Titre": r["title"], "Artiste": r["artist"],
         "Utilisateur": r["review"]["user"], "Note": r["review"]["rating"],
         "Commentaire": r["review"]["text"], "Date": r["review"]["date"]}
        for r in results
    ]
    st.dataframe(pd.DataFrame(rows))

elif key == "genre_by_store":
    results = q.genre_strength_by_store(db)
    st.dataframe(pd.DataFrame(results))

elif key == "top_labels":
    limit = st.slider("Nombre de labels", 1, 20, 10)
    results = q.top_labels(db, limit)
    df = pd.DataFrame(results).rename(columns={"_id": "label"})
    st.dataframe(df)
    if not df.empty:
        st.bar_chart(df.set_index("label")["count"])

elif key == "out_of_stock":
    results = q.out_of_stock(db)
    st.dataframe(pd.DataFrame(results))

elif key == "avg_duration":
    results = q.avg_track_duration_by_genre(db)
    df = pd.DataFrame(results).rename(columns={"_id": "genre"})
    if not df.empty:
        df["avgDurationMinSec"] = df["avgDurationSeconds"].apply(
            lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
        )
    st.dataframe(df)
