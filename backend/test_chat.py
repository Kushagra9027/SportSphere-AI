from backend.services.chat_service import process_question


questions = [
    "How did Bumrah perform against Kohli at Wankhede?",
    "Show me Virat Kohli stats",
    "Mumbai Indians performance at Wankhede",
    "Bumrah vs Rohit Sharma",
    "How did Bengaluru perform?"
]


for question in questions:

    print("\n" + "=" * 70)
    print(question)

    result = process_question(question)

    print(result)

