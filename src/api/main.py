"""FastAPI application for Casino Analytics."""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pandas as pd
import numpy as np
from src.schemas.models import Base
from src.utils.config import settings
from src.utils.logger import logger

# Create FastAPI app
app = FastAPI(
    title="Casino Analytics API",
    version="1.0.0",
    description="Behavioral analytics for casino players"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database
engine = create_engine(settings.database_url)
Session = sessionmaker(bind=engine)


def convert_numpy(obj):
    """Convert numpy types to native Python types."""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {k: convert_numpy(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy(i) for i in obj]
    return obj


@app.on_event("startup")
async def startup():
    """Initialize on startup."""
    Base.metadata.create_all(engine)
    logger.info("Database initialized")


@app.get("/")
def root():
    return {"message": "Casino Analytics API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/players")
def get_players(
    limit: int = Query(100, ge=1, le=1000),
    vip_level: str = None
):
    """Get player list."""
    session = Session()
    try:
        query = "SELECT * FROM players"
        if vip_level:
            query += f" WHERE vip_level = '{vip_level}'"
        query += f" LIMIT {limit}"
        df = pd.read_sql(text(query), session.bind)
        return {"total": len(df), "players": convert_numpy(df.to_dict("records"))}
    finally:
        session.close()


@app.get("/players/{player_id}")
def get_player(player_id: str):
    """Get player details."""
    session = Session()
    try:
        df = pd.read_sql(text(f"SELECT * FROM players WHERE player_id = '{player_id}'"), session.bind)
        if df.empty:
            return {"error": "Player not found"}
        return convert_numpy(df.to_dict("records")[0])
    finally:
        session.close()


@app.get("/activities")
def get_activities(
    limit: int = Query(100, ge=1, le=1000),
    player_id: str = None
):
    """Get activity list."""
    session = Session()
    try:
        query = "SELECT * FROM player_activities"
        if player_id:
            query += f" WHERE player_id = '{player_id}'"
        query += f" ORDER BY timestamp DESC LIMIT {limit}"
        df = pd.read_sql(text(query), session.bind)
        return {"total": len(df), "activities": convert_numpy(df.to_dict("records"))}
    finally:
        session.close()


@app.get("/analytics/engagement")
def get_engagement(days: int = 30):
    """Get engagement metrics."""
    session = Session()
    try:
        query = f"""
            SELECT
                DATE(timestamp) as date,
                COUNT(DISTINCT player_id) as active_players,
                COUNT(*) as sessions,
                SUM(bet_amount) as bet_amount
            FROM player_activities
            WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL {days} DAY)
            GROUP BY DATE(timestamp)
            ORDER BY date
        """
        df = pd.read_sql(text(query), session.bind)
        return {"days": days, "data": convert_numpy(df.to_dict("records"))}
    finally:
        session.close()


@app.get("/analytics/game-performance")
def get_game_performance():
    """Get game performance metrics."""
    session = Session()
    try:
        query = """
            SELECT
                game_type,
                COUNT(*) as sessions,
                COUNT(DISTINCT player_id) as players,
                SUM(bet_amount) as total_bet,
                SUM(win_amount) as total_win
            FROM player_activities
            GROUP BY game_type
            ORDER BY total_bet DESC
        """
        df = pd.read_sql(text(query), session.bind)
        return {"games": convert_numpy(df.to_dict("records"))}
    finally:
        session.close()


@app.get("/churn/predictions")
def get_churn_predictions(
    limit: int = Query(100, ge=1, le=1000),
    risk_level: str = None
):
    """Get churn predictions."""
    session = Session()
    try:
        query = "SELECT * FROM churn_scores"
        if risk_level:
            query += f" WHERE risk_level = '{risk_level}'"
        query += f" ORDER BY churn_probability DESC LIMIT {limit}"
        df = pd.read_sql(text(query), session.bind)
        return {"total": len(df), "predictions": convert_numpy(df.to_dict("records"))}
    finally:
        session.close()


@app.get("/kpi/summary")
def get_kpi_summary():
    """Get KPI summary."""
    session = Session()
    try:
        result = session.execute(text("SELECT COUNT(*) FROM players")).fetchone()
        players = result[0] if result else 0

        result = session.execute(text("SELECT COUNT(*) FROM player_activities")).fetchone()
        activities = result[0] if result else 0

        result = session.execute(text("SELECT SUM(bet_amount) FROM player_activities")).fetchone()
        total_bet = float(result[0]) if result and result[0] else 0

        result = session.execute(
            text("SELECT COUNT(*) FROM churn_scores WHERE risk_level IN ('HIGH', 'CRITICAL')")
        ).fetchone()
        high_risk = result[0] if result else 0

        return {
            "total_players": players,
            "total_activities": activities,
            "total_bet_amount": total_bet,
            "high_risk_players": high_risk
        }
    finally:
        session.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
