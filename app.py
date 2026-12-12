import os
from flask import Flask, jsonify, request

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

app = Flask(__name__)

BOOKS = [
    {"id": 1, "title": "Абай жолы", "author": "Мухтар Ауэзов", "year": 1942, "available": True},
    {"id": 2, "title": "Кочевники", "author": "Ильяс Есенберлин", "year": 1976, "available": False},
    {"id": 3, "title": "Мастер и Маргарита", "author": "Михаил Булгаков", "year": 1967, "available": True},
    {"id": 4, "title": "Изучаем Python", "author": "Марк Лутц", "year": 2019, "available": True},
    {"id": 5, "title": "Облачные вычисления", "author": "Томас Эрл", "year": 2013, "available": True},
]


@app.get("/")
def index():
    return jsonify(service="library-catalog", version=APP_VERSION, status="running")


@app.get("/health")
def health():
    return jsonify(status="error"), 500


@app.get("/version")
def version():
    return jsonify(version=APP_VERSION, author="Zhansaya")


@app.get("/books")
def books():
    query = request.args.get("q", "").lower()
    result = [b for b in BOOKS if query in b["title"].lower() or query in b["author"].lower()]
    return jsonify(count=len(result), books=result)


@app.get("/books/<int:book_id>")
def book(book_id):
    for b in BOOKS:
        if b["id"] == book_id:
            return jsonify(b)
    return jsonify(error="book not found"), 404


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
