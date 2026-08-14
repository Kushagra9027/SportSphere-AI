from typing import Dict, Any, List
from backend.services import analytics_service

from backend.services.analytics_service import (
    get_h2h_analytics,
    get_team_strength_comparison,
    get_team_tactical_comparison,
    get_team_situational_comparison,
    get_team_recent_trend_comparison,
    get_team_recent_form_comparison,
    get_team_fielding_comparison,
)


def _add_advantage(
    advantages: List[Dict[str, Any]],
    category: str,
    metric: str,
    team1: str,
    team2: str,
    value1: float,
    value2: float,
    higher_is_better: bool = True,
) -> None:
    """Add an advantage when one team leads the other on a metric."""
    if value1 == value2:
        return

    if higher_is_better:
        better_team = team1 if value1 > value2 else team2
        better_value = max(value1, value2)
        opponent_value = min(value1, value2)
    else:
        better_team = team1 if value1 < value2 else team2
        better_value = min(value1, value2)
        opponent_value = max(value1, value2)

    advantages.append({
        "category": category,
        "team": better_team,
        "metric": metric,
        "team_value": better_value,
        "opponent_value": opponent_value,
        "difference": round(abs(value1 - value2), 2),
    })

# ============================================================
# PACE vs SPIN — BATTING
# ============================================================

def _compare_pace_spin_batting(team1: str, team2: str):
    t1 = analytics_service.get_team_pace_spin_batting(team1, "2026")
    t2 = analytics_service.get_team_pace_spin_batting(team2, "2026")

    advantages = []

    for style in ("pace", "spin"):
        s1 = t1.get("styles", {}).get(style)
        s2 = t2.get("styles", {}).get(style)

        if not s1 or not s2:
            continue

        sr1 = float(s1.get("strike_rate", 0))
        sr2 = float(s2.get("strike_rate", 0))

        if abs(sr1 - sr2) >= 3.0:
            _add_advantage(
                advantages,
                "batting_matchup",
                f"strike_rate_vs_{style}",
                team1, team2,
                sr1, sr2,
                True
            )

        dot1 = float(s1.get("dot_ball_percentage", 0))
        dot2 = float(s2.get("dot_ball_percentage", 0))

        if abs(dot1 - dot2) >= 1.0:
            _add_advantage(
                advantages,
                "batting_matchup",
                f"dot_ball_percentage_vs_{style}",
                team1, team2,
                dot1, dot2,
                False
            )

    return advantages


def _compare_pace_spin_bowling(team1: str, team2: str):
    t1 = analytics_service.get_team_pace_spin_bowling(team1, "2026")
    t2 = analytics_service.get_team_pace_spin_bowling(team2, "2026")

    advantages = []

    for style in ("pace", "spin"):
        s1 = t1.get("styles", {}).get(style)
        s2 = t2.get("styles", {}).get(style)

        if not s1 or not s2:
            continue

        economy1 = float(s1.get("economy", 0))
        economy2 = float(s2.get("economy", 0))

        if abs(economy1 - economy2) >= 0.20:
            _add_advantage(
                advantages,
                "bowling_matchup",
                f"{style}_economy",
                team1, team2,
                economy1, economy2,
                False
            )

        wickets1 = float(s1.get("wickets", 0))
        wickets2 = float(s2.get("wickets", 0))

        if abs(wickets1 - wickets2) >= 1.0:
            _add_advantage(
                advantages,
                "bowling_matchup",
                f"{style}_wickets",
                team1, team2,
                wickets1, wickets2,
                True
            )

        dot1 = float(s1.get("dot_ball_percentage", 0))
        dot2 = float(s2.get("dot_ball_percentage", 0))

        if abs(dot1 - dot2) >= 1.0:
            _add_advantage(
                advantages,
                "bowling_matchup",
                f"{style}_dot_ball_percentage",
                team1, team2,
                dot1, dot2,
                True
            )

    return advantages


def get_team_advantages(team1: str, team2: str) -> Dict[str, Any]:
    """
    Builds a statistical advantage report using the exact analytics
    functions already present in analytics_service.py.
    """

    h2h = get_h2h_analytics(team1, team2)
    strength = get_team_strength_comparison(team1, team2)
    tactics = get_team_tactical_comparison(team1, team2)
    situational = get_team_situational_comparison(team1, team2)
    recent_trend = get_team_recent_trend_comparison(team1, team2)
    recent_form = get_team_recent_form_comparison(team1, team2)
    fielding = get_team_fielding_comparison(team1, team2)

    pace_spin_batting = _compare_pace_spin_batting(
        team1, team2
    )

    pace_spin_bowling = _compare_pace_spin_bowling(
        team1, team2
    )

    advantages: List[Dict[str, Any]] = []

    # Head-to-head
    _add_advantage(
        advantages, "head_to_head", "wins", team1, team2,
        h2h["team1_wins"], h2h["team2_wins"]
    )
    _add_advantage(
        advantages, "head_to_head", "win_percentage", team1, team2,
        h2h["team1_win_pct"], h2h["team2_win_pct"]
    )

    # Overall strength
    strength1 = strength["team1"]
    strength2 = strength["team2"]

    _add_advantage(
        advantages, "batting", "run_rate", team1, team2,
        strength1["batting"]["run_rate"],
        strength2["batting"]["run_rate"]
    )
    _add_advantage(
        advantages, "batting", "average_runs", team1, team2,
        strength1["batting"]["average_runs"],
        strength2["batting"]["average_runs"]
    )
    _add_advantage(
        advantages, "batting", "boundary_percentage", team1, team2,
        strength1["batting"]["boundary_percentage"],
        strength2["batting"]["boundary_percentage"]
    )
    _add_advantage(
        advantages, "bowling", "economy", team1, team2,
        strength1["bowling"]["economy"],
        strength2["bowling"]["economy"],
        higher_is_better=False
    )
    _add_advantage(
        advantages, "bowling", "wickets", team1, team2,
        strength1["bowling"]["wickets"],
        strength2["bowling"]["wickets"]
    )
    _add_advantage(
        advantages, "bowling", "dot_ball_percentage", team1, team2,
        strength1["bowling"]["dot_ball_percentage"],
        strength2["bowling"]["dot_ball_percentage"]
    )
    _add_advantage(
        advantages, "overall", "win_percentage", team1, team2,
        strength1["win_percentage"], strength2["win_percentage"]
    )

    # Current recent form
    form1 = recent_form["team1"]
    form2 = recent_form["team2"]

    _add_advantage(
        advantages, "recent_form", "win_percentage", team1, team2,
        form1["win_percentage"], form2["win_percentage"]
    )
    _add_advantage(
        advantages, "recent_form", "momentum_change", team1, team2,
        form1["momentum_change"], form2["momentum_change"]
    )

    # Recent seasonal trend
    trend1 = recent_trend["team1"]
    trend2 = recent_trend["team2"]

    _add_advantage(
        advantages, "recent_trend", "average_win_percentage", team1, team2,
        trend1["average_win_percentage"],
        trend2["average_win_percentage"]
    )
    _add_advantage(
        advantages, "recent_trend", "first_to_last_change", team1, team2,
        trend1["first_to_last_change"],
        trend2["first_to_last_change"]
    )

    # Situational performance
    sit1 = situational["team1"]
    sit2 = situational["team2"]

    _add_advantage(
        advantages, "situational", "batting_first_win_percentage", team1, team2,
        sit1["batting_first"]["win_percentage"],
        sit2["batting_first"]["win_percentage"]
    )
    _add_advantage(
        advantages, "situational", "chasing_win_percentage", team1, team2,
        sit1["chasing"]["win_percentage"],
        sit2["chasing"]["win_percentage"]
    )
    _add_advantage(
        advantages, "situational", "toss_conversion_percentage", team1, team2,
        sit1["toss"]["conversion_percentage"],
        sit2["toss"]["conversion_percentage"]
    )

    # Match phases
    tactics1 = tactics["team1"]["phases"]
    tactics2 = tactics["team2"]["phases"]

    for phase in ("powerplay", "middle", "death"):
        phase1 = tactics1.get(phase, {})
        phase2 = tactics2.get(phase, {})

        batting1 = phase1.get("batting", {})
        batting2 = phase2.get("batting", {})
        bowling1 = phase1.get("bowling", {})
        bowling2 = phase2.get("bowling", {})

        if batting1 and batting2:
            _add_advantage(
                advantages, phase, "batting_run_rate", team1, team2,
                batting1.get("run_rate", 0.0),
                batting2.get("run_rate", 0.0)
            )

        if bowling1 and bowling2:
            _add_advantage(
                advantages, phase, "bowling_economy", team1, team2,
                bowling1.get("economy", 0.0),
                bowling2.get("economy", 0.0),
                higher_is_better=False
            )
            _add_advantage(
                advantages, phase, "dot_ball_percentage", team1, team2,
                bowling1.get("dot_ball_percentage", 0.0),
                bowling2.get("dot_ball_percentage", 0.0)
            )

    # Fielding
    field1 = fielding["team1"]
    field2 = fielding["team2"]

    for metric in (
        "catches_per_match",
        "run_outs_per_match",
        "stumpings_per_match",
        "fielding_dismissals_per_match",
    ):
        _add_advantage(
            advantages, "fielding", metric, team1, team2,
            field1[metric], field2[metric]
        )

    advantages.extend(pace_spin_batting)
    advantages.extend(pace_spin_bowling)

    team1_advantages = [x for x in advantages if x["team"] == team1]
    team2_advantages = [x for x in advantages if x["team"] == team2]

    return {
        "team1": team1,
        "team2": team2,
        "head_to_head": h2h,
        "strength": strength,
        "recent_form": recent_form,
        "recent_trend": recent_trend,
        "situational": situational,
        "tactics": tactics,
        "fielding": fielding,
        "pace_spin_batting": pace_spin_batting,
        "pace_spin_bowling": pace_spin_bowling,
        "advantages": advantages,
        "team1_advantages": team1_advantages,
        "team2_advantages": team2_advantages,
        "team1_advantage_count": len(team1_advantages),
        "team2_advantage_count": len(team2_advantages),
    }


def get_team_advantage_summary(team1: str, team2: str) -> Dict[str, Any]:
    """Returns the compact advantage result for frontend/API use."""

    report = get_team_advantages(team1, team2)

    c1 = report["team1_advantage_count"]
    c2 = report["team2_advantage_count"]

    if c1 > c2:
        leading_team = team1
    elif c2 > c1:
        leading_team = team2
    else:
        leading_team = None

    return {
        "team1": team1,
        "team2": team2,
        "leading_team": leading_team,
        "team1_advantage_count": c1,
        "team2_advantage_count": c2,
        "team1_advantages": report["team1_advantages"],
        "team2_advantages": report["team2_advantages"],
    }

# ============================================================
# FINAL SOURCE-BASED CALIBRATED SCORING
# ============================================================

CATEGORY_WEIGHTS = {
    "recent_form": 0.20,
    "recent_trend": 0.15,
    "current_matchup": 0.20,
    "tactical": 0.15,
    "overall_strength": 0.15,
    "fielding": 0.07,
    "situational": 0.05,
    "head_to_head": 0.03,
}


def _clip(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, float(value)))


def _relative_share(
    value1: float,
    value2: float,
    scale: float,
    higher_is_better: bool = True,
):
    """
    Convert the ACTUAL two-team values into a bounded 0..1 share.

    The important difference from the previous implementation:
    this does not score a metric from the existence of an advantage.
    It compares both actual values directly.

    A zero difference is 50/50.
    A normal difference produces a moderate edge.
    Very large differences asymptotically approach, but do not
    instantly become, 100/0.
    """

    a = float(value1)
    b = float(value2)

    if not higher_is_better:
        a, b = -a, -b

    if scale <= 0:
        return 0.5, 0.5

    # Logistic transform. This prevents ordinary cricket differences
    # such as 4.02 vs 3.90 from becoming absurdly large advantages.
    diff = (a - b) / scale

    # Stable logistic around 0.
    if diff >= 0:
        exp_neg = __import__("math").exp(-diff)
        share1 = 1.0 / (1.0 + exp_neg)
    else:
        exp_pos = __import__("math").exp(diff)
        share1 = exp_pos / (1.0 + exp_pos)

    return share1, 1.0 - share1


def _metric(
    name: str,
    value1: float,
    value2: float,
    scale: float,
    higher_is_better: bool = True,
):
    share1, share2 = _relative_share(
        value1,
        value2,
        scale,
        higher_is_better,
    )

    return {
        "metric": name,
        "team1_value": round(float(value1), 4),
        "team2_value": round(float(value2), 4),
        "team1_share": share1,
        "team2_share": share2,
    }


def _average_metrics(metrics):
    if not metrics:
        return 0.5, 0.5

    share1 = sum(
        x["team1_share"] for x in metrics
    ) / len(metrics)

    share2 = sum(
        x["team2_share"] for x in metrics
    ) / len(metrics)

    total = share1 + share2

    if total == 0:
        return 0.5, 0.5

    return share1 / total, share2 / total


def _recent_form_metrics(report):
    a = report["recent_form"]["team1"]
    b = report["recent_form"]["team2"]

    return [
        _metric(
            "win_percentage",
            a["win_percentage"],
            b["win_percentage"],
            20.0,
            True,
        ),
        _metric(
            "momentum_change",
            a["momentum_change"],
            b["momentum_change"],
            30.0,
            True,
        ),
    ]


def _recent_trend_metrics(report):
    a = report["recent_trend"]["team1"]
    b = report["recent_trend"]["team2"]

    return [
        _metric(
            "average_win_percentage",
            a["average_win_percentage"],
            b["average_win_percentage"],
            25.0,
            True,
        ),
        _metric(
            "first_to_last_change",
            a["first_to_last_change"],
            b["first_to_last_change"],
            30.0,
            True,
        ),
    ]


def _current_matchup_metrics(report):
    metrics = []

    for item in report["pace_spin_batting"]:
        # These records identify which team supplied team_value.
        if item["team"] == report["team1"]:
            v1 = item["team_value"]
            v2 = item["opponent_value"]
        else:
            v1 = item["opponent_value"]
            v2 = item["team_value"]

        name = item["metric"]

        if "strike_rate" in name:
            scale = 20.0
            higher = True
        elif "dot_ball_percentage" in name:
            scale = 7.0
            higher = False
        else:
            scale = 10.0
            higher = True

        metrics.append(
            _metric(
                name,
                v1,
                v2,
                scale,
                higher,
            )
        )

    for item in report["pace_spin_bowling"]:
        if item["team"] == report["team1"]:
            v1 = item["team_value"]
            v2 = item["opponent_value"]
        else:
            v1 = item["opponent_value"]
            v2 = item["team_value"]

        name = item["metric"]

        if "economy" in name:
            scale = 0.75
            higher = False
        elif "dot_ball_percentage" in name:
            scale = 7.0
            higher = True
        elif "wickets" in name:
            scale = 15.0
            higher = True
        else:
            scale = 10.0
            higher = True

        metrics.append(
            _metric(
                name,
                v1,
                v2,
                scale,
                higher,
            )
        )

    return metrics


def _tactical_metrics(report):
    a = report["tactics"]["team1"]["phases"]
    b = report["tactics"]["team2"]["phases"]

    metrics = []

    for phase in ("powerplay", "middle", "death"):
        pa = a.get(phase, {})
        pb = b.get(phase, {})

        ba = pa.get("batting", {})
        bb = pb.get("batting", {})

        boa = pa.get("bowling", {})
        bob = pb.get("bowling", {})

        metrics.append(
            _metric(
                f"{phase}_batting_run_rate",
                ba.get("run_rate", 0),
                bb.get("run_rate", 0),
                0.50,
                True,
            )
        )

        metrics.append(
            _metric(
                f"{phase}_bowling_economy",
                boa.get("economy", 0),
                bob.get("economy", 0),
                0.60,
                False,
            )
        )

        metrics.append(
            _metric(
                f"{phase}_bowling_dot_ball_percentage",
                boa.get("dot_ball_percentage", 0),
                bob.get("dot_ball_percentage", 0),
                5.0,
                True,
            )
        )

    return metrics


def _overall_strength_metrics(report):
    a = report["strength"]["team1"]
    b = report["strength"]["team2"]

    return [
        _metric(
            "batting_run_rate",
            a["batting"]["run_rate"],
            b["batting"]["run_rate"],
            0.75,
            True,
        ),
        _metric(
            "average_runs",
            a["batting"]["average_runs"],
            b["batting"]["average_runs"],
            15.0,
            True,
        ),
        _metric(
            "boundary_percentage",
            a["batting"]["boundary_percentage"],
            b["batting"]["boundary_percentage"],
            7.0,
            True,
        ),
        _metric(
            "bowling_economy",
            a["bowling"]["economy"],
            b["bowling"]["economy"],
            0.60,
            False,
        ),
        _metric(
            "bowling_wickets",
            a["bowling"]["wickets"],
            b["bowling"]["wickets"],
            100.0,
            True,
        ),
        _metric(
            "bowling_dot_ball_percentage",
            a["bowling"]["dot_ball_percentage"],
            b["bowling"]["dot_ball_percentage"],
            5.0,
            True,
        ),
        _metric(
            "win_percentage",
            a["win_percentage"],
            b["win_percentage"],
            20.0,
            True,
        ),
    ]


def _fielding_metrics(report):
    a = report["fielding"]["team1"]
    b = report["fielding"]["team2"]

    return [
        _metric(
            "catches_per_match",
            a["catches_per_match"],
            b["catches_per_match"],
            0.50,
            True,
        ),
        _metric(
            "run_outs_per_match",
            a["run_outs_per_match"],
            b["run_outs_per_match"],
            0.25,
            True,
        ),
        _metric(
            "stumpings_per_match",
            a["stumpings_per_match"],
            b["stumpings_per_match"],
            0.25,
            True,
        ),
        _metric(
            "fielding_dismissals_per_match",
            a["fielding_dismissals_per_match"],
            b["fielding_dismissals_per_match"],
            0.50,
            True,
        ),
    ]


def _situational_metrics(report):
    a = report["situational"]["team1"]
    b = report["situational"]["team2"]

    return [
        _metric(
            "batting_first_win_percentage",
            a["batting_first"]["win_percentage"],
            b["batting_first"]["win_percentage"],
            20.0,
            True,
        ),
        _metric(
            "chasing_win_percentage",
            a["chasing"]["win_percentage"],
            b["chasing"]["win_percentage"],
            20.0,
            True,
        ),
        _metric(
            "toss_conversion_percentage",
            a["toss"]["conversion_percentage"],
            b["toss"]["conversion_percentage"],
            20.0,
            True,
        ),
    ]


def _h2h_metrics(report):
    h = report["head_to_head"]

    return [
        _metric(
            "wins",
            h["team1_wins"],
            h["team2_wins"],
            15.0,
            True,
        ),
        _metric(
            "win_percentage",
            h["team1_win_pct"],
            h["team2_win_pct"],
            20.0,
            True,
        ),
    ]


def _score_categories(report):
    category_metrics = {
        "recent_form": _recent_form_metrics(report),
        "recent_trend": _recent_trend_metrics(report),
        "current_matchup": _current_matchup_metrics(report),
        "tactical": _tactical_metrics(report),
        "overall_strength": _overall_strength_metrics(report),
        "fielding": _fielding_metrics(report),
        "situational": _situational_metrics(report),
        "head_to_head": _h2h_metrics(report),
    }

    team1 = report["team1"]
    team2 = report["team2"]

    scores = {
        team1: 0.0,
        team2: 0.0,
    }

    details = {}

    for category, weight in CATEGORY_WEIGHTS.items():
        metrics = category_metrics[category]

        share1, share2 = _average_metrics(
            metrics
        )

        contribution1 = share1 * weight * 100
        contribution2 = share2 * weight * 100

        scores[team1] += contribution1
        scores[team2] += contribution2

        details[category] = {
            "weight_percentage": round(
                weight * 100,
                2,
            ),
            "team1_share": round(
                share1 * 100,
                2,
            ),
            "team2_share": round(
                share2 * 100,
                2,
            ),
            "team1_contribution": round(
                contribution1,
                2,
            ),
            "team2_contribution": round(
                contribution2,
                2,
            ),
            "metrics_count": len(metrics),
            "metrics": [
                {
                    "metric": m["metric"],
                    "team1_value": m["team1_value"],
                    "team2_value": m["team2_value"],
                    "team1_share": round(
                        m["team1_share"] * 100,
                        2,
                    ),
                    "team2_share": round(
                        m["team2_share"] * 100,
                        2,
                    ),
                }
                for m in metrics
            ],
        }

    return (
        {
            team1: round(scores[team1], 2),
            team2: round(scores[team2], 2),
        },
        details,
    )


def _build_decisive_factors(
    details,
    team1,
    team2,
):
    factors = []

    for category, detail in details.items():
        c1 = detail["team1_contribution"]
        c2 = detail["team2_contribution"]
        gap = abs(c1 - c2)

        if gap < 0.25:
            continue

        better = team1 if c1 > c2 else team2

        factors.append({
            "category": category,
            "advantage": better,
            "contribution_gap": round(
                gap,
                2,
            ),
            "team1_contribution": c1,
            "team2_contribution": c2,
        })

    factors.sort(
        key=lambda x: x["contribution_gap"],
        reverse=True,
    )

    return factors[:5]


def analyze_matchup(
    team1: str,
    team2: str,
) -> Dict[str, Any]:
    report = get_team_advantages(
        team1,
        team2,
    )

    scores, details = _score_categories(
        report
    )

    score1 = scores[team1]
    score2 = scores[team2]

    if score1 > score2:
        overall_edge = team1
    elif score2 > score1:
        overall_edge = team2
    else:
        overall_edge = "balanced"

    margin = abs(score1 - score2)

    if margin >= 18:
        confidence = "high"
    elif margin >= 8:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        **report,
        "scores": scores,
        "overall_edge": overall_edge,
        "confidence": confidence,
        "margin_percentage": round(
            margin,
            2,
        ),
        "category_scores": details,
        "decisive_factors": _build_decisive_factors(
            details,
            team1,
            team2,
        ),
    }


def get_team_advantage_summary(
    team1: str,
    team2: str,
) -> Dict[str, Any]:
    result = analyze_matchup(
        team1,
        team2,
    )

    return {
        "team1": team1,
        "team2": team2,
        "scores": result["scores"],
        "overall_edge": result["overall_edge"],
        "confidence": result["confidence"],
        "margin_percentage": result[
            "margin_percentage"
        ],
        "team1_advantage_count": result[
            "team1_advantage_count"
        ],
        "team2_advantage_count": result[
            "team2_advantage_count"
        ],
        "team1_advantages": result[
            "team1_advantages"
        ],
        "team2_advantages": result[
            "team2_advantages"
        ],
        "decisive_factors": result[
            "decisive_factors"
        ],
    }