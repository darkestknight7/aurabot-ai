import app

test_cases = [
    "i am not feeling well",
    "i am feeling well",
    "hi i am feeling well",
    "i am not happy",
    "feeling terrible today",
    "I have a fever and headache"
]

print("=== EMOTION ACCURACY TEST RESULTS ===")
for text in test_cases:
    result = app.analyze_emotion(text)
    response = app.generate_ai_chat_response([], text, result, language="English")
    print(f"Input: \"{text}\"")
    print(f"  -> Verdict: {result['classification']} ({result['dominant_emotion']})")
    print(f"  -> Bot Reply: \"{response[:90]}...\"\n")
