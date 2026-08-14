from pathlib import Path
import pandas as pd
import pickle

# Resolve base project directory dynamically
BASE_DIR = Path(__file__).resolve().parent.parent

# 1. Load datasets
df = pd.read_csv(BASE_DIR / "datasets/ipl.csv", low_memory=False)
feature_df = pd.read_csv(BASE_DIR / "datasets/match_level_features.csv")

# 2. Clean team names in main dataset to ensure consistency across services
team_map = {
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiant": "Rising Pune Supergiants"
}
columns = ["batting_team", "bowling_team", "toss_winner", "match_won_by"]
for col in columns:
    df[col] = df[col].replace(team_map)

# 3. Load pickled ML models and encoders using context managers
with open(BASE_DIR / "ml_models/model.pkl", "rb") as f:
    model = pickle.load(f)

with open(BASE_DIR / "ml_models/encoders.pkl", "rb") as f:
    encoders = pickle.load(f)

with open(BASE_DIR / "ml_models/target_encoder.pkl", "rb") as f:
    target_encoder = pickle.load(f)

with open(BASE_DIR / "ml_models/team_strength.pkl", "rb") as f:
    team_strength = pickle.load(f)

players = sorted(
    pd.concat([
        df["batter"],
        df["bowler"]
    ]).dropna().unique().tolist()
)

teams = sorted(
    df["batting_team"]
    .dropna()
    .unique()
    .tolist()
)

venues = sorted(
    df["venue"]
    .dropna()
    .unique()
    .tolist()
)