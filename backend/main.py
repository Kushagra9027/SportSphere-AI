from starlette import responses
from fastapi import FastAPI,HTTPException
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
import os
import requests
from dotenv import load_dotenv
app = FastAPI()
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR=Path(__file__).resolve().parent.parent

feature_df=pd.read_csv(
    BASE_DIR/"datasets/match_level_features.csv"
)


model=pickle.load(
    open("../ml_models/model.pkl","rb")
)

encoders=pickle.load(
    open("../ml_models/encoders.pkl","rb")
)

target_encoder=pickle.load(
    open("../ml_models/target_encoder.pkl","rb")
)

team_strength=pickle.load(
    open("../ml_models/team_strength.pkl","rb")
)
# Load dataset
df = pd.read_csv(BASE_DIR/"datasets/ipl.csv", low_memory=False)

team_map = {

    "Royal Challengers Bangalore":
    "Royal Challengers Bengaluru",

    "Rising Pune Supergiant":
    "Rising Pune Supergiants"
}

columns = [
    "batting_team",
    "bowling_team",
    "toss_winner",
    "match_won_by"
]

for col in columns:
    df[col] = df[col].replace(team_map)
# Home Route
@app.get("/")
def home():
    return {
        "message": "SportSphere AI Backend Running"
    }

# Total Matches
@app.get("/matches/count")
def total_matches():

    return {
        "total_matches": int(df["match_id"].nunique())
    }

# Top Batsmen
@app.get("/top-batsmen")
def top_batsmen():

    top = (
        df.groupby("batter")["runs_batter"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    return top.to_dict()

# Most Sixes
@app.get("/most-sixes")
def most_sixes():

    sixes = (
        df[df["runs_batter"] == 6]
        .groupby("batter")
        .size()
        .sort_values(ascending=False)
        .head(10)
    )

    return sixes.to_dict()

# Top Bowlers
@app.get("/top-bowlers")
def top_bowlers():

    wickets = (
        df[df["bowler_wicket"] == 1]
        .groupby("bowler")
        .size()
        .sort_values(ascending=False)
        .head(10)
    )

    return wickets.to_dict()

# Team Runs
@app.get("/team-runs")
def team_runs():

    runs = (
        df.groupby("batting_team")["runs_total"]
        .sum()
        .sort_values(ascending=False)
    )

    return runs.to_dict()

#Strike Rate
@app.get("/strike-rate")
# pyrefly: ignore [parse-error]
def strike_rate():
    st1=df.groupby('batter')['runs_batter'].sum()
    st2=df.groupby('batter')['balls_faced'].sum()
    str=(st1/st2)*100
    str=str[st2>=100]
    return str.sort_values(ascending=False).head(10).round(2).to_dict()

#summary
@app.get("/plsum/{player}")
# pyrefly: ignore [parse-error]
def plsum(player:str):
    player_df=df[df['batter']==player]
    runs=player_df['runs_batter'].sum()
    balls=player_df['balls_faced'].sum()
    fours=player_df[player_df['runs_batter']==4].shape[0]
    sixes=player_df[player_df['runs_batter']==6].shape[0]
    strike_rate = (runs / balls) * 100 if balls > 0 else 0

    return {
        "player": player,
        "runs": int(runs),
        "balls": int(balls),
        "fours": int(fours),
        "sixes": int(sixes),
        "strike_rate": round(strike_rate, 2)
    }

#toss-win
@app.get("/toss_win")
def toss_win():
    matches = df.drop_duplicates(subset="match_id")
    toss = (
        matches.groupby("toss_winner")
        .size()
        .sort_values(ascending=False)
    )

    return toss.to_dict()

#toss_win to match_win
@app.get('/t-mwin')
def tmwin():
    matches = df.drop_duplicates(subset="match_id")
    toss_match_win = matches[
        matches['toss_winner'] == matches['match_won_by']
    ]
    result = (
        toss_match_win
        .groupby('toss_winner')['match_id']
        .nunique()
        .sort_values(ascending=False)
    )
    return result.to_dict()

@app.get("/venue/{venue}")
def venue_details(venue: str):

    matches = df.drop_duplicates(subset="match_id")

    venue_matches = matches[matches["venue"] == venue]

    total_matches = venue_matches["match_id"].nunique()

    toss_winner_won = (
        venue_matches[
            venue_matches["toss_winner"] ==
            venue_matches["match_won_by"]
        ]
        .shape[0]
    )

    toss_impact = (
        toss_winner_won / total_matches * 100
        if total_matches > 0 else 0
    )

    return {
        "venue": venue,
        "matches": total_matches,
        "toss_win_match_win_percentage":
            round(toss_impact, 2)
    }

@app.get("/batsman_vs_team/{player}/{team}")
def bvsteam(player:str,team:str):
    player_df=df[df['batter']==player]
    team_df=player_df[player_df['bowling_team']==team]
    runs=team_df['runs_batter'].sum()
    balls=team_df['balls_faced'].sum()
    fours=team_df[team_df['runs_batter']==4].shape[0]
    sixes=team_df[team_df['runs_batter']==6].shape[0]
    strike_rate = (runs / balls) * 100 if balls > 0 else 0
    return {
        "player": player,
        "team": team,
        "runs": int(runs),
        "balls": int(balls),
        "fours": int(fours),
        "sixes": int(sixes),
        "strike_rate": round(strike_rate, 2)
    }

@app.get("/bowler_vs_team/{player}/{team}")
def bovsteam(player: str, team: str):

    teamdf = df[
        (df['bowler'] == player) &
        (df['batting_team'] == team)
    ]

    wickets = teamdf['bowler_wicket'].sum()

    runs = teamdf['runs_batter'].sum()

    balls = len(teamdf)

    economy = (runs * 6 / balls) if balls > 0 else 0

    average=runs/wickets if wickets>0 else 0

    return {
        "bowler": player,
        "opposition": team,
        "wickets": int(wickets),
        "runs_conceded": int(runs),
        "balls_bowled": int(balls),
        "economy": round(economy, 2),
        "average": round(average, 2)
    }

@app.get("/p_v_p/{batsman}/{bowler}")
def htoh(batsman:str,bowler:str):
    wdf=df[
        (df['batter']==batsman)&
        (df['bowler']==bowler)
    ]

    runs=wdf['runs_batter'].sum()
    balls=wdf['balls_faced'].sum()
    matches=wdf['match_id'].nunique()

    fours=wdf[wdf['runs_batter']==4].shape[0]
    sixes=wdf[wdf['runs_batter']==6].shape[0]

    dismissals=wdf['bowler_wicket'].sum()
    dot_balls=wdf[wdf['runs_batter']==0].shape[0]

    strike_rate=(runs/balls)*100 if balls>0 else 0
    batting_average=runs/dismissals if dismissals>0 else runs
    bowler_economy=(runs*6/balls) if balls>0 else 0
    bowler_strike_rate=balls/dismissals if dismissals>0 else 0

    dot_ball_percentage=(dot_balls/balls)*100 if balls>0 else 0

    boundary_runs=(fours*4)+(sixes*6)
    boundary_percentage=(boundary_runs/runs)*100 if runs>0 else 0

    balls_per_boundary=balls/(fours+sixes) if (fours+sixes)>0 else 0
    return {
    "batsman":batsman,
    "bowler":bowler,
    "matches":int(matches),

    "batting":{
        "runs":int(runs),
        "balls":int(balls),
        "fours":int(fours),
        "sixes":int(sixes),
        "average":round(batting_average,2),
        "strike_rate":round(strike_rate,2),
        "boundary_percentage":round(boundary_percentage,2),
        "balls_per_boundary":round(balls_per_boundary,2)
    },

    "bowling":{
        "wickets":int(dismissals),
        "dot_balls":int(dot_balls),
        "economy":round(bowler_economy,2),
        "strike_rate":round(bowler_strike_rate,2),
        "dot_ball_percentage":round(dot_ball_percentage,2)
    }
}

@app.get("/player-form/{player}")
def player_form(player:str):

    pdf=df[df['batter']==player]

    scores=(
        pdf.groupby('match_id')['runs_batter']
        .sum()
    )

    last_10=scores.tail(10)

    avg=last_10.mean()

    hundreds=(last_10>=100).sum()
    fifties=((last_10>=50)&(last_10<100)).sum()

    return {
        "player":player,
        "last_10_scores":[int(i) for i in last_10],
        "average":round(avg,2),
        "50s":int(fifties),
        "100s":int(hundreds),
        "highest_score":int(last_10.max())
    }

@app.get("/team-form/{team}")
def team_form(team:str):

    matches=df.drop_duplicates('match_id')

    team_matches=matches[
        (matches['batting_team']==team)|
        (matches['bowling_team']==team)
    ]

    team_matches=team_matches.sort_values('date')

    recent=team_matches.tail(10)

    results=[]

    for winner in recent['match_won_by']:
        if winner==team:
            results.append("W")
        else:
            results.append("L")

    win_pct=(results.count("W")/len(results))*100 if len(results)>0 else 0

    return {
        "team":team,
        "last_10_results":results,
        "win_percentage":round(win_pct,2)
    }

@app.get("/h2h/{team1}/{team2}")
def h2h(team1:str,team2:str):

    matches=df.drop_duplicates('match_id')

    h2h_matches=matches[
        (
            (matches['batting_team']==team1)&
            (matches['bowling_team']==team2)
        )
        |
        (
            (matches['batting_team']==team2)&
            (matches['bowling_team']==team1)
        )
    ]

    total=h2h_matches['match_id'].nunique()

    team1_wins=(h2h_matches['match_won_by']==team1).sum()
    team2_wins=(h2h_matches['match_won_by']==team2).sum()

    return {
        "team1":team1,
        "team2":team2,
        "matches":int(total),
        "team1_wins":int(team1_wins),
        "team2_wins":int(team2_wins),
        "team1_win_pct":round((team1_wins/total)*100,2) if total>0 else 0,
        "team2_win_pct":round((team2_wins/total)*100,2) if total>0 else 0
    }

@app.get("/venue-intelligence/{venue}")
def venue_intelligence(venue:str):

    vdf=df[df['venue']==venue]

    matches=vdf.drop_duplicates('match_id')

    total_matches=matches['match_id'].nunique()

    toss_match_win=(
        matches['toss_winner']==matches['match_won_by']
    ).sum()

    toss_impact=(
        toss_match_win/total_matches*100
        if total_matches>0 else 0
    )

    bat_first=matches[matches['toss_decision']=="bat"]

    field_first=matches[matches['toss_decision']=="field"]

    bat_first_wins=(
        bat_first['match_won_by']==bat_first['batting_team']
    ).sum()

    field_first_wins=(
        field_first['match_won_by']==field_first['bowling_team']
    ).sum()

    bat_first_pct=(
        bat_first_wins/len(bat_first)*100
        if len(bat_first)>0 else 0
    )

    field_first_pct=(
        field_first_wins/len(field_first)*100
        if len(field_first)>0 else 0
    )

    chasing_success=field_first_pct
    defending_success=bat_first_pct

    avg_target=(
        vdf.groupby('match_id')['runs_target']
        .max()
        .dropna()
        .mean()
    )

    avg_target=0 if pd.isna(avg_target) else round(avg_target,2)

    avg_first_innings=(
        vdf[vdf['innings']==1]
        .groupby('match_id')['team_runs']
        .max()
        .mean()
    )

    avg_first_innings=0 if pd.isna(avg_first_innings) else round(avg_first_innings,2)

    avg_second_innings=(
        vdf[vdf['innings']==2]
        .groupby('match_id')['team_runs']
        .max()
        .mean()
    )

    avg_second_innings=0 if pd.isna(avg_second_innings) else round(avg_second_innings,2)

    innings_scores=(
        vdf.groupby(['match_id','innings'])['team_runs']
        .max()
    )

    highest_team_total=int(innings_scores.max())

    valid_scores=innings_scores[innings_scores>=50]

    lowest_team_total=int(valid_scores.min()) if len(valid_scores)>0 else 0

    successful_chases=[]
    successful_defences=[]

    for match_id in vdf['match_id'].unique():

        match=vdf[vdf['match_id']==match_id]

        innings1=match[match['innings']==1]
        innings2=match[match['innings']==2]

        if len(innings1)==0 or len(innings2)==0:
            continue

        first_team=innings1['batting_team'].iloc[0]
        second_team=innings2['batting_team'].iloc[0]

        winner=match['match_won_by'].iloc[0]

        first_score=innings1['team_runs'].max()
        second_score=innings2['team_runs'].max()

        if winner==first_team:
            successful_defences.append(first_score)

        elif winner==second_team:
            successful_chases.append(second_score)

    highest_successful_chase=max(successful_chases) if successful_chases else 0

    lowest_successful_defence=min(successful_defences) if successful_defences else 0

    if chasing_success>55:
        venue_type="Chasing Friendly"
    elif defending_success>55:
        venue_type="Defending Friendly"
    else:
        venue_type="Balanced"

    return {
        "venue":venue,
        "venue_type":venue_type,
        "matches":int(total_matches),

        "toss_impact_percentage":round(toss_impact,2),

        "bat_first_win_percentage":round(bat_first_pct,2),
        "field_first_win_percentage":round(field_first_pct,2),

        "chasing_success_percentage":round(chasing_success,2),
        "defending_success_percentage":round(defending_success,2),

        "average_target":avg_target,

        "average_first_innings_score":avg_first_innings,
        "average_second_innings_score":avg_second_innings,

        "highest_team_total":highest_team_total,
        "lowest_team_total":lowest_team_total,

        "highest_successful_chase":int(highest_successful_chase),
        "lowest_successful_defence":int(lowest_successful_defence)
    }

@app.get("/compare/{player1}/{player2}")
def compare(player1:str,player2:str):

    p1=df[df['batter']==player1]
    p2=df[df['batter']==player2]

    p1_runs=p1['runs_batter'].sum()
    p2_runs=p2['runs_batter'].sum()

    p1_balls=p1['balls_faced'].sum()
    p2_balls=p2['balls_faced'].sum()

    p1_sr=(p1_runs/p1_balls)*100 if p1_balls>0 else 0
    p2_sr=(p2_runs/p2_balls)*100 if p2_balls>0 else 0

    return {
        "player1":{
            "name":player1,
            "runs":int(p1_runs),
            "balls":int(p1_balls),
            "strike_rate":round(p1_sr,2)
        },
        "player2":{
            "name":player2,
            "runs":int(p2_runs),
            "balls":int(p2_balls),
            "strike_rate":round(p2_sr,2)
        }
    }
def get_team_strength(team):

    matches=feature_df[
        (feature_df['batting_team']==team)|
        (feature_df['bowling_team']==team)
    ]

    if len(matches)==0:
        return 0.5

    wins=(matches['match_won_by']==team).sum()

    return wins/len(matches)

def get_form(team):

    matches=feature_df[
        (feature_df['batting_team']==team)|
        (feature_df['bowling_team']==team)
    ].tail(5)

    if len(matches)==0:
        return 0.5

    wins=(matches['match_won_by']==team).sum()

    return wins/len(matches)

def get_h2h(team1,team2):

    matches=feature_df[
        (
            (feature_df['batting_team']==team1)&
            (feature_df['bowling_team']==team2)
        )|
        (
            (feature_df['batting_team']==team2)&
            (feature_df['bowling_team']==team1)
        )
    ]

    if len(matches)==0:
        return 0.5,0.5

    team1_wins=(matches['match_won_by']==team1).sum()
    team2_wins=(matches['match_won_by']==team2).sum()

    total=team1_wins+team2_wins

    if total==0:
        return 0.5,0.5

    return (
        team1_wins/total,
        team2_wins/total
    )

def get_venue_strength(team,venue):

    matches=feature_df[
        (
            (
                feature_df['batting_team']==team
            )|
            (
                feature_df['bowling_team']==team
            )
        )&
        (
            feature_df['venue']==venue
        )
    ]

    if len(matches)==0:
        return 0.5

    wins=(matches['match_won_by']==team).sum()

    return wins/len(matches)

@app.get("/predict-match")
def predict_match(
    batting_team:str,
    bowling_team:str,
    venue:str,
    toss_winner:str,
    toss_decision:str,
    season:int
):



    batting_team_strength=get_team_strength(
        batting_team
    )

    bowling_team_strength=get_team_strength(
        bowling_team
    )

    batting_team_form=get_form(
        batting_team
    )

    bowling_team_form=get_form(
        bowling_team
    )

    batting_team_h2h,bowling_team_h2h=get_h2h(
        batting_team,
        bowling_team
    )

    batting_team_venue_strength=get_venue_strength(
        batting_team,
        venue
    )

    bowling_team_venue_strength=get_venue_strength(
        bowling_team,
        venue
    )

    X=pd.DataFrame({

        "batting_team":[
            encoders["batting_team"]
            .transform([batting_team])[0]
        ],

        "bowling_team":[
            encoders["bowling_team"]
            .transform([bowling_team])[0]
        ],

        "venue":[
            encoders["venue"]
            .transform([venue])[0]
        ],

        "toss_winner":[
            encoders["toss_winner"]
            .transform([toss_winner])[0]
        ],

        "toss_decision":[
            encoders["toss_decision"]
            .transform([toss_decision])[0]
        ],

        "season":[season],

        "batting_team_strength":[
            batting_team_strength
        ],

        "bowling_team_strength":[
            bowling_team_strength
        ],

        "batting_team_form":[
            batting_team_form
        ],

        "bowling_team_form":[
            bowling_team_form
        ],

        "batting_team_h2h":[
            batting_team_h2h
        ],

        "bowling_team_h2h":[
            bowling_team_h2h
        ],

        "batting_team_venue_strength":[
            batting_team_venue_strength
        ],

        "bowling_team_venue_strength":[
            bowling_team_venue_strength
        ]

    })

    pred=model.predict(X)

    winner=target_encoder.inverse_transform(
        pred
    )[0]

    confidence=round(
        max(
            model.predict_proba(X)[0]
        )*100,
        2
    )

    return {
    "predicted_winner":winner,
    "confidence":confidence,

    "match_info":{
        "batting_team":batting_team,
        "bowling_team":bowling_team,
        "venue":venue,
        "toss_winner":toss_winner,
        "toss_decision":toss_decision,
        "season":season
    },

    "features":{
        "batting_team_strength":round(
            batting_team_strength,
            3
        ),

        "bowling_team_strength":round(
            bowling_team_strength,
            3
        ),

        "batting_team_form":round(
            batting_team_form,
            3
        ),

        "bowling_team_form":round(
            bowling_team_form,
            3
        ),

        "batting_team_h2h":round(
            batting_team_h2h,
            3
        ),

        "bowling_team_h2h":round(
            bowling_team_h2h,
            3
        ),

        "batting_team_venue_strength":round(
            batting_team_venue_strength,
            3
        ),

        "bowling_team_venue_strength":round(
            bowling_team_venue_strength,
            3
        )
    }
}

@app.get("/teams")
def teams():
    teams=sorted(
        df['batting_team']
        .dropna()
        .unique()
        .tolist()
    )

    return teams

@app.get("/venues")
def venues():
    venues=sorted(
        df['venue']
        .dropna()
        .unique()
        .tolist()
    )

    return venues

@app.get("/players")
def players():

    players=pd.concat([
        df['batter'],
        df['bowler']
    ]).dropna().unique()

    return sorted(players.tolist())

@app.get("/model-info")
def model_info():

    return {
        "model":"Random Forest",
        "accuracy":"55.65%",
        "features":[
            "team_strength",
            "form",
            "h2h",
            "venue_strength"
        ]
    }
@app.get("/sports-news")
def get_sports_news():

    cricket_url = (
        f"https://newsapi.org/v2/everything?"
        f"q=cricket"
        f"&pageSize=5"
        f"&apiKey={NEWS_API_KEY}"
    )

    football_url = (
        f"https://newsapi.org/v2/everything?"
        f"q=soccer"
        f"&pageSize=5"
        f"&apiKey={NEWS_API_KEY}"
    )

    cricket_articles = requests.get(cricket_url).json().get("articles", [])
    football_articles = requests.get(football_url).json().get("articles", [])

    news = []

    max_len = max(
        len(cricket_articles),
        len(football_articles)
    )

    for i in range(max_len):

        if i < len(cricket_articles):
            article = cricket_articles[i]

            news.append({
                "title": article.get("title"),
                "url": article.get("url"),
                "image": article.get("urlToImage"),
                "source": article.get("source", {}).get("name"),
                "sport": "Cricket"
            })

        if i < len(football_articles):
            article = football_articles[i]

            news.append({
                "title": article.get("title"),
                "url": article.get("url"),
                "image": article.get("urlToImage"),
                "source": article.get("source", {}).get("name"),
                "sport": "Football"
            })

    return {"news": news}