"""
SuperKart Sales Forecasting - Streamlit frontend
Collects the input features from the user, calls the Flask backend and
displays the predicted sales. Also supports batch prediction from a CSV file.
"""

import os
import streamlit as st
import pandas as pd
import requests

# ---------------------------------------------------------------------------
# The backend address.
#
# docker-compose sets BACKEND_URL=http://backend:7860 so the two containers
# talk over the internal Docker network. This means the public Codespace URL
# never has to be edited into the code, and the app keeps working even when
# the Codespace is renamed or recreated.
# ---------------------------------------------------------------------------
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:7860")

st.set_page_config(page_title="SuperKart Sales Forecast", layout="centered")

st.title("SuperKart Sales Forecasting")
st.write(
    "Predict the total revenue a product will generate in a given store. "
    "Use the form below for a single prediction, or upload a CSV for batch scoring."
)

# Showing the backend target and its health in the sidebar, so a broken
# connection is immediately obvious rather than failing silently on submit.
st.sidebar.caption(f"Backend: {BACKEND_URL}")
try:
    if requests.get(BACKEND_URL, timeout=5).status_code == 200:
        st.sidebar.success("Backend reachable")
    else:
        st.sidebar.warning("Backend responded with an error")
except Exception:
    st.sidebar.error("Backend unreachable")

tab1, tab2 = st.tabs(["Single Prediction", "Batch Prediction"])

# ---------------------------------------------------------------------------
# Single prediction
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("Product details")

    product_weight = st.number_input("Product Weight", min_value=0.0, max_value=50.0, value=12.66, step=0.01)
    product_sugar_content = st.selectbox("Product Sugar Content", ["Low Sugar", "Regular", "No Sugar"])
    product_allocated_area = st.number_input("Product Allocated Area (ratio)", min_value=0.0, max_value=1.0, value=0.068, step=0.001, format="%.3f")
    product_mrp = st.number_input("Product MRP", min_value=0.0, max_value=1000.0, value=147.03, step=0.01)
    product_id_char = st.selectbox("Product Family (Product Id prefix)", ["FD", "DR", "NC"])
    product_type_category = st.selectbox("Product Type Category", ["Perishables", "Non Perishables"])

    st.subheader("Store details")

    store_size = st.selectbox("Store Size", ["Small", "Medium", "High"])
    store_location_city_type = st.selectbox("Store Location City Type", ["Tier 1", "Tier 2", "Tier 3"])
    store_type = st.selectbox("Store Type", ["Departmental Store", "Supermarket Type1", "Supermarket Type2", "Food Mart"])
    store_age_years = st.number_input("Store Age (years)", min_value=0, max_value=100, value=16, step=1)

    if st.button("Predict Sales"):
        payload = {
            "Product_Weight": product_weight,
            "Product_Sugar_Content": product_sugar_content,
            "Product_Allocated_Area": product_allocated_area,
            "Product_MRP": product_mrp,
            "Store_Size": store_size,
            "Store_Location_City_Type": store_location_city_type,
            "Store_Type": store_type,
            "Product_Id_char": product_id_char,
            "Store_Age_Years": store_age_years,
            "Product_Type_Category": product_type_category,
        }

        try:
            response = requests.post(f"{BACKEND_URL}/v1/predict", json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()["Predicted Sales"]
                st.success(f"Predicted total sales: {result:,.2f}")
            else:
                st.error(f"Backend returned an error: {response.text}")
        except Exception as e:
            st.error(f"Could not reach the backend: {e}")

# ---------------------------------------------------------------------------
# Batch prediction
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("Upload a CSV file")
    st.caption(
        "The file must contain the columns: Product_Weight, Product_Sugar_Content, "
        "Product_Allocated_Area, Product_MRP, Store_Size, Store_Location_City_Type, "
        "Store_Type, Product_Id_char, Store_Age_Years, Product_Type_Category"
    )

    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded_file is not None:
        preview = pd.read_csv(uploaded_file)
        st.write("Preview of the uploaded data:")
        st.dataframe(preview.head())

        if st.button("Predict for the whole file"):
            uploaded_file.seek(0)
            try:
                response = requests.post(
                    f"{BACKEND_URL}/v1/predictbatch",
                    files={"file": uploaded_file},
                    timeout=60,
                )
                if response.status_code == 200:
                    from io import StringIO
                    results = pd.read_csv(StringIO(response.text))
                    st.success("Predictions generated.")
                    st.dataframe(results)
                    st.download_button(
                        "Download predictions",
                        response.content,
                        file_name="superkart_predictions.csv",
                        mime="text/csv",
                    )
                else:
                    st.error(f"Backend returned an error: {response.text}")
            except Exception as e:
                st.error(f"Could not reach the backend: {e}")
