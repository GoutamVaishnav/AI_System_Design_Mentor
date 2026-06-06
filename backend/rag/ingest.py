from pathlib import Path
from typing import List

from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.retriever import VECTOR_DIR, _embeddings

UPLOAD_DIR = Path("uploads")


async def ingest_pdfs(files: List[UploadFile]) -> int:
    UPLOAD_DIR.mkdir(exist_ok=True)
    all_docs = []

    for file in files:
        safe_name = Path(file.filename).name
        path = UPLOAD_DIR / safe_name
        path.write_bytes(await file.read())

        loader = PyPDFLoader(str(path))
        docs = loader.load()
        for doc in docs:
            doc.metadata["source"] = safe_name
        all_docs.extend(docs)

    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
    chunks = splitter.split_documents(all_docs)
    if not chunks:
        return 0

    db = FAISS.from_documents(chunks, _embeddings())

    if VECTOR_DIR.exists():
        old_db = FAISS.load_local(
            str(VECTOR_DIR),
            _embeddings(),
            allow_dangerous_deserialization=True,
        )
        old_db.merge_from(db)
        db = old_db

    db.save_local(str(VECTOR_DIR))
    return len(chunks)
