"""
Génère et insère un jeu de données réaliste (mais synthétique) de disquaire
dans MongoDB : collections 'stores' et 'records'.

Usage :
    pip install pymongo faker --break-system-packages
    python generate_data.py
"""

import random
from datetime import datetime, timedelta

from pymongo import MongoClient
from bson import ObjectId
from faker import Faker

fake = Faker("fr_FR")
random.seed(42)

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "vinylshop"

# ---------------------------------------------------------------------------
# 1. Boutiques (collection "stores")
# ---------------------------------------------------------------------------

STORES = [
    {
        "_id": ObjectId(),
        "name": "Le Sillon d'Or",
        "city": "Paris",
        "address": "12 rue des Martyrs, 75009 Paris",
        "specialties": ["Jazz", "Soul", "Funk"],
        "openingHours": {"lun_ven": "11h-19h30", "sam": "10h-20h", "dim": "fermé"},
    },
    {
        "_id": ObjectId(),
        "name": "Vinyl Underground",
        "city": "Paris",
        "address": "45 rue Oberkampf, 75011 Paris",
        "specialties": ["Electro", "Techno", "Hip-Hop"],
        "openingHours": {"lun_ven": "13h-20h", "sam": "12h-20h", "dim": "14h-19h"},
    },
    {
        "_id": ObjectId(),
        "name": "Analog Corner",
        "city": "Lyon",
        "address": "8 rue Saint-Georges, 69005 Lyon",
        "specialties": ["Rock", "Alternative", "Punk"],
        "openingHours": {"lun_ven": "10h-19h", "sam": "10h-19h", "dim": "fermé"},
    },
    {
        "_id": ObjectId(),
        "name": "Groove Merchant",
        "city": "Marseille",
        "address": "22 cours Julien, 13006 Marseille",
        "specialties": ["Reggae", "World", "Jazz"],
        "openingHours": {"lun_ven": "11h-19h", "sam": "11h-19h", "dim": "fermé"},
    },
    {
        "_id": ObjectId(),
        "name": "Disquaire 91",
        "city": "Évry-Courcouronnes",
        "address": "3 place des Terrasses, 91000 Évry-Courcouronnes",
        "specialties": ["Hip-Hop", "R&B", "Pop"],
        "openingHours": {"lun_ven": "11h-19h30", "sam": "10h30-19h30", "dim": "fermé"},
    },
]

# ---------------------------------------------------------------------------
# 2. Catalogue de disques (collection "records")
#    Métadonnées d'albums réels (titre/artiste/année/label/genre) ;
#    pressages, tracklists, avis et stock sont synthétisés pour la démo.
# ---------------------------------------------------------------------------

ALBUMS = [
    ("Kind of Blue", "Miles Davis", ["Jazz", "Modal"], 1959, "Columbia"),
    ("A Love Supreme", "John Coltrane", ["Jazz", "Spiritual Jazz"], 1965, "Impulse!"),
    ("Head Hunters", "Herbie Hancock", ["Jazz-Funk"], 1973, "Columbia"),
    ("What's Going On", "Marvin Gaye", ["Soul"], 1971, "Tamla"),
    ("Innervisions", "Stevie Wonder", ["Soul", "Funk"], 1973, "Tamla"),
    ("Songs in the Key of Life", "Stevie Wonder", ["Soul"], 1976, "Tamla"),
    ("Off the Wall", "Michael Jackson", ["Funk", "Disco"], 1979, "Epic"),
    ("Thriller", "Michael Jackson", ["Pop", "Funk"], 1982, "Epic"),
    ("Discovery", "Daft Punk", ["Electro", "House"], 2001, "Virgin"),
    ("Homework", "Daft Punk", ["House", "Electro"], 1997, "Virgin"),
    ("Selected Ambient Works 85-92", "Aphex Twin", ["Ambient", "IDM"], 1992, "Apollo"),
    ("Music Has the Right to Children", "Boards of Canada", ["IDM", "Electronic"], 1998, "Warp"),
    ("Endtroducing.....", "DJ Shadow", ["Trip-Hop"], 1996, "Mo Wax"),
    ("Illmatic", "Nas", ["Hip-Hop"], 1994, "Columbia"),
    ("The Chronic", "Dr. Dre", ["Hip-Hop", "G-Funk"], 1992, "Death Row"),
    ("Enter the Wu-Tang (36 Chambers)", "Wu-Tang Clan", ["Hip-Hop"], 1993, "Loud"),
    ("Ready to Die", "The Notorious B.I.G.", ["Hip-Hop"], 1994, "Bad Boy"),
    ("OK Computer", "Radiohead", ["Alternative Rock"], 1997, "Parlophone"),
    ("In Rainbows", "Radiohead", ["Alternative Rock"], 2007, "XL"),
    ("Nevermind", "Nirvana", ["Grunge", "Rock"], 1991, "DGC"),
    ("The Dark Side of the Moon", "Pink Floyd", ["Progressive Rock"], 1973, "Harvest"),
    ("Rumours", "Fleetwood Mac", ["Rock", "Pop"], 1977, "Warner Bros"),
    ("Legend", "Bob Marley & The Wailers", ["Reggae"], 1984, "Island"),
    ("Exodus", "Bob Marley & The Wailers", ["Reggae"], 1977, "Island"),
    ("Buena Vista Social Club", "Buena Vista Social Club", ["World", "Son Cubano"], 1997, "World Circuit"),
    ("Blue Train", "John Coltrane", ["Jazz", "Hard Bop"], 1957, "Blue Note"),
    ("Random Access Memories", "Daft Punk", ["Disco", "Electro"], 2013, "Columbia"),
    ("Currents", "Tame Impala", ["Psychedelic Pop"], 2015, "Modular"),
    ("Blonde", "Frank Ocean", ["R&B", "Alternative"], 2016, "Boys Don't Cry"),
    ("To Pimp a Butterfly", "Kendrick Lamar", ["Hip-Hop", "Jazz Rap"], 2015, "TDE"),
]

REVIEW_TEXTS_POS = [
    "Pressage impeccable, aucun souffle.",
    "Un classique indispensable dans toute collection.",
    "Le son analogique fait toute la différence ici.",
    "Excellent état, livraison rapide, très content.",
    "La qualité audio est largement supérieure au CD.",
]
REVIEW_TEXTS_NEUTRAL = [
    "Correct sans plus, quelques légers sauts sur la face B.",
    "Pochette un peu abîmée mais le disque joue bien.",
    "Bon album mais pas le meilleur pressage disponible.",
]
USERNAMES = ["vinylhead92", "grooveseeker", "essonne_digger", "waxpoetic",
             "shellac_lover", "crate_digger_91", "analog_kid", "deepcuts_paris"]


def make_tracklist(n_tracks: int) -> list[dict]:
    tracks = []
    n_side_a = (n_tracks + 1) // 2
    for i in range(n_tracks):
        side = "A" if i < n_side_a else "B"
        minutes = random.randint(2, 8)
        seconds = random.randint(0, 59)
        tracks.append({
            "side": side,
            "position": (i % n_side_a) + 1,
            "title": fake.sentence(nb_words=3).rstrip("."),
            "duration": f"{minutes}:{seconds:02d}",
        })
    return tracks


def make_pressings(year: int) -> list[dict]:
    n = random.randint(1, 3)
    pressings = []
    countries = ["US", "UK", "FR", "DE", "JP"]
    conditions = ["Mint", "Near Mint", "VG+", "VG", "Good"]
    for _ in range(n):
        pressings.append({
            "year": year if random.random() < 0.5 else year + random.randint(1, 15),
            "country": random.choice(countries),
            "condition": random.choice(conditions),
            "price": round(random.uniform(18.0, 65.0), 2),
        })
    return pressings


def make_reviews() -> list[dict]:
    n = random.randint(0, 5)
    reviews = []
    now = datetime.utcnow()
    for _ in range(n):
        pool = REVIEW_TEXTS_POS if random.random() < 0.7 else REVIEW_TEXTS_NEUTRAL
        reviews.append({
            "user": random.choice(USERNAMES),
            "rating": random.randint(3, 5) if pool is REVIEW_TEXTS_POS else random.randint(2, 4),
            "text": random.choice(pool),
            "date": now - timedelta(days=random.randint(1, 900)),
        })
    # tri du plus récent au plus ancien, comme dans le TP restaurants
    reviews.sort(key=lambda r: r["date"], reverse=True)
    return reviews


def build_records(store_ids: list[ObjectId]) -> list[dict]:
    records = []
    for title, artist, genres, year, label in ALBUMS:
        n_tracks = random.randint(6, 12)
        stock_qty = random.choice([0, 0, 1, 2, 3, 4, 5, 8])
        records.append({
            "title": title,
            "artist": artist,
            "genre": genres,
            "format": random.choice(["LP", "LP", "LP", "12\"", "7\""]),
            "releaseYear": year,
            "label": label,
            "storeId": random.choice(store_ids),
            "pressings": make_pressings(year),
            "tracklist": make_tracklist(n_tracks),
            "reviews": make_reviews(),
            "stock": {
                "quantity": stock_qty,
                "binLocation": f"Bac {random.randint(1, 20)}",
            },
        })
    return records


def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    db.stores.drop()
    db.records.drop()

    db.stores.insert_many(STORES)
    store_ids = [s["_id"] for s in STORES]

    records = build_records(store_ids)
    db.records.insert_many(records)

    print(f"Insérés : {db.stores.count_documents({})} boutiques, "
          f"{db.records.count_documents({})} disques.")
    print(f"Base : {DB_NAME}  |  Collections : stores, records")


if __name__ == "__main__":
    main()
