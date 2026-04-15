# Fraud Analyst Dashboard

A real-time fraud monitoring dashboard that simulates live credit card transactions and scores them with a trained machine learning model.

## Project Overview

This project includes:
- `app.py`: FastAPI backend that loads a trained fraud detection model, samples transactions from `creditcard.csv`, and exposes a streaming API.
- `templates/index.html`: Frontend dashboard page that polls `/api/stream` and displays transaction risk in a live feed.
- `static/style.css`: Dashboard styling and visual design.
- `static/script.js`: Frontend logic for polling the backend and rendering transaction rows.
- `creditcard.csv`: Credit card transaction dataset used to simulate live traffic.
- `fraud_model.pkl`: Pre-trained fraud detection model loaded by the backend.

## Key Features

- Simulates 1–3 live transactions per request.
- Injects a fraud transaction with a 20% probability to show model detection.
- Uses a trained scikit-learn pipeline for prediction.
- Provides transaction metadata such as risk score, amount, PCA features, and fraud label.
- Serves a modern dashboard UI with an animated live feed.

## Requirements

The project uses Python and the following libraries:
- `fastapi`
- `uvicorn`
- `pandas`
- `numpy`
- `scikit-learn`
- `joblib`

The repository also contains additional packages in `requirements.txt`; install packages from that file to cover all development dependencies.

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Ensure the following files are present in the project root:
- `creditcard.csv`
- `fraud_model.pkl`
- `templates/index.html`
- `static/style.css`
- `static/script.js`

## Run the App

Start the dashboard by running:

```powershell
python app.py
```

Then open the browser and visit:

```text
http://127.0.0.1:8000/
```

## How It Works

- On startup, `app.py` loads the model from `fraud_model.pkl` and reads `creditcard.csv`.
- The backend keeps a pool of fraudulent and valid transactions in memory.
- The `/api/stream` endpoint returns a small batch of simulated transactions.
- Each transaction is scored by the model and returned as JSON.
- The frontend page requests new transactions periodically and updates the live transaction table.

## Notes

- The backend code includes a custom transformer class so the pickled scikit-learn model can load correctly.
- The dashboard is intended as a simulation of a fraud detection pipeline rather than a production system.

## Project Structure

```
app.py
README.md
creditcard.csv
fraud_model.pkl
requirements.txt
static/
  script.js
  style.css
templates/
  index.html
```
