# House Price Prediction — End-to-End ML Web App

## Overview
Predicts Indian house prices from listing features using a scikit-learn regression pipeline, served via FastAPI, consumed by a React + TypeScript frontend.

## Architecture
Notebook (train + export .pkl) → FastAPI backend (/predict) → React frontend (form → result)

## Tech Stack
Python, pandas, scikit-learn, FastAPI, React, TypeScript, Vite

## Project Structure
- notebooks/ — data cleaning, EDA, training, export
- backend/ — FastAPI app serving the model
- frontend/ — React app for user input and results

## Dataset
[House Price by Juhi Bhojani](https://www.kaggle.com/datasets/juhibhojani/house-price)

Download:
\`\`\`
kaggle datasets download -d juhibhojani/house-price -p notebooks/data --unzip
\`\`\`

## Backend Setup
\`\`\`
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
\`\`\`

## Frontend Setup
\`\`\`
cd frontend
npm install
cp .env.example .env
npm run dev
\`\`\`

## Environment Variables

**Backend (.env)**
| Variable | Description |
|---|---|
| MODEL_PATH | Path to trained .pkl model |
| LOCATIONS_PATH | Path to allowed locations JSON |

**Frontend (.env)**
| Variable | Description |
|---|---|
| VITE_API_BASE_URL | Backend base URL |

## API Reference

POST /predict
\`\`\`
curl -X POST http://localhost:8000/predict \\
  -H "Content-Type: application/json" \\
  -d '{"location":"other","carpet_area_sqft":1200,"floor_num":3,"bathroom":2,"balcony":1,"furnishing":"Furnished","transaction":"Resale","ownership":"Freehold","facing":"East"}'
\`\`\`

GET /health

## Model Metrics
Fill in with your notebook's MAE / RMSE / R² for the chosen model.

## Screenshots
Add screenshots of the running app here.