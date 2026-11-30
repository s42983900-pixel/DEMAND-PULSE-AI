from flask import Flask, render_template, request, jsonify
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from pathlib import Path

app = Flask(__name__)
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

DATASETS = {
    "real_estate": DATA / "real_estate_demo.csv",
    "automobile": DATA / "automobile_demo.csv",
}

def load_and_train(sector):
    df = pd.read_csv(DATASETS[sector])
    # Demo datasets are synthetic. Replace with verified real data before SIH submission.
    X = df[["year", "population_index", "income_index", "supply_index", "price_index"]]
    y = df["demand_index"]

    # Chronological split: earlier records train, latest records test.
    years = sorted(df["year"].unique())
    cutoff = years[-2] if len(years) > 2 else years[-1]
    train_mask = df["year"] < cutoff
    test_mask = df["year"] >= cutoff

    model = RandomForestRegressor(n_estimators=150, random_state=42, max_depth=5)
    model.fit(X[train_mask], y[train_mask])

    if test_mask.sum() > 0:
        predictions = model.predict(X[test_mask])
        mae = mean_absolute_error(y[test_mask], predictions)
        r2 = r2_score(y[test_mask], predictions) if test_mask.sum() > 1 else None
    else:
        mae, r2 = None, None

    # Refit on all available data for the demo prediction.
    model.fit(X, y)
    return df, model, mae, r2

def pressure_label(value):
    if value >= 15:
        return "High"
    if value >= 5:
        return "Moderate"
    if value > -5:
        return "Balanced"
    return "Low"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/predict", methods=["POST"])
def predict():
    payload = request.get_json(force=True)
    sector = payload.get("sector")
    region = payload.get("region", "Chennai")
    if sector not in DATASETS:
        return jsonify({"error": "Choose a valid sector."}), 400

    df, model, mae, r2 = load_and_train(sector)
    # Use the latest available record as the baseline for a transparent demo scenario.
    region_df = df[df["region"] == region]
    if region_df.empty:
        region_df = df[df["region"] == df["region"].iloc[0]]
        region = str(region_df["region"].iloc[0])

    latest = region_df.sort_values("year").iloc[-1]
    next_year = int(latest["year"]) + 1
    features = [[next_year, latest["population_index"], latest["income_index"],
                 latest["supply_index"], latest["price_index"]]]
    predicted_demand = float(model.predict(features)[0])
    supply = float(latest["supply_index"])
    pressure = ((predicted_demand - supply) / max(supply, 0.001)) * 100

    importance = sorted(
        zip(["Year", "Population", "Income", "Supply", "Price"], model.feature_importances_),
        key=lambda item: item[1], reverse=True
    )
    return jsonify({
        "sector": sector.replace("_", " ").title(),
        "region": region,
        "prediction_year": next_year,
        "predicted_demand_index": round(predicted_demand, 1),
        "supply_index": round(supply, 1),
        "pressure_percent": round(pressure, 1),
        "pressure_label": pressure_label(pressure),
        "mae": round(float(mae), 2) if mae is not None else None,
        "r2": round(float(r2), 3) if r2 is not None else None,
        "top_factors": [{"name": name, "importance": round(float(score), 3)} for name, score in importance[:3]],
        "notice": "Illustrative demo dataset. This is not a verified market forecast."
    })

@app.route("/api/regions")
def regions():
    sector = request.args.get("sector", "real_estate")
    if sector not in DATASETS:
        return jsonify([])
    df = pd.read_csv(DATASETS[sector])
    return jsonify(sorted(df["region"].unique().tolist()))

if __name__ == "__main__":
    app.run(debug=True)
