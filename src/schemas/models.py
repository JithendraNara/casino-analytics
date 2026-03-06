"""Database models."""
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class Player(Base):
    """Player dimension table."""

    __tablename__ = "players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(String(50), unique=True, nullable=False, index=True)
    registration_date = Column(DateTime, nullable=False)
    age = Column(Integer)
    country = Column(String(100))
    vip_level = Column(String(20), default="BRONZE")
    status = Column(String(20), default="ACTIVE")  # ACTIVE, SUSPENDED, CLOSED
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    activities = relationship("PlayerActivity", back_populates="player")
    churn_scores = relationship("ChurnScore", back_populates="player")


class PlayerActivity(Base):
    """Player activity fact table."""

    __tablename__ = "player_activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    activity_id = Column(String(50), unique=True, nullable=False)
    player_id = Column(String(50), ForeignKey("players.player_id"), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    game_type = Column(String(50))  # SLOTS, POKER, BLACKJACK, ROULETTE, BACCARAT
    bet_amount = Column(Float, default=0)
    win_amount = Column(Float, default=0)
    net_amount = Column(Float)  # win_amount - bet_amount
    session_duration = Column(Integer)  # seconds
    device_type = Column(String(20))  # MOBILE, DESKTOP, TABLET
    location = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)

    player = relationship("Player", back_populates="activities")

    __table_args__ = (
        Index("idx_player_timestamp", "player_id", "timestamp"),
        Index("idx_game_type", "game_type"),
    )


class ChurnScore(Base):
    """Churn prediction scores."""

    __tablename__ = "churn_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(String(50), ForeignKey("players.player_id"), nullable=False, index=True)
    churn_probability = Column(Float, nullable=False)
    risk_level = Column(String(20))  # LOW, MEDIUM, HIGH, CRITICAL
    login_frequency_score = Column(Float)
    bet_volume_score = Column(Float)
    session_duration_score = Column(Float)
    days_since_last_active = Column(Integer)
    factors = Column(String(500))  # JSON string of contributing factors
    model_version = Column(String(20))
    calculated_at = Column(DateTime, default=datetime.now)

    player = relationship("Player", back_populates="churn_scores")


class EngagementMetrics(Base):
    """Daily engagement metrics."""

    __tablename__ = "engagement_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, index=True)
    total_players = Column(Integer)
    active_players = Column(Integer)
    new_players = Column(Integer)
    returning_players = Column(Integer)
    total_sessions = Column(Integer)
    avg_session_duration = Column(Float)
    total_bets = Column(Integer)
    total_bet_amount = Column(Float)
    total_win_amount = Column(Float)
    vip_players = Column(Integer)
    churned_players = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)
