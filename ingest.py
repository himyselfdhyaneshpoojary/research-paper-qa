import os
import PyPDF2
import chromadb
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_ollama import OllamaEmbeddings
from config import EMBED_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, CHROMA_PATH


def load_pdf(path: str) -> list[dict]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"PDF not found: {path}")
    pages = []
    try:
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages, start=1):
                try:
                    text = page.extract_text() or ""
                    if text.strip():
                        pages.append({"text": text, "page": i})
                except Exception:
                    print(f"  ⚠  Skipping unreadable page {i}")
    except Exception as e:
        raise RuntimeError(f"Could not read PDF: {e}")
    return pages


def split_text(pages: list[dict]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = []
    for page in pages:
        splits = splitter.split_text(page["text"])
        for split in splits:
            chunks.append(Document(page_content=split, metadata={"page": page["page"]}))
    return chunks


def embed_and_store(chunks: list[Document], name: str):
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(name=name)

    ids = [f"{name}_chunk_{i}" for i in range(len(chunks))]
    texts = [c.page_content for c in chunks]
    metadatas = [{"source": f"{name}.pdf", "page": c.metadata["page"]} for c in chunks]
    vectors = embeddings.embed_documents(texts)

    collection.upsert(ids=ids, embeddings=vectors, documents=texts, metadatas=metadatas)


def ingest(pdf_path: str, name: str = None):
    if name is None:
        name = os.path.splitext(os.path.basename(pdf_path))[0].lower().replace(" ", "_")

    print(f"Parsing {pdf_path} ...")
    pages = load_pdf(pdf_path)
    print(f"  {len(pages)} pages")

    print("Chunking ...")
    chunks = split_text(pages)
    print(f"  {len(chunks)} chunks ({CHUNK_SIZE} tok / {CHUNK_OVERLAP} overlap)")

    print("Embedding & storing ...")
    embed_and_store(chunks, name)
    print(f"  collection: {name} ✓")
