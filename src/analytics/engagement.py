"""Engagement analytics module."""
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.schemas.models import Player, PlayerActivity, EngagementMetrics
from src.utils.config import settings
from src.utils.logger import logger


class EngagementAnalytics:
    """Analyze player engagement metrics."""

    def __init__(self):
        self.engine = create_engine(settings.database_url)
        self.Session = sessionmaker(bind=self.engine)

    def get_daily_active_players(self, days: int = 30) -> pd.DataFrame:
        """Get daily active players."""
        session = self.Session()
        try:
            query = """
                SELECT
                    DATE(timestamp) as date,
                    COUNT(DISTINCT player_id) as active_players
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL :days DAY)
                GROUP BY DATE(timestamp)
                ORDER BY date
            """
            df = pd.read_sql(query, session.bind, params={"days": days})
            return df
        finally:
            session.close()

    def get_engagement_summary(self) -> dict:
        """Get engagement summary statistics."""
        session = self.Session()
        try:
            # Get last 30 days metrics
            metrics = session.query(EngagementMetrics).order_by(
                EngagementMetrics.date.desc()
            ).limit(30).all()

            if not metrics:
                return {}

            return {
                "total_players": sum(m.active_players or 0 for m in metrics),
                "avg_daily_active": sum(m.active_players or 0 for m in metrics) / len(metrics),
                "total_sessions": sum(m.total_sessions or 0 for m in metrics),
                "avg_session_duration": sum(m.avg_session_duration or 0 for m in metrics) / len(metrics),
                "total_bet_amount": sum(m.total_bet_amount or 0 for m in metrics),
                "total_win_amount": sum(m.total_win_amount or 0 for m in metrics)
            }
        finally:
            session.close()

    def get_retention_cohort(self) -> pd.DataFrame:
        """Calculate retention by cohort."""
        session = self.Session()
        try:
            query = """
                WITH COHORT AS (
                    SELECT
                        player_id,
                        MIN(DATE(timestamp)) as cohort_date
                    FROM player_activities
                    GROUP BY player_id
                )
                SELECT
                    c.cohort_date,
                    COUNT(DISTINCT a.player_id) as retained_players,
                    COUNT(DISTINCT c.player_id) as cohort_size
                FROM COHORT c
                JOIN player_activities a ON c.player_id = a.player_id
                GROUP BY c.cohort_date
                ORDER BY c.cohort_date DESC
                LIMIT 12
            """
            df = pd.read_sql(query, session.bind)
            if not df.empty:
                df["retention_rate"] = df["retained_players"] / df["cohort_size"] * 100
            return df
        finally:
            session.close()

    def get_vip_engagement(self) -> pd.DataFrame:
        """Get engagement by VIP level."""
        session = self.Session()
        try:
            query = """
                SELECT
                    p.vip_level,
                    COUNT(DISTINCT p.player_id) as player_count,
                    SUM(a.bet_amount) as total_bet,
                    AVG(a.bet_amount) as avg_bet,
                    COUNT(a.activity_id) as total_sessions,
                    AVG(a.session_duration) as avg_session
                FROM players p
                JOIN player_activities a ON p.player_id = a.player_id
                WHERE a.timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                GROUP BY p.vip_level
                ORDER BY total_bet DESC
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()
