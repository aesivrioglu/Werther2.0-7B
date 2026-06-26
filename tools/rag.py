import ollama
import chromadb

EMBED_MODEL = "bge-m3"

client = chromadb.PersistentClient(path="../rag_db")
collection = client.get_or_create_collection(
    name="docs",
    metadata={"hnsw:space": "cosine"} #bge-m3 works best with cosine
)

def embed(texts):
    """Return a list of embedding vectors. Accepts a string or list of strings."""
    if isinstance(texts,str):
        texts = [texts]
    response = ollama.embed(model=EMBED_MODEL, input=texts)
    return response['embeddings']

#1: Define function as embed
#2: Give a description usin heredoc to embed model. using that heredoc it can undertand when it gonna triggers
#3: Check if input is text or string
#4: It retrieves the response from the ollama embed model and it assigns to response variable
#5: It returns the response variable's embeddings session to the outside


#Chunking documents
def chunk_text(text, chunck_size=800, overlap=150): #It decieds chunking  size and overlapping
    chunks = [] #record the evey chunks
    start = 0 # assign a starting index
    while start < len(text): # loop until end of the list
        chunks.append(text[start:start+chunck_size])
        start += chunck_size - overlap
    return chunks


def ingest_file(path):
    with open(path, "r" ,encoding="utf-8") as f:
        text = f.read()
    chunks = chunk_text(text)
    embeddings = embed(chunks)
    collection.add(
        ids=[f"{path}-{i}" for i in range(len(chunks))],
        documents=chunks,
        embeddings=embeddings,
        metadatas=[{"source": path, "chunk": i} for i in range(len(chunks))],
    )
    print(f"Ingestd {len(chunks)} chunks from {path}")

#Retrival Part
def retrieve(query, k=5):
    q_emb = embed(query)[0]
    res = collection.query(query_embeddings=[q_emb], n_results=k)
    return list(zip(res["documents"][0], res["metadatas"][0]))

def search_retrieve_based(query):
    res = retrieve(query, k=5)
    if not res:
        return "not relevant information found"
    return "\n\n---\n\n".join(
        f"[source: {meta['source']}]\n{doc}" for doc, meta in res
    )
