"""
House Price Prediction - Data Cleaning, EDA, Training, Export
Run with: python house_price_model.py
To Run the site: cd PATH\fronted
                 npm run dev
"""

import pandas as pd
import numpy as np
import json
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score



# 1. LOAD & INSPECT

df = pd.read_csv("data/house_prices.csv")
print("Shape:", df.shape)
print(df.head())
print(df.info())
print(df.describe())
print("Missing values (%):")
print(df.isna().mean().sort_values(ascending=False))



# 2. CLEANING & FEATURE ENGINEERING


def parse_amount(x):
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    try:
        if "lac" in x:
            return float(x.replace("lac", "").strip()) * 1e5
        if "cr" in x:
            return float(x.replace("cr", "").strip()) * 1e7
        return float(x.replace(",", ""))
    except ValueError:
        return None

df["price_clean"] = df["Amount(in rupees)"].apply(parse_amount)
df = df.dropna(subset=["price_clean"])

# Convert INR -> EGP
EGP_RATE = 0.53  # approx INR to EGP, update if needed
df["price_clean"] = df["price_clean"] * EGP_RATE


def parse_area(x):
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    try:
        num = float(''.join(c for c in x if c.isdigit() or c == '.'))
    except ValueError:
        return None
    if "sqm" in x:
        return num * 10.764
    return num

df["carpet_area_sqft"] = df["Carpet Area"].apply(parse_area)
df["super_area_sqft"] = df["Super Area"].apply(parse_area)
df["carpet_area_sqft"] = df["carpet_area_sqft"].fillna(df["super_area_sqft"])
df = df.dropna(subset=["carpet_area_sqft"])


def parse_floor(x):
    if not isinstance(x, str):
        return None
    x = x.strip().lower()
    if "ground" in x:
        return 0
    if "basement" in x:
        return -1
    try:
        return int(x.split("out of")[0].strip())
    except (ValueError, IndexError):
        return None

df["floor_num"] = df["Floor"].apply(parse_floor)
df["floor_num"] = df["floor_num"].fillna(df["floor_num"].median())

for col in ["Bathroom", "Balcony", "Car Parking"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df[col] = df[col].fillna(df[col].median())

df = df.rename(columns={
    "Bathroom": "bathroom",
    "Balcony": "balcony",
    "Car Parking": "car_parking"
})


# Extract bedrooms from Title (e.g. "1 BHK", "2 BHK")
def parse_bedrooms(title):
    if not isinstance(title, str):
        return None
    parts = title.upper().split("BHK")
    if len(parts) > 1:
        try:
            return int(parts[0].strip().split()[-1])
        except (ValueError, IndexError):
            return None
    return None

df["bedrooms"] = df["Title"].apply(parse_bedrooms)
df["bedrooms"] = df["bedrooms"].fillna(df["bedrooms"].median())


# Group locations, then relabel with Egyptian city names
top_locations = df["location"].value_counts().nlargest(50).index
df["location_grouped"] = df["location"].where(df["location"].isin(top_locations), "other")

egyptian_cities = [
    "Cairo", "Giza", "Alexandria", "Sheikh Zayed", "New Cairo",
    "6th of October", "Nasr City", "Maadi", "Heliopolis", "Zamalek",
    "Mohandessin", "Dokki", "New Capital", "Shorouk", "Rehab",
    "Obour", "Mansoura", "Tanta", "Ismailia", "Port Said",
    "Suez", "Aswan", "Luxor", "Hurghada", "Sharm El Sheikh"
]

unique_locations = sorted(df["location_grouped"].unique().tolist())
city_map = {loc: egyptian_cities[i % len(egyptian_cities)] for i, loc in enumerate(unique_locations)}
df["location_grouped"] = df["location_grouped"].map(city_map)

df = df.drop(columns=["Index", "Title", "Description", "Dimensions"], errors="ignore")

df["price_per_sqft"] = df["price_clean"] / df["carpet_area_sqft"]
low, high = df["price_per_sqft"].quantile([0.01, 0.99])
df = df[(df["price_per_sqft"] >= low) & (df["price_per_sqft"] <= high)]



# 3. EXPLORATORY DATA ANALYSIS

sns.histplot(df["price_clean"], log_scale=True)
plt.title("Price distribution (log scale, EGP)")
plt.savefig("eda_price_distribution.png")
plt.close()

plt.scatter(df["carpet_area_sqft"], df["price_clean"], alpha=0.3)
plt.yscale("log")
plt.xlabel("Carpet Area (sqft)")
plt.ylabel("Price (EGP)")
plt.title("Price vs Carpet Area")
plt.savefig("eda_price_vs_area.png")
plt.close()

top15 = df.groupby("location_grouped")["price_clean"].mean().sort_values(ascending=False).head(15)
top15.plot(kind="bar", figsize=(10, 5))
plt.title("Average Price by Top-15 Locations (EGP)")
plt.tight_layout()
plt.savefig("eda_top15_locations.png")
plt.close()

sns.boxplot(x="Furnishing", y="price_clean", data=df)
plt.yscale("log")
plt.title("Price by Furnishing Status")
plt.savefig("eda_price_by_furnishing.png")
plt.close()

sns.boxplot(x="bathroom", y="price_clean", data=df)
plt.yscale("log")
plt.title("Price by Number of Bathrooms")
plt.savefig("eda_price_by_bathroom.png")
plt.close()

print("EDA plots saved as PNG files.")



# 4. BUILD PIPELINE & TRAIN

numeric_features = ["carpet_area_sqft", "floor_num", "bathroom", "balcony", "bedrooms"]
categorical_features = ["location_grouped", "Furnishing", "Transaction", "Ownership", "facing"]

for col in categorical_features:
    df[col] = df[col].fillna("unknown")

preprocessor = ColumnTransformer([
    ("num", Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler())
    ]), numeric_features),
    ("cat", Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ]), categorical_features),
])

X = df[numeric_features + categorical_features]
y = df["price_clean"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

lin_model = Pipeline([("prep", preprocessor), ("reg", LinearRegression())])
lin_model.fit(X_train, y_train)

rf_model = Pipeline([("prep", preprocessor), ("reg", RandomForestRegressor(n_estimators=10, random_state=42, n_jobs=-1))])
rf_model.fit(X_train, y_train)

gb_model = Pipeline([("prep", preprocessor), ("reg", GradientBoostingRegressor(random_state=42))])
gb_model.fit(X_train, y_train)

y_train_log = np.log1p(y_train)
rf_log_model = Pipeline([("prep", preprocessor), ("reg", RandomForestRegressor(n_estimators=10, random_state=42, n_jobs=-1))])
rf_log_model.fit(X_train, y_train_log)



# 5. EVALUATE

def evaluate(model, X_test, y_test, log_target=False):
    pred = model.predict(X_test)
    if log_target:
        pred = np.expm1(pred)
    mae = mean_absolute_error(y_test, pred)
    rmse = root_mean_squared_error(y_test, pred)
    r2 = r2_score(y_test, pred)
    return mae, rmse, r2, pred

results = {
    "LinearRegression": evaluate(lin_model, X_test, y_test),
    "RandomForest": evaluate(rf_model, X_test, y_test),
    "GradientBoosting": evaluate(gb_model, X_test, y_test),
    "RandomForest_log": evaluate(rf_log_model, X_test, y_test, log_target=True),
}

print("\n=== Model Comparison (EGP) ===")
for name, (mae, rmse, r2, pred) in results.items():
    print(f"{name}: MAE={mae:.0f} RMSE={rmse:.0f} R2={r2:.4f}")

best_name = max(results, key=lambda k: results[k][2])
best_pred = results[best_name][3]
print(f"\nBest model: {best_name}")

plt.scatter(y_test, best_pred, alpha=0.3)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
plt.xlabel("Actual Price (EGP)")
plt.ylabel("Predicted Price (EGP)")
plt.title(f"Predicted vs Actual ({best_name})")
plt.savefig("eda_predicted_vs_actual.png")
plt.close()

cv_scores = cross_val_score(rf_model, X, y, cv=5, scoring="r2")
print("\nCV R2 scores:", cv_scores)
print("Mean CV R2:", cv_scores.mean())



# 6. EXPORT MODEL

final_model = rf_model  # change to whichever model performed best

joblib.dump(final_model, "house_price.pkl")

loaded = joblib.load("house_price.pkl")
sample = X_test.iloc[[0]]
print("\nReloaded prediction check (EGP):", loaded.predict(sample))

json.dump(sorted(df["location_grouped"].unique().tolist()), open("locations.json", "w"))

import sklearn
print("scikit-learn version:", sklearn.__version__)
print("\nDone. house_price.pkl and locations.json created.")
