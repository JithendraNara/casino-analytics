# Casino Player Behavior Analytics Platform

## Project Overview

**Project Name:** Casino Analytics Platform
**Type:** Data Analytics / Business Intelligence
**Core Functionality:** Behavioral analytics pipeline tracking player engagement, betting patterns, and session activity with churn prediction.
**Target Users:** Casino operations teams, product managers, marketing analysts

## Technology Stack

- **Language:** Python 3.11+
- **Database:** Snowflake (SQL), SQLite for local demo
- **Data Processing:** Pandas, NumPy
- **ML:** Scikit-learn (churn prediction)
- **Visualization:** Tableau-ready exports, Plotly dashboards
- **ETL:** Apache Airflow-style pipelines

## Project Structure

```
casino-analytics/
├── src/
│   ├── etl/
│   │   ├── extract.py         # Data extraction
│   │   ├── transform.py       # Data transformations
│   │   ├── load.py            # Data loading
│   │   └── pipeline.py        # Pipeline orchestration
│   ├── analytics/
│   │   ├── engagement.py      # Engagement metrics
│   │   ├── betting.py         # Betting analysis
│   │   ├── session.py         # Session analysis
│   │   └── churn.py           # Churn prediction
│   ├── models/
│   │   ├── trainer.py         # Model training
│   │   └── predictor.py       # Churn prediction
│   ├── schemas/
│   │   ├── snowflake.py       # Snowflake DDL
│   │   └── models.py          # Data models
│   ├── visualization/
│   │   ├── dashboard.py       # Plotly dashboard
│   │   └── tableau_export.py  # Tableau data export
│   ├── utils/
│   │   ├── config.py          # Configuration
│   │   └── logger.py          # Logging
│   └── api/
│       └── main.py            # FastAPI for real-time queries
├── data/
│   └── sample/                # Sample data
├── dashboards/
│   └── app.py                # Streamlit dashboard
├── sql/
│   └── transformations/       # SQL transformations
├── tests/
├── requirements.txt
├── Dockerfile
├── README.md
└── SPEC.md
```

## Functionality Specification

### 1. Data Pipeline (ETL)

- **Extract:** Load player activity data from various sources
- **Transform:** Clean, deduplicate, and enrich data
- **Load:** Store in Snowflake/SQLite with proper schemas

### 2. Analytics Modules

- **Engagement Metrics:** Daily/weekly/monthly active players, session duration, login frequency
- **Betting Analysis:** Bet frequency, average bet size, game preferences, win/loss ratios
- **Session Analysis:** Session duration, time between sessions, peak hours
- **Churn Prediction:** Identify at-risk players based on behavioral patterns

### 3. Snowflake Schemas

- **Player Dimension:** PlayerID, RegistrationDate, demographics, VIP status
- **Activity Fact:** PlayerID, DateTime, GameType, BetAmount, WinAmount, SessionDuration
- **Churn Score:** PlayerID, ChurnProbability, RiskLevel, LastUpdated

### 4. Tableau Integration

- Export-ready CSV/Excel files
- Pre-built Tableau data extracts
- KPI dashboards for:
  - Player Retention
  - Engagement Metrics
  - Game Performance
  - Revenue Analytics

### 5. Churn Prediction Model

- Features: login frequency, bet volume, session duration, last active
- Model: Random Forest / Gradient Boosting
- Output: Churn probability, risk segments

## Data Models

### Player
- player_id, registration_date, age, country, vip_level, status

### Activity
- activity_id, player_id, timestamp, game_type, bet_amount, win_amount, session_duration

### Churn Score
- player_id, churn_probability, risk_level, factors, calculated_at

## Acceptance Criteria

1. ETL pipeline processes 1M+ records
2. Snowflake DDL creates proper schemas
3. SQL transformations calculate all KPIs
4. Churn model achieves 80%+ accuracy
5. Dashboard displays all key metrics
6. Tableau exports work correctly
7. All tests pass
