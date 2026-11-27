
from pathlib import Path
import shutil

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

BASE_DIR = Path(__file__).resolve().parent
PDF_DIR = BASE_DIR / "rag" / "documents"
DB_DIR = BASE_DIR / "rag" / "chroma_db"

# Find and load every PDF in the category folders
documents = []

for pdf_path in PDF_DIR.rglob("*.pdf"):
    pages = PyPDFLoader(str(pdf_path)).load()

    for page in pages:
        page.metadata["source"] = pdf_path.name
        page.metadata["topic"] = pdf_path.parent.name

    documents.extend(pages)

if not documents:
    raise ValueError(f"No PDFs found in {PDF_DIR}")

# Split PDF pages into smaller searchable chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)

chunks = splitter.split_documents(documents)

# Create embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Rebuild the local database from scratch
if DB_DIR.exists():
    shutil.rmtree(DB_DIR)

Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=str(DB_DIR),
    collection_name="football_tactics"
)

print(f"Indexed {len(documents)} PDF pages into {len(chunks)} chunks.")
