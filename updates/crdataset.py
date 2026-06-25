import pandas as pd

df=pd.read_csv("C:\\Users\\pkush\\SportSphere-AI\\datasets\\ipl.csv")
matches=df.drop_duplicates('match_id')

match_df=matches[
    [
        'match_id',
        'date',
        'season',
        'venue',
        'batting_team',
        'bowling_team',
        'toss_winner',
        'toss_decision',
        'match_won_by'
    ]
]

match_df=match_df.dropna(
    subset=[
        'batting_team',
        'bowling_team',
        'venue',
        'toss_winner',
        'toss_decision',
        'match_won_by'
    ]
)

match_df.to_csv(
    "datasets/match_level.csv",
    index=False
)

print(match_df.shape)
print(match_df.head())