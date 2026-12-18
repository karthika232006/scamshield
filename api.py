import os
import hmac
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, Header, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from check import check_message, client, col, with_retry
from ocr import extract_text

load_dotenv()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
DEFAULT_ADVICE = (
    "Do not click links or share OTP, card or bank details. "
    "Block the sender and report on cybercrime.gov.in or call 1930."
)

app = FastAPI(title="ScamShield")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = "history.db"


def init_db():
    con = sqlite3.connect(DB)
    con.execute(
        "CREATE TABLE IF NOT EXISTS checks ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "scam_type TEXT, risk TEXT, created_at TEXT)"
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS reports ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "message TEXT, scam_type TEXT, status TEXT, created_at TEXT)"
    )
    con.commit()
    con.close()


init_db()


def save_result(result):
    con = sqlite3.connect(DB)
    con.execute(
        "INSERT INTO checks (scam_type, risk, created_at) VALUES (?, ?, ?)",
        (result.get("scam_type", "Unknown"), result.get("risk", "Unknown"), datetime.now().isoformat()),
    )
    con.commit()
    con.close()


def clean_lang(lang):
    return lang if lang in ("en", "ta") else "en"


def require_admin(password):
    ok = bool(ADMIN_PASSWORD) and hmac.compare_digest(
        (password or "").encode(), ADMIN_PASSWORD.encode()
    )
    if not ok:
        raise HTTPException(status_code=401, detail="Wrong admin password")


class Msg(BaseModel):
    message: str
    lang: str = "en"


class Report(BaseModel):
    message: str
    scam_type: str = ""


class Approve(BaseModel):
    scam_type: str


@app.post("/check")
def check(body: Msg):
    result = check_message(body.message, clean_lang(body.lang))
    save_result(result)
    return result


@app.post("/check-image")
async def check_image(file: UploadFile = File(...), lang: str = Form("en")):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file")
    data = await file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image too large (max 5 MB)")

    text = extract_text(data, file.content_type)
    if not text:
        raise HTTPException(status_code=422, detail="No readable text found in the image")

    result = check_message(text, clean_lang(lang))
    result["extracted_text"] = text
    save_result(result)
    return result


@app.post("/report")
def report(body: Report):
    msg = body.message.strip()
    if len(msg) < 10 or len(msg) > 1000:
        raise HTTPException(status_code=400, detail="Message must be 10 to 1000 characters")
    scam_type = body.scam_type.strip()[:40]
    con = sqlite3.connect(DB)
    exists = con.execute(
        "SELECT 1 FROM reports WHERE message = ? AND status = 'pending'", (msg,)
    ).fetchone()
    if not exists:
        con.execute(
            "INSERT INTO reports (message, scam_type, status, created_at) VALUES (?, ?, 'pending', ?)",
            (msg, scam_type, datetime.now().isoformat()),
        )
        con.commit()
    con.close()
    return {"ok": True}


@app.get("/admin/reports")
def admin_reports(status: str = "pending", x_admin_password: str = Header(default="")):
    require_admin(x_admin_password)
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT id, message, scam_type, created_at FROM reports WHERE status = ? ORDER BY id DESC",
        (status,),
    ).fetchall()
    con.close()
    return [{"id": r[0], "message": r[1], "scam_type": r[2], "created_at": r[3]} for r in rows]


@app.post("/admin/reports/{report_id}/approve")
def approve_report(report_id: int, body: Approve, x_admin_password: str = Header(default="")):
    require_admin(x_admin_password)
    scam_type = body.scam_type.strip()
    if len(scam_type) < 2 or len(scam_type) > 40 or scam_type.lower() == "none":
        raise HTTPException(status_code=400, detail="Choose a valid scam type")

    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT message FROM reports WHERE id = ? AND status = 'pending'", (report_id,)
    ).fetchone()
    if not row:
        con.close()
        raise HTTPException(status_code=404, detail="Report not found")
    message = row[0]

    found = col.get(where={"scam_type": scam_type}, limit=1, include=["metadatas"])
    metas = found.get("metadatas") or []
    advice = metas[0].get("what_to_do", DEFAULT_ADVICE) if metas else DEFAULT_ADVICE

    text = f"{scam_type}. {message}"
    emb = with_retry(
        lambda: client.models.embed_content(model="gemini-embedding-001", contents=text)
    ).embeddings[0].values
    col.upsert(
        ids=[f"user-{report_id}"],
        documents=[text],
        embeddings=[emb],
        metadatas=[{"scam_type": scam_type, "what_to_do": advice, "source": "Community report (approved)"}],
    )

    con.execute("UPDATE reports SET status = 'approved', scam_type = ? WHERE id = ?", (scam_type, report_id))
    con.commit()
    con.close()
    return {"ok": True}


@app.post("/admin/reports/{report_id}/reject")
def reject_report(report_id: int, x_admin_password: str = Header(default="")):
    require_admin(x_admin_password)
    con = sqlite3.connect(DB)
    con.execute("UPDATE reports SET status = 'rejected' WHERE id = ?", (report_id,))
    con.commit()
    con.close()
    return {"ok": True}


@app.get("/stats")
def stats():
    con = sqlite3.connect(DB)
    total = con.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
    by_type = con.execute(
        "SELECT scam_type, COUNT(*) FROM checks WHERE scam_type != 'None' "
        "GROUP BY scam_type ORDER BY COUNT(*) DESC"
    ).fetchall()
    by_risk = con.execute("SELECT risk, COUNT(*) FROM checks GROUP BY risk").fetchall()
    con.close()
    return {
        "total": total,
        "by_type": [{"name": n, "count": c} for n, c in by_type],
        "by_risk": [{"name": n, "count": c} for n, c in by_risk],
    }