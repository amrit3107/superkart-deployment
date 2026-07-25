"""
SuperKart Sales Forecasting - Flask backend
Exposes two endpoints:
    POST /v1/predict       -> prediction for a single product-store record
    POST /v1/predictbatch  -> predictions for a CSV file of records
"""

from flask import Flask, request, jsonify, Response
import pandas as pd
import joblib
import io

# Initializing the Flask application
app = Flask(__name__)

# Loading the serialized model pipeline once at start-up
model = joblib.load("superkart_sales_model.joblib")

# The exact feature order the pipeline expects
FEATURES = [
    "Product_Weight",
    "Product_Sugar_Content",
    "Product_Allocated_Area",
    "Product_MRP",
    "Store_Size",
    "Store_Location_City_Type",
    "Store_Type",
    "Product_Id_char",
    "Store_Age_Years",
    "Product_Type_Category",
]


@app.route("/", methods=["GET"])
def home():
    """Simple health-check endpoint."""
    return "Welcome to the SuperKart Sales Prediction API"


@app.route("/v1/predict", methods=["POST"])
def predict_single():
    """Returns the predicted sales for a single product-store record."""
    try:
        payload = request.get_json()

        # Building a one-row DataFrame in the order the pipeline expects
        record = pd.DataFrame([{f: payload[f] for f in FEATURES}])

        prediction = model.predict(record)[0]

        return jsonify({"Predicted Sales": round(float(prediction), 2)})

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/v1/predictbatch", methods=["POST"])
def predict_batch():
    """Accepts a CSV file of records and returns the same records with predictions."""
    try:
        file = request.files["file"]
        batch = pd.read_csv(file)

        predictions = model.predict(batch[FEATURES])
        batch["Predicted Sales"] = predictions.round(2)

        # Returning the enriched file as a CSV download
        output = io.StringIO()
        batch.to_csv(output, index=False)
        output.seek(0)

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=predictions.csv"},
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    # Listening on all interfaces so the container port can be forwarded
    app.run(host="0.0.0.0", port=7860)
