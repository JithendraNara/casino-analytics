"""ETL pipeline orchestration."""
from src.etl.extract import DataExtractor
from src.etl.transform import DataTransformer
from src.etl.load import DataLoader
from src.utils.logger import logger


class ETLPipeline:
    """Main ETL pipeline for casino analytics."""

    def __init__(self, n_players: int = 10000, n_activities: int = 100000):
        self.n_players = n_players
        self.n_activities = n_activities
        self.extractor = DataExtractor(n_players, n_activities)
        self.transformer = DataTransformer()
        self.loader = DataLoader()

    def run_full_pipeline(self) -> dict:
        """Run the complete ETL pipeline."""
        logger.info("Starting ETL pipeline...")

        results = {}

        # Initialize database
        logger.info("Initializing database...")
        self.loader.init_db()

        # Extract
        logger.info("Extracting data...")
        players_df = self.extractor.generate_players()
        activities_df = self.extractor.generate_activities(players_df)

        results["extracted"] = {
            "players": len(players_df),
            "activities": len(activities_df)
        }

        # Transform
        logger.info("Transforming data...")
        players_df = self.transformer.clean_players(players_df)
        activities_df = self.transformer.clean_activities(activities_df)

        player_features = self.transformer.calculate_player_features(activities_df)
        churn_risk = self.transformer.identify_churn_risk_players(player_features)
        engagement_metrics = self.transformer.calculate_engagement_metrics(activities_df)

        results["transformed"] = {
            "players": len(players_df),
            "activities": len(activities_df),
            "churn_risk": len(churn_risk),
            "engagement_days": len(engagement_metrics)
        }

        # Load
        logger.info("Loading data...")
        self.loader.load_players(players_df)
        self.loader.load_activities(activities_df)
        self.loader.load_churn_scores(churn_risk)
        self.loader.load_engagement_metrics(engagement_metrics)

        results["loaded"] = {
            "players": len(players_df),
            "activities": len(activities_df),
            "churn_scores": len(churn_risk),
            "engagement_metrics": len(engagement_metrics)
        }

        logger.info("ETL pipeline completed successfully!")
        return results


def run_pipeline(n_players: int = 10000, n_activities: int = 100000):
    """Run the ETL pipeline."""
    pipeline = ETLPipeline(n_players, n_activities)
    return pipeline.run_full_pipeline()


if __name__ == "__main__":
    results = run_pipeline(10000, 100000)
    print(f"Pipeline results: {results}")
