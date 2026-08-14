import os
import pandas as pd


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

PROFILE_PATH = os.path.join(
    BASE_DIR,
    "datasets",
    "bowler_profiles.csv"
)


VALID_STYLES = {
    "pace",
    "spin",
    "unknown"
}


def load_bowler_profiles():

    if not os.path.exists(PROFILE_PATH):
        raise FileNotFoundError(
            f"Bowler profile file not found: {PROFILE_PATH}"
        )

    profiles = pd.read_csv(
        PROFILE_PATH
    )

    required_columns = {
        "bowler",
        "bowling_style"
    }

    missing_columns = (
        required_columns -
        set(profiles.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    profiles["bowler"] = (
        profiles["bowler"]
        .astype(str)
        .str.strip()
    )

    profiles["bowling_style"] = (
        profiles["bowling_style"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    invalid_styles = (
        set(profiles["bowling_style"])
        - VALID_STYLES
    )

    if invalid_styles:
        raise ValueError(
            f"Invalid bowling styles: {invalid_styles}"
        )

    return profiles


def get_bowler_style_map():

    profiles = load_bowler_profiles()

    return dict(
        zip(
            profiles["bowler"],
            profiles["bowling_style"]
        )
    )


def get_bowler_style(bowler: str) -> str:

    style_map = get_bowler_style_map()

    return style_map.get(
        bowler,
        "unknown"
    )


def get_profile_summary():

    profiles = load_bowler_profiles()

    total = len(profiles)

    pace = int(
        (
            profiles["bowling_style"] == "pace"
        ).sum()
    )

    spin = int(
        (
            profiles["bowling_style"] == "spin"
        ).sum()
    )

    unknown = int(
        (
            profiles["bowling_style"] == "unknown"
        ).sum()
    )

    coverage = (
        (pace + spin) / total * 100
        if total > 0
        else 0.0
    )

    return {
        "total_bowlers": total,
        "pace": pace,
        "spin": spin,
        "unknown": unknown,
        "coverage_percentage": round(
            coverage,
            2
        )
    }