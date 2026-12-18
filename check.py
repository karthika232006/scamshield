import os, json, sys, time
import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types
from urlcheck import analyze_urls, url_bonus

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
col = chromadb.PersistentClient(path="chroma_db").get_collection("scams")


def with_retry(fn, tries=6):
    # Retry when Google is busy (503) or rate limits us (429)
    for attempt in range(tries):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            busy = "503" in msg or "UNAVAILABLE" in msg or "429" in msg
            if not busy or attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def check_message(message, lang="en"):
    # 1. Turn the message into an embedding
    emb = with_retry(
        lambda: client.models.embed_content(
            model="gemini-embedding-001", contents=message
        )
    ).embeddings[0].values

    # 2. Find the 3 most similar known scams
    res = col.query(query_embeddings=[emb], n_results=3)
    matches = "\n\n".join(
        f"[{m['scam_type']}] {doc}\nWhat to do: {m['what_to_do']}\nSource: {m['source']}"
        for doc, m in zip(res["documents"][0], res["metadatas"][0])
    )

    # 3. Check any links in the message with rules
    links = analyze_urls(message)
    if links:
        link_notes = "\n".join(
            f"- {l['url']}: {l['verdict']} ({'; '.join(l['flags']) or 'no issues found'})"
            for l in links
        )
    else:
        link_notes = "No links found."

    lang_rule = ""
    if lang == "ta":
        lang_rule = (
            "\nLanguage rule: write every value inside \"reasons\" and \"next_steps\" in simple, "
            "natural Tamil (தமிழ்) that an ordinary person can understand. "
            "Keep the JSON keys, \"risk\" and \"scam_type\" in English exactly as specified."
        )

    # 4. Ask Gemini to judge, using the matches and link analysis
    prompt = f"""You are a scam detection assistant for Indian users.
Message to check:
\"\"\"{message}\"\"\"

Known scam patterns:
{matches}

Automatic link analysis:
{link_notes}

Reply ONLY with JSON in this format:
{{"risk": "High | Medium | Low", "risk_score": 0-100, "scam_type": "...", "reasons": ["..."], "next_steps": ["..."]}}
risk_score is how likely this is a scam (0 = safe, 100 = certainly a scam).
If the message looks normal, use risk Low, risk_score under 20 and scam_type "None".{lang_rule}"""

    resp = with_retry(
        lambda: client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
    )
    result = json.loads(resp.text)
    result.setdefault("reasons", [])
    result.setdefault("next_steps", [])

    # 5. Combine AI verdict with link findings into a final score
    band = result.get("risk", "Medium")
    try:
        score = int(float(result.get("risk_score")))
    except (TypeError, ValueError):
        score = {"High": 85, "Medium": 55, "Low": 10}.get(band, 50)
    score = max(0, min(100, score)) + url_bonus(links)

    order = ["Low", "Medium", "High"]
    if any(l["level"] == "danger" for l in links) and band in order and band != "High":
        band = order[order.index(band) + 1]
        result["risk"] = band
        result["reasons"].append(
            "இந்த செய்தியில் ஆபத்தான இணைப்பு உள்ளது."
            if lang == "ta"
            else "The message contains a link that looks dangerous."
        )
        if result.get("scam_type") in (None, "None"):
            result["scam_type"] = "Suspicious link"

    if band == "High":
        score = max(score, 70)
    elif band == "Medium":
        score = min(max(score, 40), 69)
    else:
        score = min(score, 30)

    result["risk_score"] = min(100, score)
    result["links"] = links
    result["sources"] = [m["source"] for m in res["metadatas"][0]]
    return result


if __name__ == "__main__":
    msg = " ".join(sys.argv[1:]) or "Your SBI account will be blocked. Update KYC at http://sbi-kyc.xyz"
    print(json.dumps(check_message(msg), indent=2, ensure_ascii=False))