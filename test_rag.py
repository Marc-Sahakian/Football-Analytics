
from agents.rag_agent import ask_tactics

question = "Explain the main principles of building up from the back."

print("\nQuestion:", question)
print("\nGenerating tactical answer...\n")

answer = ask_tactics(question)

print("=" * 60)
print("TACTICAL AGENT RESPONSE")
print("=" * 60)
print(answer)
