import json, os
import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Add more files to this list any time
FILES = ["data/scams.json", "data/scams_extra.json"]

scams = []
for path in FILES:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            scams += json.load(f)

ids = [str(s["id"]) for s in scams]
dupes = {i for i in ids if ids.count(i) > 1}
if dupes:
    raise SystemExit(f"Duplicate ids found: {sorted(dupes)}. Every entry needs a unique id.")

texts = [
    f"{s['scam_type']}. {s['example_message']} Red flags: {'; '.join(s['red_flags'])}"
    for s in scams
]

result = client.models.embed_content(model="gemini-embedding-001", contents=texts)
embeddings = [e.values for e in result.embeddings]

db = chromadb.PersistentClient(path="chroma_db")
col = db.get_or_create_collection("scams")
col.upsert(
    ids=ids,
    documents=texts,
    embeddings=embeddings,
    metadatas=[
        {"scam_type": s["scam_type"], "what_to_do": s["what_to_do"], "source": s["source"]}
        for s in scams
    ],
)
print(f"Loaded {len(scams)} scams. Database now holds {col.count()} entries.")