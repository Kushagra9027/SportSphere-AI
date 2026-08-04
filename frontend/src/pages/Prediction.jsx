import { useEffect, useState } from "react";
import api from "../services/api";

function Prediction() {
    const [teams, setTeams] = useState([]);
    const [venues, setVenues] = useState([]);

    const [battingTeam, setBattingTeam] = useState("");
    const [bowlingTeam, setBowlingTeam] = useState("");
    const [venue, setVenue] = useState("");
    const [tossWinner, setTossWinner] = useState("");
    const [tossDecision, setTossDecision] = useState("field");
    const [season, setSeason] = useState(2025);

    const [prediction, setPrediction] = useState(null);

    const teamYears = {
        "Chennai Super Kings": [2008, 2025],
        "Mumbai Indians": [2008, 2025],
        "Royal Challengers Bengaluru": [2008, 2025],
        "Kolkata Knight Riders": [2008, 2025],
        "Punjab Kings": [2008, 2025],
        "Rajasthan Royals": [2008, 2025],
        "Delhi Capitals": [2008, 2025],
        "Sunrisers Hyderabad": [2013, 2025],
        "Gujarat Titans": [2022, 2025],
        "Lucknow Super Giants": [2022, 2025],
        "Deccan Chargers": [2008, 2012],
        "Pune Warriors": [2011, 2013],
        "Rising Pune Supergiant": [2016, 2017],
        "Gujarat Lions": [2016, 2017],
        "Kochi Tuskers Kerala": [2011, 2011]
    };

    const validTeams = teams.filter((team) => {
        const years = teamYears[team];

        if (!years) return true;

        return (
            Number(season) >= years[0] &&
            Number(season) <= years[1]
        );
    });

    useEffect(() => {
        api
            .get("/prediction/teams")
            .then((res) => setTeams(res.data))
            .catch((err) => console.log(err));

        api
            .get("/prediction/venues")
            .then((res) => setVenues(res.data))
            .catch((err) => console.log(err));
    }, []);

    const handlePredict = async () => {
        try {
            const res = await api.get("/prediction/predict-match", {
                params: {
                    batting_team: battingTeam,
                    bowling_team: bowlingTeam,
                    venue: venue,
                    toss_winner: tossWinner,
                    toss_decision: tossDecision,
                    season: season,
                },
            });

            setPrediction(res.data);
        } catch (err) {
            console.log(err);
            alert("Prediction Failed");
        }
    };


    return (
        <div
            className="
            min-h-screen
            bg-gradient-to-br
            from-blue-950
            via-blue-900
            to-blue-700
            text-white
            flex
            items-center
            justify-center
            px-6
            pt-24
            pb-10
            "
        >
            <div className="w-full max-w-7xl">

                <div
                    className="
                    bg-white/10
                    backdrop-blur-md
                    border
                    border-white/20
                    rounded-3xl
                    p-6
                    mb-8
                    "
                >
                    <div className="text-center">
                        <p className="text-blue-200 uppercase tracking-widest">
                            Match Center
                        </p>

                        <div className="flex items-center justify-center gap-8 mt-4">
                            <div>
                                <h2 className="text-3xl font-bold">
                                    {battingTeam || "Select Team"}
                                </h2>
                            </div>

                            <div className="text-blue-300 text-2xl font-bold">
                                VS
                            </div>

                            <div>
                                <h2 className="text-3xl font-bold">
                                    {bowlingTeam || "Select Team"}
                                </h2>
                            </div>
                        </div>

                        <p className="text-blue-200 mt-4">
                            IPL {season}
                        </p>
                    </div>
                </div>

                <div
                    className="
                    grid
                    md:grid-cols-2
                    gap-8
                    "
                >
                    <div
                        className="
                        bg-white/10
                        backdrop-blur-md
                        border
                        border-white/20
                        rounded-3xl
                        p-8
                        shadow-2xl
                        "
                    >
                        <h1 className="text-3xl font-bold mb-6">
                            Match Prediction
                        </h1>

                        <div className="space-y-4">

                            <select
                                value={season}
                                onChange={(e) => {
                                    setSeason(Number(e.target.value));
                                    setBattingTeam("");
                                    setBowlingTeam("");
                                    setTossWinner("");
                                    setPrediction(null);
                                }}
                                className="
                                w-full
                                p-3
                                rounded-xl
                                bg-slate-900
                                border
                                border-blue-400
                                text-white
                                "
                            >
                                {Array.from(
                                    { length: 18 },
                                    (_, i) => 2008 + i
                                ).map((year) => (
                                    <option
                                        key={year}
                                        value={year}
                                    >
                                        IPL {year}
                                    </option>
                                ))}
                            </select>

                            <select
                                value={battingTeam}
                                onChange={(e) => setBattingTeam(e.target.value)}
                                className="
                                w-full
                                p-3
                                rounded-xl
                                bg-slate-900
                                border
                                border-blue-400
                                text-white
                                "
                            >
                                <option value="">
                                    Select Batting Team
                                </option>

                                {validTeams.map((team) => (
                                    <option
                                        key={team}
                                        value={team}
                                        disabled={team === bowlingTeam}
                                    >
                                        {team}
                                    </option>
                                ))}
                            </select>

                            <select
                                value={bowlingTeam}
                                onChange={(e) => setBowlingTeam(e.target.value)}
                                className="
                                w-full
                                p-3
                                rounded-xl
                                bg-slate-900
                                border
                                border-blue-400
                                text-white
                                "
                            >
                                <option value="">
                                    Select Bowling Team
                                </option>

                                {validTeams.map((team) => (
                                    <option
                                        key={team}
                                        value={team}
                                        disabled={team === battingTeam}
                                    >
                                        {team}
                                    </option>
                                ))}
                            </select>

                            <select
                                value={venue}
                                onChange={(e) => setVenue(e.target.value)}
                                className="
                                w-full
                                p-3
                                rounded-xl
                                bg-slate-900
                                border
                                border-blue-400
                                text-white
                                "
                            >
                                <option value="">
                                    Select Venue
                                </option>

                                {venues.map((v) => (
                                    <option
                                        key={v}
                                        value={v}
                                    >
                                        {v}
                                    </option>
                                ))}
                            </select>

                            <select
                                value={tossWinner}
                                onChange={(e) => setTossWinner(e.target.value)}
                                className="
                                w-full
                                p-3
                                rounded-xl
                                bg-slate-900
                                border
                                border-blue-400
                                text-white
                                "
                            >
                                <option value="">
                                    Select Toss Winner
                                </option>

                                {battingTeam && (
                                    <option value={battingTeam}>
                                        {battingTeam}
                                    </option>
                                )}

                                {bowlingTeam && (
                                    <option value={bowlingTeam}>
                                        {bowlingTeam}
                                    </option>
                                )}
                            </select>

                            <select
                                value={tossDecision}
                                onChange={(e) => setTossDecision(e.target.value)}
                                className="
                                w-full
                                p-3
                                rounded-xl
                                bg-slate-900
                                border
                                border-blue-400
                                text-white
                                "
                            >
                                <option value="field">
                                    Field First
                                </option>

                                <option value="bat">
                                    Bat First
                                </option>
                            </select>

                            <button
                                onClick={handlePredict}
                                disabled={
                                    !battingTeam ||
                                    !bowlingTeam ||
                                    !venue ||
                                    !tossWinner
                                }
                                className="
                                w-full
                                bg-blue-500
                                hover:bg-blue-400
                                hover:shadow-lg
                                hover:shadow-blue-500/30
                                text-white
                                font-bold
                                p-3
                                rounded-xl
                                transition
                                disabled:opacity-50
                                disabled:cursor-not-allowed
                                "
                            >
                                Predict Winner
                            </button>

                        </div>
                    </div>

                    <div
                        className="
                        bg-white/10
                        backdrop-blur-md
                        border
                        border-white/20
                        rounded-3xl
                        p-8
                        shadow-2xl
                        flex
                        flex-col
                        justify-center
                        "
                    >
                        {!prediction ? (
                            <div className="text-center">
                                <h2 className="text-4xl font-bold">
                                    SportSphere AI
                                </h2>

                                <p className="mt-4 text-blue-200">
                                    Select match details to generate prediction
                                </p>
                            </div>
                        ) : (
                            <>
                                <div className="text-center">
                                    <div className="text-blue-300 text-sm uppercase tracking-[0.3em]">
                                        Match Prediction
                                    </div>

                                    <h2 className="text-5xl font-bold text-white mt-4">
                                        {prediction.predicted_winner}
                                    </h2>
                                </div>

                                <div className="mt-10">
                                    <div className="flex justify-between mb-2 text-blue-200">
                                        <span>Prediction Confidence</span>
                                        <span>{prediction.confidence}%</span>
                                    </div>

                                    <div className="h-4 bg-white/20 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-blue-400"
                                            style={{
                                                width: `${prediction.confidence}%`,
                                            }}
                                        />
                                    </div>
                                </div>

                                <div className="mt-10 space-y-4">
                                    <div className="flex justify-between">
                                        <span className="text-blue-200">
                                            Toss Winner
                                        </span>

                                        <span>
                                            {prediction.match_info?.toss_winner}
                                        </span>
                                    </div>

                                    <div className="flex justify-between">
                                        <span className="text-blue-200">
                                            Toss Decision
                                        </span>

                                        <span>
                                            {prediction.match_info?.toss_decision}
                                        </span>
                                    </div>

                                    <div className="flex justify-between">
                                        <span className="text-blue-200">
                                            Venue
                                        </span>

                                        <span>
                                            {prediction.match_info?.venue}
                                        </span>
                                    </div>

                                    <div className="flex justify-between">
                                        <span className="text-blue-200">
                                            Season
                                        </span>

                                        <span>
                                            {prediction.match_info?.season}
                                        </span>
                                    </div>
                                </div>
                            </>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default Prediction;