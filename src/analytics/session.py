"""Session analytics module."""
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.schemas.models import PlayerActivity
from src.utils.config import settings
from src.utils.logger import logger


class SessionAnalytics:
    """Analyze player session patterns."""

    def __init__(self):
        self.engine = create_engine(settings.database_url)
        self.Session = sessionmaker(bind=self.engine)

    def get_session_duration_stats(self) -> dict:
        """Get session duration statistics."""
        session = self.Session()
        try:
            query = """
                SELECT
                    AVG(session_duration) as avg_duration,
                    MIN(session_duration) as min_duration,
                    MAX(session_duration) as max_duration,
                    MEDIAN(session_duration) as median_duration
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                AND session_duration > 0
            """
            result = session.execute(query).fetchone()
            if result:
                return {
                    "average": result[0] or 0,
                    "minimum": result[1] or 0,
                    "maximum": result[2] or 0,
                    "median": result[3] or 0
                }
            return {}
        finally:
            session.close()

    def get_peak_hours(self) -> pd.DataFrame:
        """Get peak activity hours."""
        session = self.Session()
        try:
            query = """
                SELECT
                    HOUR(timestamp) as hour,
                    COUNT(*) as session_count,
                    COUNT(DISTINCT player_id) as unique_players,
                    SUM(bet_amount) as total_bet
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 7 DAY)
                GROUP BY HOUR(timestamp)
                ORDER BY hour
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def get_session_by_device(self) -> pd.DataFrame:
        """Get sessions by device type."""
        session = self.Session()
        try:
            query = """
                SELECT
                    device_type,
                    COUNT(*) as session_count,
                    COUNT(DISTINCT player_id) as unique_players,
                    AVG(session_duration) as avg_duration,
                    SUM(bet_amount) as total_bet
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                GROUP BY device_type
                ORDER BY total_bet DESC
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def get_player_session_frequency(self) -> pd.DataFrame:
        """Get player session frequency."""
        session = self.Session()
        try:
            query = """
                SELECT
                    player_id,
                    COUNT(*) as session_count,
                    COUNT(DISTINCT DATE(timestamp)) as active_days,
                    AVG(session_duration) as avg_duration
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                GROUP BY player_id
                ORDER BY session_count DESC
                LIMIT 100
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()
