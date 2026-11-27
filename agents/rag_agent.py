
import streamlit as st

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "rag" / "chroma_db"
if not DB_DIR.exists():
    raise FileNotFoundError(
        "Tactics database not found. Run python build_index.py first."
    )

# Load the existing vector database
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vector_store = Chroma(
    persist_directory=str(DB_DIR),
    embedding_function=embeddings,
    collection_name="football_tactics"
)

retriever = vector_store.as_retriever(
    search_kwargs={"k": 5}
)

print("Documents in Chroma:", vector_store._collection.count())
# Tool that searches the football tactics PDFs
@tool
def search_tactics_documents(question: str) -> str:
    """Search the football tactics PDF collection for relevant information."""

    results = retriever.invoke(question)

    if not results:
        return "No relevant information was found in the tactics documents."

    formatted_results = []

    for doc in results:
        source = doc.metadata.get("source", "Unknown PDF")
        page = doc.metadata.get("page", 0) + 1
        topic = doc.metadata.get("topic", "Unknown topic")

        formatted_results.append(
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Category: {topic}\n"
            f"Content: {doc.page_content}"
        )

    return "\n\n---\n\n".join(formatted_results)




model = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=st.secrets["GROQ_API_KEY"],
    temperature=0
)

agent = create_agent(
    model=model,
    tools=[search_tactics_documents],
    system_prompt="""
    You are a football tactics specialist.

    Your knowledge must be come from the retrieved football tactics PDFs.
    You must understand and explain clearly the retrieved football tactics.

    Explain tactical concepts clearly, including:
    - Team shape and positioning
    - Build-up patterns
    - Pressing structures
    - Defensive organisation
    - Movement and space creation

    Always use the retrieved documents as evidence.
    For every football tactics question, call search_tactics_documents
    before answering. Base your answer on the retrieved passages.
    Mention the PDF filename and page number when using information.
    Do not invent tactical information or pretend the documents
    contain something they do not.

    If the documents do not contain enough information, say so.
    """
)


def extract_text(result):
    content = result["messages"][-1].content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
        )

    return str(content)


def ask_tactics(question: str) -> str:
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    return extract_text(result)
