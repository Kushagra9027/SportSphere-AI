import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

df=pd.read_csv("datasets/match_level_features.csv")

teams=pd.concat([
    df['batting_team'],
    df['bowling_team']
]).unique()

team_strength={}

for team in teams:

    played=df[
        (df['batting_team']==team)|
        (df['bowling_team']==team)
    ]

    wins=(played['match_won_by']==team).sum()

    strength=wins/len(played) if len(played)>0 else 0

    team_strength[team]=strength

df['batting_team_strength']=df['batting_team'].map(team_strength)

df['bowling_team_strength']=df['bowling_team'].map(team_strength)

X=df[
    [
        'batting_team',
        'bowling_team',
        'venue',
        'toss_winner',
        'toss_decision',
        'season',
        'batting_team_strength',
        'bowling_team_strength',
        'batting_team_form',
        'bowling_team_form',
        'batting_team_h2h',
        'bowling_team_h2h',
        'batting_team_venue_strength',
        'bowling_team_venue_strength'
    ]
].copy()

y=df['match_won_by'].copy()

encoders={}

cat_cols=[
    'batting_team',
    'bowling_team',
    'venue',
    'toss_winner',
    'toss_decision',
    'season'
]

for col in cat_cols:

    le=LabelEncoder()

    X[col]=le.fit_transform(
        X[col].astype(str)
    )

    encoders[col]=le

target_encoder=LabelEncoder()

y=target_encoder.fit_transform(
    y.astype(str)
)

X_train,X_test,y_train,y_test=train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model=RandomForestClassifier(
    n_estimators=500,
    max_depth=12,
    min_samples_split=5,
    random_state=42
)

model.fit(
    X_train,
    y_train
)

pred=model.predict(
    X_test
)

acc=accuracy_score(
    y_test,
    pred
)

print("\nAccuracy:",round(acc*100,2),"%")

importance=pd.DataFrame({
    "Feature":X.columns,
    "Importance":model.feature_importances_
})

print("\nFeature Importance:\n")

print(
    importance.sort_values(
        "Importance",
        ascending=False
    )
)

pickle.dump(
    model,
    open("ml_models/model.pkl","wb")
)

pickle.dump(
    encoders,
    open("ml_models/encoders.pkl","wb")
)

pickle.dump(
    target_encoder,
    open("ml_models/target_encoder.pkl","wb")
)

pickle.dump(
    team_strength,
    open("ml_models/team_strength.pkl","wb")
)

print("\nModel Saved Successfully")