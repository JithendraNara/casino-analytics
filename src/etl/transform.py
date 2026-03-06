"""Data transformation module."""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
from src.utils.logger import logger


class DataTransformer:
    """Transform and enrich casino player data."""

    def clean_players(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean player data."""
        df = df.copy()
        df = df.drop_duplicates(subset=["player_id"])
        df["age"] = df["age"].fillna(df["age"].median())
        df["country"] = df["country"].fillna("UNKNOWN")
        df["vip_level"] = df["vip_level"].fillna("BRONZE")
        df["status"] = df["status"].fillna("ACTIVE")
        df = df[(df["age"] >= 18) & (df["age"] <= 100)]
        logger.info(f"Cleaned player data: {len(df)} records")
        return df

    def clean_activities(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean activity data."""
        df = df.copy()
        df = df.drop_duplicates(subset=["activity_id"])
        df["bet_amount"] = df["bet_amount"].fillna(0)
        df["win_amount"] = df["win_amount"].fillna(0)
        df["net_amount"] = df["net_amount"].fillna(0)
        df["session_duration"] = df["session_duration"].fillna(0)
        df["game_type"] = df["game_type"].fillna("UNKNOWN")
        df["device_type"] = df["device_type"].fillna("UNKNOWN")
        df = df[df["bet_amount"] >= 0]
        df = df[df["session_duration"] >= 0]
        logger.info(f"Cleaned activity data: {len(df)} records")
        return df

    def calculate_engagement_metrics(self, activities_df: pd.DataFrame) -> pd.DataFrame:
        """Calculate daily engagement metrics."""
        logger.info("Calculating engagement metrics...")
        activities_df = activities_df.copy()
        activities_df["date"] = pd.to_datetime(activities_df["timestamp"]).dt.date
        daily_metrics = activities_df.groupby("date").agg({
            "player_id": "nunique",
            "activity_id": "count",
            "bet_amount": "sum",
            "win_amount": "sum",
            "session_duration": "mean"
        }).reset_index()
        daily_metrics.columns = [
            "date", "active_players", "total_sessions",
            "total_bet_amount", "total_win_amount", "avg_session_duration"
        ]
        logger.info(f"Calculated metrics for {len(daily_metrics)} days")
        return daily_metrics

    def calculate_player_features(self, activities_df: pd.DataFrame) -> pd.DataFrame:
        """Calculate features for each player for churn prediction."""
        logger.info("Calculating player features...")
        latest_date = activities_df["timestamp"].max()
        player_features = activities_df.groupby("player_id").agg({
            "activity_id": "count",
            "bet_amount": ["sum", "mean", "std"],
            "win_amount": ["sum", "mean"],
            "session_duration": ["mean", "std", "min", "max"],
            "timestamp": ["min", "max"],
            "game_type": "nunique"
        }).reset_index()
        player_features.columns = [
            "player_id", "total_activities", "total_bet", "avg_bet", "std_bet",
            "total_win", "avg_win", "avg_session_duration", "std_session",
            "min_session", "max_session", "first_activity", "last_activity",
            "unique_games"
        ]
        player_features["days_active"] = (
            player_features["last_activity"] - player_features["first_activity"]
        ).dt.days + 1
        player_features["days_since_last"] = (latest_date - player_features["last_activity"]).dt.days
        player_features["activities_per_day"] = (
            player_features["total_activities"] / player_features["days_active"]
        )
        player_features["avg_bet_per_session"] = (
            player_features["total_bet"] / player_features["total_activities"]
        )
        player_features["win_rate"] = (
            player_features["total_win"] / player_features["total_bet"]
        ).fillna(0)
        logger.info(f"Calculated features for {len(player_features)} players")
        return player_features

    def identify_churn_risk_players(
        self,
        player_features: pd.DataFrame,
        threshold_days: int = 14
    ) -> pd.DataFrame:
        """Identify players at risk of churning."""
        logger.info("Identifying churn risk players...")
        at_risk = player_features[
            player_features["days_since_last"] > threshold_days
        ].copy()
        at_risk["risk_score"] = (
            at_risk["days_since_last"] / 30 * 0.4 +
            (1 - at_risk["activities_per_day"] / at_risk["activities_per_day"].max()) * 0.3 +
            (1 - at_risk["avg_bet_per_session"] / at_risk["avg_bet_per_session"].max()) * 0.3
        )
        at_risk["risk_level"] = pd.cut(
            at_risk["risk_score"],
            bins=[0, 0.3, 0.5, 0.7, 1.0],
            labels=["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        )
        logger.info(f"Identified {len(at_risk)} at-risk players")
        return at_risk
