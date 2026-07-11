# 🌦️ Weather Forecast MLOps — India

An end-to-end MLOps pipeline that forecasts **temperature, wind speed, humidity, cloud cover, and precipitation** for **7 major Indian cities** — **72 hours ahead**, retrained and deployed with full model versioning.

---

## 🏗️ Architecture

```
┌─────────────┐     ┌───────────────────┐     ┌──────────────────┐
│  Open-Meteo  │────▶│  Azure Data Lake   │────▶│   Databricks     │
│  Weather API │     │  (Bronze/Silver/   │     │  (Feature Eng +  │
│              │     │   Gold layers)     │     │   Model Registry)│
└─────────────┘     └───────────────────┘     └──────────────────┘
                           │                          │
                           │                          │
┌─────────────┐     ┌──────▼──────────┐     ┌────────▼─────────┐
│   Kaggle     │────▶│    Airflow       │────▶│  Streamlit       │
│  (GRU GPU    │     │  (Orchestration) │     │  Dashboard       │
│   Training)  │     │                  │     │  (Live Forecast) │
└─────────────┘     └─────────────────┘     └──────────────────┘
```

### Data Flow
1. **Fetch** — Historical weather data from Open-Meteo API → Azure Data Lake (Bronze)
2. **Transform** — Bronze → Silver → Gold (Databricks notebooks)
3. **Train** — GRU neural network on Kaggle (GPU-accelerated)
4. **Register** — Model + metrics saved to Databricks Model Registry
5. **Infer** — Daily 72-hour forecasts via champion model
6. **Serve** — Interactive Streamlit dashboard with multi-model comparison

---

## 📁 Project Structure

```
weather-forecast-mlops/
│
├── airflow/                        # Orchestration layer
│   ├── dags/
│   │   ├── weather_data_pipeline.py   # Yearly: Fetch → Bronze → Silver → Gold
│   │   └── weather_model_training.py  # Yearly: Kaggle training → Model Registry
│   ├── plugins/
│   │   └── kaggle_sensor.py           # Custom Airflow sensor
│   ├── kaggle_runner.py               # Local Kaggle notebook trigger
│   └── docker-compose.yml             # Airflow 3.0 stack (LocalExecutor)
│
├── databricks/notebooks/          # Databricks notebooks (medallion architecture)
│   ├── 01_fetch_historical_data.ipynb
│   ├── 02_bronze_to_silver.ipynb
│   ├── 03_silver_to_gold.ipynb
│   ├── 04_model_registry.ipynb
│   ├── 05_daily_inference.ipynb
│   └── 06_champion_selector.ipynb
│
├── kaggle/                         # GPU training on Kaggle
│   ├── weather_gru_training_v2.ipynb  # GRU model training notebook
│   └── kernel-metadata.json           # Kaggle kernel config
│
├── dashboard/                      # Streamlit dashboard
│   ├── app.py                         # Main entry point
│   ├── pages/
│   │   ├── 1_Forecast.py              # 72-hour forecast per city
│   │   └── 2_Performance.py           # Model evaluation metrics
│   ├── utils/
│   │   ├── data_loader.py             # Azure/Databricks data fetching
│   │   └── charts.py                  # Plotly chart builders
│   ├── assets/                        # Static assets (India map)
│   ├── .streamlit/
│   │   ├── config.toml                # Theme configuration
│   │   └── secrets.toml.template      # Secrets template
│   └── requirements.txt               # Dashboard dependencies
│
├── .env.example                    # Environment variable template
├── .gitignore
└── README.md
```

---

## 🛠️ Tech Stack

| Component           | Technology                                 |
|---------------------|--------------------------------------------|
| **Data Lake**       | Azure Data Lake Storage Gen2               |
| **Processing**      | Azure Databricks (PySpark)                 |
| **Orchestration**   | Apache Airflow 3.0 (Docker)                |
| **Model Training**  | Kaggle (GRU / PyTorch, GPU-accelerated)    |
| **Model Registry**  | Databricks Model Registry + MLflow         |
| **Dashboard**       | Streamlit + Plotly                          |
| **Auth**            | Azure Service Principal (OAuth2)           |

---

## 🚀 Setup

### Prerequisites
- Docker & Docker Compose (for Airflow)
- Python 3.10+
- Azure account with Data Lake Storage
- Databricks workspace
- Kaggle account with GPU quota

### 1. Clone & Configure

```bash
git clone https://github.com/Himanshu16ky/weather-forecast-mlops.git
cd weather-forecast-mlops

# Copy and fill in your credentials
cp .env.example .env
cp dashboard/.streamlit/secrets.toml.template dashboard/.streamlit/secrets.toml
```

### 2. Start Airflow

```bash
cd airflow
docker compose up -d
# Access Airflow UI at http://localhost:8280 (user: airflow / pass: airflow)
```

### 3. Run Dashboard Locally

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

---

## 🌍 Supported Cities

Delhi · Mumbai · Bangalore · Chennai · Kolkata · Hyderabad · Jaipur

---

## 📊 Weather Variables Forecasted

- 🌡️ Temperature (°C)
- 💨 Wind Speed (km/h)
- 💧 Humidity (%)
- ☁️ Cloud Cover (%)
- 🌧️ Precipitation (mm)

---

## 📝 License

This project is for educational and portfolio purposes.
