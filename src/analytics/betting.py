"""Betting analytics module."""
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.schemas.models import PlayerActivity
from src.utils.config import settings
from src.utils.logger import logger


class BettingAnalytics:
    """Analyze betting patterns."""

    def __init__(self):
        self.engine = create_engine(settings.database_url)
        self.Session = sessionmaker(bind=self.engine)

    def get_game_performance(self) -> pd.DataFrame:
        """Get performance metrics by game type."""
        session = self.Session()
        try:
            query = """
                SELECT
                    game_type,
                    COUNT(*) as total_sessions,
                    COUNT(DISTINCT player_id) as unique_players,
                    SUM(bet_amount) as total_bet,
                    SUM(win_amount) as total_win,
                    SUM(net_amount) as net_amount,
                    AVG(bet_amount) as avg_bet,
                    AVG(win_amount) as avg_win,
                    AVG(net_amount) as avg_net
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                GROUP BY game_type
                ORDER BY total_bet DESC
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def get_betting_frequency(self) -> pd.DataFrame:
        """Get betting frequency by player."""
        session = self.Session()
        try:
            query = """
                SELECT
                    player_id,
                    COUNT(*) as bet_count,
                    SUM(bet_amount) as total_bet,
                    AVG(bet_amount) as avg_bet,
                    MIN(bet_amount) as min_bet,
                    MAX(bet_amount) as max_bet,
                    SUM(win_amount) as total_win,
                    SUM(net_amount) as total_net
                FROM player_activities
                WHERE bet_amount > 0
                AND timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                GROUP BY player_id
                ORDER BY total_bet DESC
                LIMIT 100
            """
            df = pd.read_sql(query, session.bind)
            return df
        finally:
            session.close()

    def get_win_loss_ratio(self) -> dict:
        """Get overall win/loss ratio."""
        session = self.Session()
        try:
            query = """
                SELECT
                    SUM(bet_amount) as total_bet,
                    SUM(win_amount) as total_win,
                    SUM(net_amount) as total_net
                FROM player_activities
                WHERE timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
            """
            result = session.execute(query).fetchone()
            if result:
                return {
                    "total_bet": result[0] or 0,
                    "total_win": result[1] or 0,
                    "total_net": result[2] or 0,
                    "win_rate": (result[1] / result[0] * 100) if result[0] else 0
                }
            return {}
        finally:
            session.close()

    def get_high_rollers(self, min_bet: float = 500) -> pd.DataFrame:
        """Get high roller players."""
        session = self.Session()
        try:
            query = """
                SELECT
                    player_id,
                    COUNT(*) as sessions,
                    SUM(bet_amount) as total_bet,
                    AVG(bet_amount) as avg_bet,
                    SUM(win_amount) as total_win
                FROM player_activities
                WHERE bet_amount >= :min_bet
                AND timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
                GROUP BY player_id
                ORDER BY total_bet DESC
                LIMIT 50
            """
            df = pd.read_sql(query, session.bind, params={"min_bet": min_bet})
            return df
        finally:
            session.close()
