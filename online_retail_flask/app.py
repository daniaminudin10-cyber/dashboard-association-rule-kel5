import os
from functools import lru_cache
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, render_template, request

DATA_DIR = Path(__file__).resolve().parent / "data"
NON_PRODUK = "POSTAGE"  # ongkos kirim: tetap ada di tabel, tidak dipakai untuk rekomendasi
app = Flask(__name__)


def read_csv(name, **kwargs):
    path = DATA_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"File data tidak ditemukan: {path}")
    return pd.read_csv(path, **kwargs)


def pair_rules(rules):
    """Aturan 1 produk -> 1 produk, tanpa ongkos kirim."""
    single = ~rules.aturan.str.contains(r" \+ |" + NON_PRODUK)
    return rules[single]


def heatmap(rules, size=10):
    pairs = pair_rules(rules)
    names = pairs.produk_a.value_counts().head(size).index.tolist()
    lift = {(r.produk_a, r.produk_b): r.lift for r in pairs.itertuples()}
    return {"produk": names, "maks": max([lift.get((a, b), 0) for a in names for b in names], default=0),
            "nilai": [[lift.get((a, b)) for b in names] for a in names]}


def recommendations(rules):
    good = rules[(rules.confidence >= 0.5) & ~rules.aturan.str.contains(NON_PRODUK)]
    good = good.sort_values(["lift", "confidence"], ascending=False)
    single = pair_rules(good)
    combo = good[good.produk_a.str.contains(" + ", regex=False) & ~good.produk_b.str.contains(" + ", regex=False)]
    picks = [
        ("Bundling produk", single, "Jual {a} dan {b} sebagai satu paket."),
        ("Cross-selling", single.sort_values("confidence", ascending=False), "Saat pelanggan memilih {a}, tawarkan {b}."),
        ("Penempatan produk", single.sort_values("support", ascending=False), "Letakkan {a} berdekatan dengan {b}, di rak maupun halaman katalog."),
        ("Promosi bersama", combo, "Beri promo {b} kepada pembeli {a}."),
    ]
    used, result = set(), []
    for judul, frame, teks in picks:
        for r in frame.itertuples():
            items = set(r.produk_a.split(" + ") + r.produk_b.split(" + "))
            if not items & used:
                used |= items
                result.append({"judul": judul, "teks": teks.format(a=r.produk_a, b=r.produk_b),
                               "support": r.support, "confidence": r.confidence, "lift": r.lift})
                break
    return result


@lru_cache(maxsize=1)
def load_data():
    """Dibaca sekali saja; restart aplikasi bila file di data/ diganti."""
    clean = read_csv("data_clean.csv.gz", usecols=["InvoiceNo", "Description", "InvoiceDate", "Country", "Revenue"],
                     dtype={"InvoiceNo": str}, parse_dates=["InvoiceDate"])
    rules = read_csv("association_rules.csv").sort_values(["lift", "confidence"], ascending=False)
    itemsets = read_csv("frequent_itemsets.csv")
    total = float(clean.Revenue.sum())
    country = clean.groupby("Country").Revenue.sum().sort_values(ascending=False)
    others = country.drop("United Kingdom", errors="ignore").head(10)
    summary = {
        "kpi": {"transaksi": int(clean.InvoiceNo.nunique()), "produk": int(clean.Description.nunique()),
                "pendapatan": total, "itemsets": len(itemsets), "aturan": len(rules)},
        "periode": [clean.InvoiceDate.min(), clean.InvoiceDate.max()],
        "metrik": {"support": rules.support.max(), "confidence": rules.confidence.mean(), "lift": rules.lift.max()},
        "uk": float(country.get("United Kingdom", 0) / total),
        "rekomendasi": recommendations(rules),
    }
    charts = {
        "trends": read_csv("tren_transaksi.csv").to_dict("records"),
        "products": read_csv("produk_terlaris.csv").nlargest(10, "total_kuantitas").to_dict("records"),
        "countries": [{"negara": k, "pendapatan": float(v), "porsi": float(v / total)} for k, v in others.items()],
        "heatmap": heatmap(rules),
    }
    return summary, charts, rules


@app.template_filter("angka")
def angka(value, digits=0):
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


@app.route("/")
def index():
    return render_template("index.html", **load_data()[0])


@app.route("/api/dashboard")
def api_dashboard():
    return jsonify(load_data()[1])


@app.route("/api/rules")
def api_rules():
    rules = load_data()[2]
    query = request.args.get("q", "").strip()
    rules = rules[rules.lift >= request.args.get("min_lift", 1.0, type=float)]
    if query:
        rules = rules[rules.aturan.str.contains(query, case=False, regex=False)]
    pages = max(1, -(-len(rules) // 10))
    page = min(max(request.args.get("page", 1, type=int), 1), pages)
    return jsonify(total=len(rules), page=page, pages=pages,
                   rows=rules.iloc[(page - 1) * 10:page * 10].to_dict("records"))


@app.errorhandler(FileNotFoundError)
def missing_file(error):
    return render_template("error.html", message=str(error)), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
