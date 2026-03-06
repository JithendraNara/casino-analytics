"""Data loading module."""
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.schemas.models import Base, Player, PlayerActivity, ChurnScore, EngagementMetrics
from src.utils.config import settings
from src.utils.logger import logger


class DataLoader:
    """Load data into database."""

    def __init__(self):
        self.engine = create_engine(settings.database_url)
        self.Session = sessionmaker(bind=self.engine)

    def init_db(self):
        """Initialize database tables."""
        Base.metadata.create_all(self.engine)
        logger.info("Database tables created")

    def load_players(self, df: pd.DataFrame) -> int:
        """Load player data into database."""
        session = self.Session()
        try:
            # Clear existing data
            session.query(Player).delete()

            players = []
            for _, row in df.iterrows():
                player = Player(
                    player_id=row["player_id"],
                    registration_date=row["registration_date"],
                    age=row.get("age"),
                    country=row.get("country"),
                    vip_level=row.get("vip_level", "BRONZE"),
                    status=row.get("status", "ACTIVE")
                )
                players.append(player)

            session.bulk_save_objects(players)
            session.commit()
            logger.info(f"Loaded {len(players)} players")
            return len(players)
        except Exception as e:
            session.rollback()
            logger.error(f"Error loading players: {e}")
            raise
        finally:
            session.close()

    def load_activities(self, df: pd.DataFrame) -> int:
        """Load activity data into database."""
        session = self.Session()
        try:
            # Clear existing data
            session.query(PlayerActivity).delete()

            activities = []
            for _, row in df.iterrows():
                activity = PlayerActivity(
                    activity_id=row["activity_id"],
                    player_id=row["player_id"],
                    timestamp=row["timestamp"],
                    game_type=row.get("game_type"),
                    bet_amount=row.get("bet_amount", 0),
                    win_amount=row.get("win_amount", 0),
                    net_amount=row.get("net_amount", 0),
                    session_duration=row.get("session_duration", 0),
                    device_type=row.get("device_type"),
                    location=row.get("location")
                )
                activities.append(activity)

            session.bulk_save_objects(activities)
            session.commit()
            logger.info(f"Loaded {len(activities)} activities")
            return len(activities)
        except Exception as e:
            session.rollback()
            logger.error(f"Error loading activities: {e}")
            raise
        finally:
            session.close()

    def load_churn_scores(self, df: pd.DataFrame) -> int:
        """Load churn scores into database."""
        session = self.Session()
        try:
            # Clear existing data
            session.query(ChurnScore).delete()

            churn_scores = []
            for _, row in df.iterrows():
                churn = ChurnScore(
                    player_id=row["player_id"],
                    churn_probability=row.get("churn_probability", 0),
                    risk_level=row.get("risk_level", "LOW"),
                    days_since_last_active=row.get("days_since_last", 0),
                    factors=row.get("factors", "")
                )
                churn_scores.append(churn)

            session.bulk_save_objects(churn_scores)
            session.commit()
            logger.info(f"Loaded {len(churn_scores)} churn scores")
            return len(churn_scores)
        except Exception as e:
            session.rollback()
            logger.error(f"Error loading churn scores: {e}")
            raise
        finally:
            session.close()

    def load_engagement_metrics(self, df: pd.DataFrame) -> int:
        """Load engagement metrics into database."""
        session = self.Session()
        try:
            # Clear existing data
            session.query(EngagementMetrics).delete()

            metrics = []
            for _, row in df.iterrows():
                metric = EngagementMetrics(
                    date=row["date"],
                    active_players=row.get("active_players", 0),
                    total_sessions=row.get("total_sessions", 0),
                    total_bet_amount=row.get("total_bet_amount", 0),
                    total_win_amount=row.get("total_win_amount", 0),
                    avg_session_duration=row.get("avg_session_duration", 0)
                )
                metrics.append(metric)

            session.bulk_save_objects(metrics)
            session.commit()
            logger.info(f"Loaded {len(metrics)} engagement metrics")
            return len(metrics)
        except Exception as e:
            session.rollback()
            logger.error(f"Error loading engagement metrics: {e}")
            raise
        finally:
            session.close()
