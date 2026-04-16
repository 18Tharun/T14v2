print("hello")
from sentence_transformers import SentenceTransformer
import chromadb

# 1. Load model (this converts text → vector)
model = SentenceTransformer('all-MiniLM-L6-v2')

# 2. Create DB
client = chromadb.Client()
collection = client.create_collection("my_data")

# 3. Your data
docs = [
    "How to reset password",
    "How to change email",
    "Contact customer support"
]

# 4. Convert to vectors
embeddings = model.encode(docs).tolist()

# 5. Store in DB
collection.add(
    documents=docs,
    embeddings=embeddings,
    ids=["1", "2", "3"]
)

print("Stored successfully!")