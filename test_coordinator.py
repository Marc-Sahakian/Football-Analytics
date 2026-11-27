
from coordinator import ask

question = "Explain how a team can use pressing intensity and defensive positioning to win the ball back."

messages = [
    {"role": "user", "content": question}
]

print("\nUSER QUESTION:")
print(question)

print("\nCOORDINATOR RESPONSE:")
answer = ask(messages)
print(answer)
