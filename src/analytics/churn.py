"""Churn prediction module."""
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from src.schemas.models import Player, PlayerActivity, ChurnScore
from src.utils.config import settings
from src.utils.logger import logger


class ChurnPredictor:
    """Predict player churn."""

    def __init__(self):
        self.engine = create_engine(settings.database_url)
        self.Session = sessionmaker(bind=self.engine)
        self.model = None
        self.feature_names = []

    def prepare_features(self) -> tuple:
        """Prepare features for churn prediction."""
        session = self.Session()
        try:
            # Get all player activities
            query = """
                SELECT
                    player_id,
                    COUNT(*) as total_activities,
                    SUM(bet_amount) as total_bet,
                    AVG(bet_amount) as avg_bet,
                    AVG(session_duration) as avg_session,
                    MAX(timestamp) as last_activity,
                    MIN(timestamp) as first_activity,
                    COUNT(DISTINCT DATE(timestamp)) as active_days
                FROM player_activities
                GROUP BY player_id
            """
            df = pd.read_sql(query, session.bind)

            # Calculate derived features
            df["days_since_last"] = (pd.Timestamp.now() - pd.to_datetime(df["last_activity"])).dt.days
            df["days_active"] = (pd.to_datetime(df["last_activity"]) - pd.to_datetime(df["first_activity"])).dt.days + 1
            df["activities_per_day"] = df["total_activities"] / df["days_active"]

            # Create churn label (inactive for > 14 days = churned)
            df["churned"] = (df["days_since_last"] > 14).astype(int)

            # Features
            features = ["total_activities", "total_bet", "avg_bet", "avg_session",
                       "active_days", "days_since_last", "activities_per_day"]

            X = df[features].fillna(0)
            y = df["churned"]

            self.feature_names = features
            return X, y, df
        finally:
            session.close()

    def train_model(self, model_type: str = "gradient_boosting") -> dict:
        """Train churn prediction model."""
        logger.info("Training churn prediction model...")

        X, y, df = self.prepare_features()

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train model
        if model_type == "random_forest":
            self.model = RandomForestClassifier(
                n_estimators=100, max_depth=10, random_state=42
            )
        else:
            self.model = GradientBoostingClassifier(
                n_estimators=100, max_depth=5, random_state=42
            )

        self.model.fit(X_train, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        logger.info(f"Model trained with accuracy: {accuracy:.2%}")

        # Feature importance
        importance = pd.DataFrame({
            "feature": self.feature_names,
            "importance": self.model.feature_importances_
        }).sort_values("importance", ascending=False)

        return {
            "accuracy": accuracy,
            "feature_importance": importance.to_dict("records"),
            "total_samples": len(X),
            "churned_count": int(y.sum()),
            "active_count": int((y == 0).sum())
        }

    def predict_churn(self, player_ids: list = None) -> pd.DataFrame:
        """Predict churn for players."""
        if self.model is None:
            self.train_model()

        X, y, df = self.prepare_features()

        if player_ids:
            df = df[df["player_id"].isin(player_ids)]
            X = df[self.feature_names]

        # Predict probabilities
        probabilities = self.model.predict_proba(X)[:, 1]

        df["churn_probability"] = probabilities
        df["risk_level"] = pd.cut(
            probabilities,
            bins=[0, 0.3, 0.5, 0.7, 1.0],
            labels=["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        )

        return df[["player_id", "churn_probability", "risk_level", "days_since_last"]]

    def save_churn_scores(self, predictions: pd.DataFrame):
        """Save churn scores to database."""
        session = self.Session()
        try:
            # Clear existing scores
            session.query(ChurnScore).delete()

            scores = []
            for _, row in predictions.iterrows():
                score = ChurnScore(
                    player_id=row["player_id"],
                    churn_probability=row["churn_probability"],
                    risk_level=str(row["risk_level"]),
                    days_since_last_active=int(row.get("days_since_last", 0))
                )
                scores.append(score)

            session.bulk_save_objects(scores)
            session.commit()
            logger.info(f"Saved {len(scores)} churn scores")
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving churn scores: {e}")
        finally:
            session.close()
