"""
API REST — Catalogue de disquaire

Expose 5 endpoints qui font le lien avec les requêtes MongoDB de queries.py.

Usage :
    pip install flask flask-cors pymongo --break-system-packages
    python api.py
    -> API disponible sur http://localhost:5000
"""

from bson import ObjectId, json_util
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient

import queries as q

app = Flask(__name__)
CORS(app)  # autorise Streamlit (autre port) à appeler l'API

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "vinylshop"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


def to_json(data):
    """Sérialise proprement les ObjectId / dates Mongo en JSON."""
    return json_util.loads(json_util.dumps(data))


# ---------------------------------------------------------------------------
# Endpoint 1 — GET /api/records?genre=Jazz
# Relié à : queries.records_by_genre (besoin #1 : disques par genre)
# ---------------------------------------------------------------------------
@app.route("/api/records", methods=["GET"])
def get_records_by_genre():
    genre = request.args.get("genre")
    if not genre:
        return jsonify({"error": "paramètre 'genre' requis"}), 400
    results = q.records_by_genre(db, genre)
    return jsonify(to_json(results))


# ---------------------------------------------------------------------------
# Endpoint 2 — GET /api/records/top-rated?limit=10
# Relié à : queries.top_rated_records (besoin #3 : disques les mieux notés)
# ---------------------------------------------------------------------------
@app.route("/api/records/top-rated", methods=["GET"])
def get_top_rated():
    limit = request.args.get("limit", default=10, type=int)
    results = q.top_rated_records(db, limit)
    return jsonify(to_json(results))


# ---------------------------------------------------------------------------
# Endpoint 3 — GET /api/stores/<store_id>/stock
# Relié à : queries.stock_by_store (besoin #2 : stock d'une boutique)
# ---------------------------------------------------------------------------
@app.route("/api/stores/<store_id>/stock", methods=["GET"])
def get_store_stock(store_id):
    try:
        oid = ObjectId(store_id)
    except Exception:
        return jsonify({"error": "store_id invalide"}), 400
    results = q.stock_by_store(db, oid)
    return jsonify(to_json(results))


# ---------------------------------------------------------------------------
# Endpoint 4 — GET /api/stats/genres
# Relié à : queries.count_records_by_genre (besoin #8 : nb de références/genre)
# ---------------------------------------------------------------------------
@app.route("/api/stats/genres", methods=["GET"])
def get_genre_stats():
    results = q.count_records_by_genre(db)
    return jsonify(to_json(results))


# ---------------------------------------------------------------------------
# Endpoint 5 — GET /api/stats/stock-by-store
# Relié à : queries.total_stock_by_store (besoin #6 : stock total/boutique)
# ---------------------------------------------------------------------------
@app.route("/api/stats/stock-by-store", methods=["GET"])
def get_stock_by_store():
    results = q.total_stock_by_store(db)
    return jsonify(to_json(results))


# ---------------------------------------------------------------------------
# Bonus : liste des boutiques (utile pour peupler les selects côté front)
# ---------------------------------------------------------------------------
@app.route("/api/stores", methods=["GET"])
def get_stores():
    return jsonify(to_json(list(db.stores.find())))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
