"""Tableau data export module."""
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.schemas.models import Player, PlayerActivity, ChurnScore
from src.utils.config import settings
from src.utils.logger import logger


class TableauExporter:
    """Export data for Tableau dashboards."""

    def __init__(self):
        self.engine = create_engine(settings.database_url)
        self.Session = sessionmaker(bind=self.engine)

    def export_player_demographics(self) -> pd.DataFrame:
        """Export player demographics."""
        session = self.Session()
        try:
            query = """
                SELECT
                    player_id,
                    registration_date,
                    age,
                    country,
                    vip_level,
                    status
                FROM players
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def export_activity_facts(self) -> pd.DataFrame:
        """Export player activity facts."""
        session = self.Session()
        try:
            query = """
                SELECT
                    activity_id,
                    player_id,
                    timestamp,
                    game_type,
                    bet_amount,
                    win_amount,
                    net_amount,
                    session_duration,
                    device_type,
                    location
                FROM player_activities
                ORDER BY timestamp DESC
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def export_churn_analysis(self) -> pd.DataFrame:
        """Export churn analysis data."""
        session = self.Session()
        try:
            query = """
                SELECT
                    c.player_id,
                    c.churn_probability,
                    c.risk_level,
                    c.days_since_last_active,
                    p.age,
                    p.country,
                    p.vip_level,
                    p.status,
                    COALESCE(SUM(a.bet_amount), 0) as total_bet,
                    COUNT(a.activity_id) as total_sessions
                FROM churn_scores c
                LEFT JOIN players p ON c.player_id = p.player_id
                LEFT JOIN player_activities a ON c.player_id = a.player_id
                GROUP BY c.player_id, c.churn_probability, c.risk_level,
                         c.days_since_last_active, p.age, p.country,
                         p.vip_level, p.status
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def export_kpi_summary(self) -> dict:
        """Export KPI summary for Tableau."""
        session = self.Session()
        try:
            # Players
            players = session.query(Player).count()

            # Activities
            activities = session.query(PlayerActivity).count()

            # Total bets
            total_bet = session.query(PlayerActivity).filter(
                PlayerActivity.bet_amount > 0
            ).count()

            # Churn stats
            high_risk = session.query(ChurnScore).filter(
                ChurnScore.risk_level.in_(["HIGH", "CRITICAL"])
            ).count()

            return {
                "total_players": players,
                "total_activities": activities,
                "total_bets": total_bet,
                "high_risk_players": high_risk
            }
        finally:
            session.close()

    def export_to_csv(self, output_dir: str = "./exports"):
        """Export all data to CSV files for Tableau."""
        import os
        os.makedirs(output_dir, exist_ok=True)

        logger.info(f"Exporting data to {output_dir}...")

        # Export each dataset
        self.export_player_demographics().to_csv(
            f"{output_dir}/player_demographics.csv", index=False
        )

        self.export_activity_facts().to_csv(
            f"{output_dir}/activity_facts.csv", index=False
        )

        self.export_churn_analysis().to_csv(
            f"{output_dir}/churn_analysis.csv", index=False
        )

        logger.info("Export completed!")
