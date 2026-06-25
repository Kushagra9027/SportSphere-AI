import pandas as pd

df=pd.read_csv("datasets/match_level_features.csv")

df=df.sort_values("date").reset_index(drop=True)

venue_played={}
venue_wins={}

batting_team_venue_strength=[]
bowling_team_venue_strength=[]

for _,row in df.iterrows():

    batting_team=row['batting_team']
    bowling_team=row['bowling_team']
    venue=row['venue']
    winner=row['match_won_by']

    bat_key=(batting_team,venue)
    bowl_key=(bowling_team,venue)

    bat_played=venue_played.get(bat_key,0)
    bat_wins=venue_wins.get(bat_key,0)

    bowl_played=venue_played.get(bowl_key,0)
    bowl_wins=venue_wins.get(bowl_key,0)

    bat_venue_strength=(
        bat_wins/bat_played
        if bat_played>0 else 0.5
    )

    bowl_venue_strength=(
        bowl_wins/bowl_played
        if bowl_played>0 else 0.5
    )

    batting_team_venue_strength.append(
        bat_venue_strength
    )

    bowling_team_venue_strength.append(
        bowl_venue_strength
    )

    venue_played[bat_key]=bat_played+1
    venue_played[bowl_key]=bowl_played+1

    venue_wins.setdefault(bat_key,0)
    venue_wins.setdefault(bowl_key,0)

    if winner==batting_team:
        venue_wins[bat_key]+=1

    elif winner==bowling_team:
        venue_wins[bowl_key]+=1

df['batting_team_venue_strength']=(
    batting_team_venue_strength
)

df['bowling_team_venue_strength']=(
    bowling_team_venue_strength
)

df.to_csv(
    "datasets/match_level_features.csv",
    index=False
)

print(
    df[
        [
            'batting_team',
            'bowling_team',
            'venue',
            'batting_team_venue_strength',
            'bowling_team_venue_strength'
        ]
    ].head(20)
)

print("\nVenue Strength Added Successfully")