"""Data extraction module."""
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
from faker import Faker
import random
from src.utils.logger import logger

fake = Faker()


class DataExtractor:
    """Extract and generate casino player data."""

    GAME_TYPES = ["SLOTS", "POKER", "BLACKJACK", "ROULETTE", "BACCARAT"]
    VIP_LEVELS = ["BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND"]
    DEVICE_TYPES = ["MOBILE", "DESKTOP", "TABLET"]
    COUNTRIES = ["US", "UK", "CA", "AU", "DE", "FR", "JP", "BR"]

    def __init__(self, n_players: int = 10000, n_activities: int = 100000):
        self.n_players = n_players
        self.n_activities = n_activities

    def generate_players(self) -> pd.DataFrame:
        """Generate synthetic player data."""
        logger.info(f"Generating {self.n_players} players...")

        players = []
        for i in range(self.n_players):
            # Registration date between 1-730 days ago
            reg_days_ago = random.randint(1, 730)
            registration_date = datetime.now() - timedelta(days=reg_days_ago)

            players.append({
                "player_id": f"PLY{str(i+1).zfill(8)}",
                "registration_date": registration_date,
                "age": random.randint(21, 75),
                "country": random.choice(self.COUNTRIES),
                "vip_level": random.choices(
                    self.VIP_LEVELS,
                    weights=[50, 25, 15, 7, 3]
                )[0],
                "status": random.choices(
                    ["ACTIVE", "SUSPENDED", "CLOSED"],
                    weights=[90, 5, 5]
                )[0]
            })

        df = pd.DataFrame(players)
        logger.info(f"Generated {len(df)} players")
        return df

    def generate_activities(self, players_df: pd.DataFrame) -> pd.DataFrame:
        """Generate synthetic player activity data."""
        logger.info(f"Generating {self.n_activities} activities...")

        activities = []
        player_ids = players_df["player_id"].tolist()

        for i in range(self.n_activities):
            # Random player
            player_id = random.choice(player_ids)

            # Get player registration date
            player_reg = players_df[players_df["player_id"] == player_id]["registration_date"].iloc[0]

            # Activity timestamp between registration and now
            days_since_reg = (datetime.now() - player_reg).days
            if days_since_reg < 1:
                continue

            activity_days_ago = random.randint(0, min(days_since_reg, 365))
            timestamp = datetime.now() - timedelta(days=activity_days_ago)

            # Add random time of day
            timestamp = timestamp.replace(
                hour=random.randint(0, 23),
                minute=random.randint(0, 59),
                second=random.randint(0, 59)
            )

            game_type = random.choice(self.GAME_TYPES)

            # Bet amounts vary by game type
            if game_type == "SLOTS":
                bet_amount = random.uniform(0.5, 100)
            elif game_type == "POKER":
                bet_amount = random.uniform(10, 500)
            elif game_type == "BLACKJACK":
                bet_amount = random.uniform(25, 250)
            elif game_type == "ROULELETTE":
                bet_amount = random.uniform(10, 200)
            else:  # BACCARAT
                bet_amount = random.uniform(50, 1000)

            # Win amount (with house edge)
            win_factor = random.uniform(0, 1.2)  # House edge ~5%
            win_amount = bet_amount * win_factor

            # Session duration
            session_duration = random.randint(60, 7200)

            activities.append({
                "activity_id": f"ACT{str(i+1).zfill(10)}",
                "player_id": player_id,
                "timestamp": timestamp,
                "game_type": game_type,
                "bet_amount": round(bet_amount, 2),
                "win_amount": round(win_amount, 2),
                "net_amount": round(win_amount - bet_amount, 2),
                "session_duration": session_duration,
                "device_type": random.choice(self.DEVICE_TYPES),
                "location": random.choice(self.COUNTRIES)
            })

        df = pd.DataFrame(activities)
        logger.info(f"Generated {len(df)} activities")
        return df

    def load_csv(self, file_path: str) -> pd.DataFrame:
        """Load data from CSV."""
        logger.info(f"Loading data from {file_path}")
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} rows")
        return df
