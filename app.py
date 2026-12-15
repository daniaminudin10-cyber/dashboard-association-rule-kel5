from pathlib import Path
import pandas as pd
from flask import Flask, render_template, jsonify, request

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

app = Flask(__name__)

def read_csv(name, **kwargs):
    path = DATA_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"File data tidak ditemukan: {path}")
    return pd.read_csv(path, **kwargs)

def load_data():
    products = read_csv("produk_terlaris.csv")
    trends = read_csv("tren_transaksi.csv")
    rules = read_csv("association_rules.csv")
    itemsets = read_csv("frequent_itemsets.csv")
    # Dataset utama bersifat opsional untuk ringkasan lanjutan.
    clean_path = DATA_DIR / "data_clean.csv.gz"
    clean = pd.read_csv(clean_path, compression="gzip") if clean_path.exists() else pd.DataFrame()
    return products, trends, rules, itemsets, clean

@app.route("/")
def index():
    products, trends, rules, itemsets, clean = load_data()
    kpis = {
        "produk": int(clean["Description"].nunique()) if not clean.empty else int(len(products)),
        "transaksi": int(clean["InvoiceNo"].nunique()) if not clean.empty else int(trends["jumlah_transaksi"].sum()),
        "pendapatan": float(clean["Revenue"].sum()) if not clean.empty and "Revenue" in clean else float(trends["pendapatan"].sum()),
        "aturan": int(len(rules)),
    }
    return render_template("index.html", kpis=kpis)

@app.route("/produk")
def produk():
    products, *_ = load_data()
    return render_template("produk.html", products=products.head(100).to_dict("records"))

@app.route("/transaksi")
def transaksi():
    _, trends, *_ = load_data()
    return render_template("transaksi.html", trends=trends.to_dict("records"))

@app.route("/asosiasi")
def asosiasi():
    _, _, rules, itemsets, _ = load_data()
    min_lift = request.args.get("min_lift", default=1.0, type=float)
    filtered = rules[rules["lift"] >= min_lift].sort_values("lift", ascending=False)
    return render_template(
        "asosiasi.html",
        rules=filtered.head(200).to_dict("records"),
        min_lift=min_lift,
        total=len(filtered),
    )

@app.route("/api/dashboard")
def api_dashboard():
    products, trends, rules, itemsets, clean = load_data()
    return jsonify({
        "products": products.head(10).to_dict("records"),
        "trends": trends.to_dict("records"),
        "rules": rules.sort_values("lift", ascending=False).head(10).to_dict("records"),
        "itemsets": itemsets.sort_values("support", ascending=False).head(10).to_dict("records"),
    })

@app.route("/rekomendasi")
def rekomendasi():
    _, _, rules, _, _ = load_data()
    return render_template(
        "rekomendasi.html",
        rules=rules.sort_values(["lift", "confidence"], ascending=False).head(100).to_dict("records")
    )

@app.errorhandler(FileNotFoundError)
def missing_file(error):
    return render_template("error.html", message=str(error)), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port= int(__import__("os").environ.get("PORT", 5000)), debug=True)
