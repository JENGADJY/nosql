"""
API REST — Catalogue de disquaire

Expose 5 endpoints qui font le lien avec les requêtes MongoDB de queries.py.

Usage :
    pip install flask flask-cors pymongo --break-system-packages
    python api.py
    -> API disponible sur http://localhost:5000
"""

from datetime import datetime

from bson import ObjectId
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient

import queries as q

app = Flask(__name__)
CORS(app)  # autorise Streamlit (autre port) à appeler l'API
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


@app.after_request
def add_no_cache_headers(response):
    """Évite les réponses 304 pendant les tests/démo (cache désactivé)."""
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "vinylshop"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


def clean(value):
    """
    Convertit récursivement les types BSON non sérialisables (ObjectId,
    datetime) en types JSON natifs (str), pour que jsonify() fonctionne
    et que le front reçoive du JSON simple (pas de {"$oid": ...} imbriqué).
    """
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value


def json_response(data, status=200):
    response = jsonify(clean(data))
    response.status_code = status
    return response


# ---------------------------------------------------------------------------
# Route racine — liste des endpoints, pratique pour vérifier que l'API tourne
# et pour la démo (évite le 404 quand on ouvre juste localhost:5000)
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    return json_response({
        "message": "API Catalogue Disquaire — endpoints disponibles",
        "endpoints": [
            {"method": "GET", "path": "/api/records?genre=Jazz",
             "description": "Disques par genre"},
            {"method": "GET", "path": "/api/records/top-rated?limit=10",
             "description": "Disques les mieux notés"},
            {"method": "GET", "path": "/api/stores/<store_id>/stock",
             "description": "Stock d'une boutique"},
            {"method": "GET", "path": "/api/stats/genres",
             "description": "Nombre de références par genre"},
            {"method": "GET", "path": "/api/stats/stock-by-store",
             "description": "Stock total par boutique"},
            {"method": "GET", "path": "/api/stores",
             "description": "Liste des boutiques (utilitaire)"},
        ],
    })


# ---------------------------------------------------------------------------
# Endpoint 1 — GET /api/records?genre=Jazz
# Relié à : queries.records_by_genre (besoin #1 : disques par genre)
# ---------------------------------------------------------------------------
@app.route("/api/records", methods=["GET"])
def get_records_by_genre():
    genre = request.args.get("genre")
    if not genre:
        return json_response({"error": "paramètre 'genre' requis"}, status=400)
    results = q.records_by_genre(db, genre)
    return json_response(results)


# ---------------------------------------------------------------------------
# Endpoint 2 — GET /api/records/top-rated?limit=10
# Relié à : queries.top_rated_records (besoin #3 : disques les mieux notés)
# ---------------------------------------------------------------------------
@app.route("/api/records/top-rated", methods=["GET"])
def get_top_rated():
    limit = request.args.get("limit", default=10, type=int)
    results = q.top_rated_records(db, limit)
    return json_response(results)


# ---------------------------------------------------------------------------
# Endpoint 3 — GET /api/stores/<store_id>/stock
# Relié à : queries.stock_by_store (besoin #2 : stock d'une boutique)
# ---------------------------------------------------------------------------
@app.route("/api/stores/<store_id>/stock", methods=["GET"])
def get_store_stock(store_id):
    try:
        oid = ObjectId(store_id)
    except Exception:
        return json_response({"error": "store_id invalide"}, status=400)
    results = q.stock_by_store(db, oid)
    return json_response(results)


# ---------------------------------------------------------------------------
# Endpoint 4 — GET /api/stats/genres
# Relié à : queries.count_records_by_genre (besoin #8 : nb de références/genre)
# ---------------------------------------------------------------------------
@app.route("/api/stats/genres", methods=["GET"])
def get_genre_stats():
    results = q.count_records_by_genre(db)
    return json_response(results)


# ---------------------------------------------------------------------------
# Endpoint 5 — GET /api/stats/stock-by-store
# Relié à : queries.total_stock_by_store (besoin #6 : stock total/boutique)
# ---------------------------------------------------------------------------
@app.route("/api/stats/stock-by-store", methods=["GET"])
def get_stock_by_store():
    results = q.total_stock_by_store(db)
    return json_response(results)


# ---------------------------------------------------------------------------
# Bonus : liste des boutiques (utile pour peupler les selects côté front)
# ---------------------------------------------------------------------------
@app.route("/api/stores", methods=["GET"])
def get_stores():
    return json_response(list(db.stores.find()))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
