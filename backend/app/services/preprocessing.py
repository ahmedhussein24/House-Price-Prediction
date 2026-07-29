import pandas as pd
import json
from app.core.config import settings

with open(settings.LOCATIONS_PATH) as f:
    ALLOWED_LOCATIONS = set(json.load(f))

def request_to_dataframe(req):
    location = req.location if req.location in ALLOWED_LOCATIONS else "other"
    data = {
        "carpet_area_sqft": [req.carpet_area_sqft],
        "floor_num": [req.floor_num],
        "bathroom": [req.bathroom],
        "balcony": [req.balcony],
        "bedrooms": [req.bedrooms],
        "location_grouped": [location],
        "Furnishing": [req.furnishing],
        "Transaction": [req.transaction],
        "Ownership": [req.ownership],
        "facing": [req.facing],
    }
    return pd.DataFrame(data)