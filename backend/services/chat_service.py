from typing import Dict, Any

from backend.services import llm_service

from backend.data_loader import df, players, teams, venues
from backend.services.entity_extractor import EntityExtractor
from backend.services import analytics_service


entity_extractor = EntityExtractor(
    players=players,
    teams=teams,
    venues=venues
)


# =========================================================
# ENTITY EXTRACTION
# =========================================================

def extract_entities(question: str):

    result = entity_extractor.extract_entities(question)

    return {
        "players": result["players"],
        "teams": result["teams"],
        "venues": result["venues"]
    }


def _resolved(items):

    return [
        item["entity"]
        for item in items
        if item.get("entity") is not None
    ]


def _ambiguous(items):

    return [
        item
        for item in items
        if item.get("match_type") == "ambiguous"
    ]


# =========================================================
# INTENT DETECTION
# =========================================================

def detect_intent(entities, question):

    players_found = _resolved(entities["players"])
    teams_found = _resolved(entities["teams"])
    venues_found = _resolved(entities["venues"])

    ambiguous_players = _ambiguous(
        entities["players"]
    )

    q = question.lower()

    # Ambiguous player
    if ambiguous_players:
        return "ambiguous_player"

    # Player vs Player
    if len(players_found) >= 2:
        return "player_vs_player"

    # Player vs Team
    if len(players_found) == 1 and len(teams_found) == 1:
        return "player_vs_team"

    # Team at Venue
    if len(teams_found) == 1 and len(venues_found) == 1:
        return "team_at_venue"

    # Team vs Team
    if len(teams_found) >= 2:

        if "predict" in q:
            return "prediction"

        return "team_vs_team"

    # Single Player
    if len(players_found) == 1:

        if "form" in q:
            return "player_form"

        if "summary" in q:
            return "player_summary"

        return "player"

    # Single Team
    if len(teams_found) == 1:

        if "form" in q or "performance" in q:
            return "team_form"

        if "predict" in q:
            return "prediction"

        return "team"

    # Venue
    if len(venues_found) == 1:
        return "venue"

    return "unknown"


# =========================================================
# PLAYER VS PLAYER
# =========================================================

def _player_vs_player(player1, player2):

    player1_as_batter = int(
        (
            (df["batter"] == player1) &
            (df["bowler"] == player2)
        ).sum()
    )

    player2_as_batter = int(
        (
            (df["batter"] == player2) &
            (df["bowler"] == player1)
        ).sum()
    )

    if player1_as_batter > 0:

        result = analytics_service.get_player_vs_player(
            player1,
            player2
        )

        result["role_resolution"] = {
            "batsman": player1,
            "bowler": player2
        }

        return result

    if player2_as_batter > 0:

        result = analytics_service.get_player_vs_player(
            player2,
            player1
        )

        result["role_resolution"] = {
            "batsman": player2,
            "bowler": player1
        }

        return result

    return {
        "error": "no_direct_matchup",
        "message": (
            f"{player1} and {player2} do not have "
            "a direct batting-vs-bowling matchup "
            "in the dataset."
        ),
        "players": [
            player1,
            player2
        ]
    }


# =========================================================
# RUN ANALYTICS
# =========================================================

def run_analytics(intent, entities):

    players_found = _resolved(
        entities["players"]
    )

    teams_found = _resolved(
        entities["teams"]
    )

    venues_found = _resolved(
        entities["venues"]
    )

    # -----------------------------------------------------
    # Ambiguous player
    # -----------------------------------------------------

    if intent == "ambiguous_player":

        return {
            "error": "ambiguous_player",
            "message": "The player name is ambiguous.",
            "candidates": entities["players"]
        }

    # -----------------------------------------------------
    # Player
    # -----------------------------------------------------

    if intent == "player":

        return analytics_service.get_player_summary(
            players_found[0]
        )

    # -----------------------------------------------------
    # Player Summary
    # -----------------------------------------------------

    if intent == "player_summary":

        return analytics_service.get_player_summary(
            players_found[0]
        )

    # -----------------------------------------------------
    # Player Form
    # -----------------------------------------------------

    if intent == "player_form":

        return analytics_service.get_player_form(
            players_found[0]
        )

    # -----------------------------------------------------
    # Player vs Team
    # -----------------------------------------------------

    if intent == "player_vs_team":

        player = players_found[0]
        team = teams_found[0]

        return analytics_service.get_batsman_vs_team(
            player,
            team
        )

    # -----------------------------------------------------
    # Player vs Player
    # -----------------------------------------------------

    if intent == "player_vs_player":

        return _player_vs_player(
            players_found[0],
            players_found[1]
        )

    # -----------------------------------------------------
    # Team at Venue
    # -----------------------------------------------------

    if intent == "team_at_venue":

        return analytics_service.get_team_at_venue(
            teams_found[0],
            venues_found[0]
        )

    # -----------------------------------------------------
    # Team
    # -----------------------------------------------------

    if intent == "team":

        return analytics_service.get_team_form(
            teams_found[0]
        )

    # -----------------------------------------------------
    # Team Form
    # -----------------------------------------------------

    if intent == "team_form":

        return analytics_service.get_team_form(
            teams_found[0]
        )

    # -----------------------------------------------------
    # Team vs Team
    # -----------------------------------------------------

    if intent == "team_vs_team":

        return analytics_service.get_h2h_analytics(
            teams_found[0],
            teams_found[1]
        )

    # -----------------------------------------------------
    # Venue
    # -----------------------------------------------------

    if intent == "venue":

        return analytics_service.get_venue_intelligence(
            venues_found[0]
        )

    # -----------------------------------------------------
    # Prediction
    # -----------------------------------------------------

    if intent == "prediction":

        return {
            "error": "prediction_not_implemented"
        }

    return {
        "error": "unknown_intent"
    }


# =========================================================
# DETERMINE WHETHER LLM IS NEEDED
# =========================================================

def needs_llm(question: str) -> bool:

    q = question.lower().strip()

    # These types of questions need natural-language
    # explanation from the LLM.

    llm_keywords = [
        "why",
        "explain",
        "explanation",
        "analyze",
        "analysis",
        "what does",
        "what do",
        "meaning",
        "interpret",
        "insight",
        "insights",
        "tell me why",
        "how good",
        "how impressive",
        "what can we learn",
        "what does this mean"
    ]

    for keyword in llm_keywords:

        if keyword in q:
            return True

    return False


# =========================================================
# DIRECT RESPONSE GENERATOR
# =========================================================

def generate_direct_response(
    question: str,
    intent: str,
    analytics: Dict[str, Any]
) -> str:

    # -----------------------------------------------------
    # PLAYER
    # -----------------------------------------------------

    if intent in ["player", "player_summary"]:

        player = analytics.get(
            "player",
            "The player"
        )

        runs = analytics.get("runs")
        balls = analytics.get("balls")
        fours = analytics.get("fours")
        sixes = analytics.get("sixes")
        strike_rate = analytics.get("strike_rate")

        if runs is not None:

            return (
                f"{player} has scored "
                f"{runs} runs in "
                f"{balls} balls, with "
                f"{fours} fours and "
                f"{sixes} sixes, "
                f"giving a strike rate of "
                f"{strike_rate}."
            )

    # -----------------------------------------------------
    # TEAM VS TEAM
    # -----------------------------------------------------

    if intent == "team_vs_team":

        team1 = analytics.get("team1")
        team2 = analytics.get("team2")

        matches = analytics.get("matches")

        team1_wins = analytics.get("team1_wins")
        team2_wins = analytics.get("team2_wins")

        team1_pct = analytics.get("team1_win_pct")
        team2_pct = analytics.get("team2_win_pct")

        if matches is not None:

            return (
                f"{team1} has played {matches} matches "
                f"against {team2}. "
                f"{team1} has won {team1_wins} "
                f"({team1_pct}%), while "
                f"{team2} has won {team2_wins} "
                f"({team2_pct}%)."
            )

    # -----------------------------------------------------
    # AMBIGUOUS PLAYER
    # -----------------------------------------------------

    if analytics.get("error") == "ambiguous_player":

        return analytics.get(
            "message",
            "The player name is ambiguous."
        )

    # -----------------------------------------------------
    # NO DIRECT MATCHUP
    # -----------------------------------------------------

    if analytics.get("error") == "no_direct_matchup":

        return analytics.get(
            "message",
            "No direct matchup was found."
        )

    # -----------------------------------------------------
    # GENERIC FALLBACK
    # -----------------------------------------------------

    if analytics.get("message"):

        return analytics["message"]

    return (
        "I found the analytics, but I couldn't "
        "format the result yet."
    )


# =========================================================
# MAIN QUESTION PROCESSOR
# =========================================================

def process_question(question: str) -> Dict[str, Any]:

    # -----------------------------------------------------
    # 1. Extract entities
    # -----------------------------------------------------

    entities = extract_entities(
        question
    )

    # -----------------------------------------------------
    # 2. Detect intent
    # -----------------------------------------------------

    intent = detect_intent(
        entities,
        question
    )

    # -----------------------------------------------------
    # 3. Run analytics
    # -----------------------------------------------------

    analytics = None

    if (
        intent != "ambiguous_player"
        and intent != "unknown"
    ):

        analytics = run_analytics(
            intent,
            entities
        )

    # -----------------------------------------------------
    # 4. Generate response
    # -----------------------------------------------------

    response = None

    if analytics:

        # ================================================
        # USE LLM ONLY WHEN ACTUALLY NEEDED
        # ================================================

        if needs_llm(question):

            response = llm_service.generate_analytics_response(
                question,
                analytics
            )

        # ================================================
        # OTHERWISE RESPOND DIRECTLY
        # ================================================

        else:

            response = generate_direct_response(
                question,
                intent,
                analytics
            )

    else:

        response = (
            "I couldn't find enough information "
            "to answer that question."
        )

    # -----------------------------------------------------
    # 5. Return complete response
    # -----------------------------------------------------

    return {
        "question": question,
        "intent": intent,
        "entities": entities,
        "analytics": analytics,
        "response": response
    }