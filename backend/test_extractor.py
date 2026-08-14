from data_loader import players, teams, venues

from services.entity_extractor import EntityExtractor


extractor = EntityExtractor(
    players=players,
    teams=teams,
    venues=venues
)


questions = [

    "How did Bumrah perform against Kohli at Wankhede?",

    "Show me Virat Kohli stats",

    "Mumbai Indians performance at Wankhede",

    "Bumrah vs Rohit Sharma",

    "How did Bengaluru perform?",

]


for question in questions:

    print("\n" + "=" * 70)

    print("QUESTION:")
    print(question)

    result = extractor.extract_entities(
        question
    )

    print("\nPLAYERS:")
    print(result["players"])

    print("\nTEAMS:")
    print(result["teams"])

    print("\nVENUES:")
    print(result["venues"])
