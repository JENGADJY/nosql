"""
15 requêtes MongoDB (pymongo) répondant aux besoins utilisateurs du projet.
Chaque fonction prend une db pymongo et retourne une liste de résultats
(déjà convertie en liste pour un affichage facile côté Streamlit / pandas).
"""


# 1. Vinyles d'un genre donné (needs #1)
def records_by_genre(db, genre: str):
    return list(db.records.find({"genre": genre}))


# 2. Stock disponible dans une boutique précise (needs #2)
def stock_by_store(db, store_id):
    return list(db.records.find(
        {"storeId": store_id, "stock.quantity": {"$gt": 0}},
        {"title": 1, "artist": 1, "stock": 1, "_id": 0},
    ))


# 3. Disques les mieux notés (needs #3)
def top_rated_records(db, limit: int = 10):
    return list(db.records.aggregate([
        {"$unwind": "$reviews"},
        {"$group": {
            "_id": {"title": "$title", "artist": "$artist"},
            "avgRating": {"$avg": "$reviews.rating"},
            "nbReviews": {"$sum": 1},
        }},
        {"$match": {"nbReviews": {"$gte": 1}}},
        {"$sort": {"avgRating": -1, "nbReviews": -1}},
        {"$limit": limit},
    ]))


# 4. Disques jamais commentés (needs #4)
def records_without_reviews(db):
    return list(db.records.find(
        {"$or": [{"reviews": {"$exists": False}}, {"reviews": {"$size": 0}}]},
        {"title": 1, "artist": 1, "_id": 0},
    ))


# 5. Pressages les moins chers pour un même album (needs #5)
def cheapest_pressing(db, title: str):
    return list(db.records.aggregate([
        {"$match": {"title": title}},
        {"$unwind": "$pressings"},
        {"$sort": {"pressings.price": 1}},
        {"$limit": 1},
        {"$project": {"title": 1, "artist": 1, "pressings": 1, "_id": 0}},
    ]))


# 6. Stock total par boutique (needs #6)
def total_stock_by_store(db):
    return list(db.records.aggregate([
        {"$group": {
            "_id": "$storeId",
            "totalUnits": {"$sum": "$stock.quantity"},
            "nbReferences": {"$sum": 1},
        }},
        {"$lookup": {
            "from": "stores",
            "localField": "_id",
            "foreignField": "_id",
            "as": "store",
        }},
        {"$unwind": "$store"},
        {"$project": {
            "_id": 0,
            "store": "$store.name",
            "city": "$store.city",
            "totalUnits": 1,
            "nbReferences": 1,
        }},
        {"$sort": {"totalUnits": -1}},
    ]))


# 7. Recherche d'un morceau précis dans les tracklists (needs #7)
def search_track(db, keyword: str):
    return list(db.records.find(
        {"tracklist.title": {"$regex": keyword, "$options": "i"}},
        {"title": 1, "artist": 1, "tracklist.$": 1, "_id": 0},
    ))


# 8. Nombre de références par genre (needs #8)
def count_records_by_genre(db):
    return list(db.records.aggregate([
        {"$unwind": "$genre"},
        {"$group": {"_id": "$genre", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]))


# 9. Filtrage par décennie de sortie (needs #9)
def records_by_decade(db, decade_start: int):
    return list(db.records.find(
        {"releaseYear": {"$gte": decade_start, "$lt": decade_start + 10}},
        {"title": 1, "artist": 1, "releaseYear": 1, "_id": 0},
    ))


# 10. Pressages rares (un seul exemplaire tous magasins confondus) (needs #10)
def rare_pressings(db):
    return list(db.records.aggregate([
        {"$project": {
            "title": 1, "artist": 1,
            "nbPressings": {"$size": "$pressings"},
        }},
        {"$match": {"nbPressings": 1}},
    ]))


# 11. Avis les plus récents (needs #11)
def most_recent_reviews(db, limit: int = 10):
    return list(db.records.aggregate([
        {"$unwind": "$reviews"},
        {"$sort": {"reviews.date": -1}},
        {"$limit": limit},
        {"$project": {
            "_id": 0, "title": 1, "artist": 1,
            "review": "$reviews",
        }},
    ]))


# 12. Comparaison des spécialités (genres forts) entre boutiques (needs #12)
def genre_strength_by_store(db):
    return list(db.records.aggregate([
        {"$unwind": "$genre"},
        {"$group": {
            "_id": {"storeId": "$storeId", "genre": "$genre"},
            "count": {"$sum": 1},
        }},
        {"$sort": {"_id.storeId": 1, "count": -1}},
        {"$lookup": {
            "from": "stores",
            "localField": "_id.storeId",
            "foreignField": "_id",
            "as": "store",
        }},
        {"$unwind": "$store"},
        {"$project": {
            "_id": 0, "store": "$store.name",
            "genre": "$_id.genre", "count": 1,
        }},
    ]))


# 13. Labels les plus représentés (needs #13)
def top_labels(db, limit: int = 10):
    return list(db.records.aggregate([
        {"$group": {"_id": "$label", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": limit},
    ]))


# 14. Disques en rupture de stock (needs #14)
def out_of_stock(db):
    return list(db.records.find(
        {"stock.quantity": 0},
        {"title": 1, "artist": 1, "storeId": 1, "_id": 0},
    ))


# 15. Durée moyenne des morceaux par genre (needs #15)
def avg_track_duration_by_genre(db):
    return list(db.records.aggregate([
        {"$unwind": "$genre"},
        {"$unwind": "$tracklist"},
        {"$project": {
            "genre": 1,
            "durationSeconds": {
                "$add": [
                    {"$multiply": [
                        {"$toInt": {"$arrayElemAt":
                            [{"$split": ["$tracklist.duration", ":"]}, 0]}},
                        60,
                    ]},
                    {"$toInt": {"$arrayElemAt":
                        [{"$split": ["$tracklist.duration", ":"]}, 1]}},
                ]
            },
        }},
        {"$group": {
            "_id": "$genre",
            "avgDurationSeconds": {"$avg": "$durationSeconds"},
        }},
        {"$sort": {"avgDurationSeconds": -1}},
    ]))
