from flask import Flask, jsonify
from config import INSTANCE_ID
import time, random

app = Flask(__name__)

CARS = [
    {"id": 1, "marca": "Porsche", "modelo": "911 Carrera", "ano": 2024, "preco": 850000, "origem": "Alemanha", "imagem": "porsche-911.jpg"},
    {"id": 2, "marca": "Ferrari", "modelo": "Roma", "ano": 2024, "preco": 1200000, "origem": "Itália", "imagem": "ferrari-roma.jpg"},
    {"id": 3, "marca": "Lamborghini", "modelo": "Huracán", "ano": 2023, "preco": 1500000, "origem": "Itália", "imagem": "huracan.jpg"},
    {"id": 4, "marca": "Bentley", "modelo": "Continental GT", "ano": 2024, "preco": 1100000, "origem": "Reino Unido", "imagem": "bentley-gt.jpg"},
    {"id": 5, "marca": "Aston Martin", "modelo": "DB12", "ano": 2024, "preco": 980000, "origem": "Reino Unido", "imagem": "db12.jpg"},
    {"id": 6, "marca": "McLaren", "modelo": "720S", "ano": 2023, "preco": 1350000, "origem": "Reino Unido", "imagem": "720s.jpg"},
]

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "instance_id": INSTANCE_ID})

@app.route("/info")
def info():
    return jsonify({"instance_id": INSTANCE_ID, "timestamp": time.time()})

@app.route("/products")
def products():
    return jsonify({"instance_id": INSTANCE_ID, "total": len(CARS), "products": CARS})

@app.route("/products/<int:car_id>")
def product(car_id):
    car = next((c for c in CARS if c["id"] == car_id), None)
    if not car:
        return jsonify({"error": "Veículo não encontrado"}), 404
    return jsonify({"instance_id": INSTANCE_ID, "product": car})

@app.route("/cart", methods=["GET"])
def cart():
    return jsonify({"instance_id": INSTANCE_ID, "cart": [], "total": 0})

@app.route("/status")
def status():
    load = random.uniform(0.1, 0.9)
    return jsonify({
        "instance_id": INSTANCE_ID,
        "status": "running",
        "load": round(load, 2),
        "uptime": time.time(),
        "total_products": len(CARS)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
