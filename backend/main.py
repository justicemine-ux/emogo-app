"""EmoGo experience-sampling API: FastAPI + MongoDB Atlas + GridFS.

Only submit consented demonstration media/location records to this classroom project:
all records and uploaded media are intentionally accessible on a public export page.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
from datetime import datetime, timezone
from html import escape
from typing import Annotated, Literal

from bson import ObjectId
from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response, StreamingResponse
from gridfs import GridFS
from pymongo import MongoClient, DESCENDING
from pydantic import BaseModel, Field

app = FastAPI(title="EmoGo Data API", version="1.0.0", description="Experience sampling: sentiments, 1s vlogs, GPS. Public class-demo export page: /export")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
MAX_BYTES = 12 * 1024 * 1024
COLLECTIONS = {"sentiments", "gps", "vlogs"}
_client = None
_db = None


def db():
    global _client, _db
    if _db is None:
        uri = os.getenv("MONGODB_URI", "").strip()
        if not uri:
            raise HTTPException(status_code=503, detail="MONGODB_URI is not configured")
        try:
            _client = MongoClient(uri, serverSelectionTimeoutMS=6000, connectTimeoutMS=6000)
            _client.admin.command("ping")
            _db = _client[os.getenv("MONGODB_DB", "emogo")]
            for coll in COLLECTIONS:
                _db[coll].create_index("created_at")
        except Exception:
            _client = None
            raise HTTPException(status_code=503, detail="MongoDB is unavailable; check Atlas network access and MONGODB_URI")
    return _db


def utcnow():
    return datetime.now(timezone.utc)


def serial(doc):
    result = {}
    for key, value in doc.items():
        if key == "_id":
            result["id"] = str(value)
        elif isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            result[key] = value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        else:
            result[key] = value
    return result


class SentimentIn(BaseModel):
    score: int = Field(ge=1, le=5)
    note: str = Field(default="", max_length=1000)
    participant_id: str = Field(default="demo", min_length=1, max_length=64)


class GPSIn(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_m: float | None = Field(default=None, ge=0)
    participant_id: str = Field(default="demo", min_length=1, max_length=64)
    source: Literal["manual", "background"] = "manual"


@app.get("/")
def root():
    return {"name": "EmoGo API", "status": "running", "export_page": "/export", "api_docs": "/docs"}


@app.get("/health")
def health():
    try:
        db().command("ping")
        return {"ok": True, "database": "connected", "server_time": utcnow().isoformat()}
    except HTTPException as e:
        return JSONResponse({"ok": False, "database": "unavailable", "detail": e.detail}, status_code=503)
    except Exception:
        return JSONResponse({"ok": False, "database": "unavailable"}, status_code=503)


@app.post("/api/sentiments", status_code=201)
def create_sentiment(body: SentimentIn):
    doc = body.model_dump()
    doc["created_at"] = utcnow()
    doc["type"] = "sentiment"
    new_id = db().sentiments.insert_one(doc).inserted_id
    return {"ok": True, "id": str(new_id), "created_at": doc["created_at"].isoformat()}


@app.post("/api/gps", status_code=201)
def create_gps(body: GPSIn):
    doc = body.model_dump()
    doc["created_at"] = utcnow()
    doc["type"] = "gps"
    new_id = db().gps.insert_one(doc).inserted_id
    return {"ok": True, "id": str(new_id), "created_at": doc["created_at"].isoformat()}


@app.post("/api/vlogs", status_code=201)
async def create_vlog(file: Annotated[UploadFile, File()], participant_id: Annotated[str, Form()] = "demo", note: Annotated[str, Form()] = ""):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", participant_id):
        raise HTTPException(422, "participant_id must contain only letters, digits, _ and -")
    if len(note) > 1000:
        raise HTTPException(422, "Note too long")
    if file.content_type not in {"video/mp4", "video/quicktime", "video/3gpp", "application/octet-stream"}:
        raise HTTPException(415, "Use an MP4, MOV or 3GP video")
    raw = await file.read(MAX_BYTES + 1)
    if not raw or len(raw) > MAX_BYTES:
        raise HTTPException(413, "Video is empty or exceeds 12 MB")
    storage = GridFS(db())
    grid_id = storage.put(raw, filename="emogo-vlog", content_type=file.content_type or "video/mp4")
    doc = {"participant_id": participant_id, "note": note, "file_id": grid_id, "file_bytes": len(raw), "content_type": file.content_type or "video/mp4", "type": "vlog", "created_at": utcnow()}
    try:
        record_id = db().vlogs.insert_one(doc).inserted_id
    except Exception:
        storage.delete(grid_id)
        raise
    return {"ok": True, "id": str(record_id), "video_url": f"/api/vlogs/{record_id}/video", "created_at": doc["created_at"].isoformat()}


@app.get("/api/vlogs/{record_id}/video")
def get_vlog_video(record_id: str):
    if not ObjectId.is_valid(record_id):
        raise HTTPException(404, "Vlog not found")
    item = db().vlogs.find_one({"_id": ObjectId(record_id)})
    if not item:
        raise HTTPException(404, "Vlog not found")
    grid_file = GridFS(db()).get(item["file_id"])
    def chunks():
        while True:
            chunk = grid_file.read(64 * 1024)
            if not chunk:
                break
            yield chunk
    return StreamingResponse(chunks(), media_type=item.get("content_type", "video/mp4"), headers={"Content-Disposition": f'attachment; filename="emogo-{record_id}.mp4"', "Cache-Control": "no-store"})


def list_records(kind: str, limit: int = Query(default=100, ge=1, le=1000)):
    if kind not in COLLECTIONS:
        raise HTTPException(404, "Unknown data type")
    records = []
    for raw in db()[kind].find({}, {"file_id": 0}).sort("created_at", DESCENDING).limit(limit):
        entry = serial(raw)
        if kind == "vlogs":
            entry["video_url"] = f"/api/vlogs/{entry['id']}/video"
        records.append(entry)
    return {"type": kind, "count_returned": len(records), "records": records}


def all_records(kind):
    if kind not in COLLECTIONS:
        raise HTTPException(404, "Unknown data type")
    for raw in db()[kind].find({}, {"file_id": 0}).sort("created_at", 1):
        doc = serial(raw)
        if kind == "vlogs":
            doc["video_url"] = f"/api/vlogs/{doc['id']}/video"
        yield doc


@app.get("/export/{kind}.json")
def export_json(kind: str):
    return JSONResponse(list(all_records(kind)), headers={"Content-Disposition": f'attachment; filename="emogo-{kind}.json"', "Cache-Control": "no-store"})


@app.get("/export/{kind}.csv")
def export_csv(kind: str):
    records = list(all_records(kind))
    columns = {"sentiments": ["id", "participant_id", "score", "note", "created_at"], "gps": ["id", "participant_id", "latitude", "longitude", "accuracy_m", "source", "created_at"], "vlogs": ["id", "participant_id", "note", "file_bytes", "content_type", "video_url", "created_at"]}
    if kind not in columns:
        raise HTTPException(404, "Unknown data type")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns[kind], extrasaction="ignore")
    writer.writeheader()
    writer.writerows(records)
    return Response(content="\ufeff" + buf.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="emogo-{kind}.csv"', "Cache-Control": "no-store"})


@app.get("/api/stats")
def stats():
    result = {}
    for kind in ("sentiments", "vlogs", "gps"):
        coll = db()[kind]
        first = coll.find_one(sort=[("created_at", 1)], projection={"created_at": 1})
        last = coll.find_one(sort=[("created_at", -1)], projection={"created_at": 1})
        count = coll.count_documents({})
        span = round((last["created_at"] - first["created_at"]).total_seconds() / 3600, 2) if first and last else 0
        result[kind] = {"count": count, "first": serial(first).get("created_at") if first else None, "last": serial(last).get("created_at") if last else None, "span_hours": span, "requirement_met": count >= 3 and span > 12}
    return {"requirements": "Each collection needs >=3 records and >12 hours between earliest and latest timestamps", "types": result, "all_met": all(x["requirement_met"] for x in result.values())}


@app.get("/export", response_class=HTMLResponse)
def export_page():
    stats_data = stats()
    blocks = []
    for kind, label, icon in (("sentiments", "Sentiments", "☺"), ("vlogs", "Vlogs", "▣"), ("gps", "GPS coordinates", "⌖")):
        info = stats_data["types"][kind]
        status = "PASS" if info["requirement_met"] else "PENDING"
        recent_rows = []
        for raw in db()[kind].find({}, {"file_id": 0}).sort("created_at", DESCENDING).limit(3):
            entry = serial(raw)
            timestamp = escape(str(entry.get("created_at", "")))[:20]
            if kind == "sentiments":
                detail = f"Mood {int(entry.get('score', 0))}/5 · {escape(str(entry.get('note', ''))[:60])}"
            elif kind == "gps":
                detail = f"GPS {float(entry.get('latitude', 0)):.4f}, {float(entry.get('longitude', 0)):.4f}"
            else:
                detail = f"<a href=\"/api/vlogs/{escape(entry['id'])}/video\">Download video</a>"
            recent_rows.append(f"<li><small>{timestamp}</small><span>{detail}</span></li>")
        preview = '<h3>Recent records</h3><ul class="recent">'+''.join(recent_rows)+'</ul>' if recent_rows else '<p class="meta">No records yet</p>'
        blocks.append(f'''<section class="card"><div class="top"><span class="symbol">{icon}</span><span class="state {'pass' if info['requirement_met'] else 'pending'}">{status}</span></div><h2>{label}</h2><p class="count">{info['count']} <small>records</small></p><p class="meta">Span: {info['span_hours']} hours · Required: &gt;12h</p><div class="links"><a href="/export/{kind}.csv">Download CSV</a><a href="/export/{kind}.json">Download JSON</a><a href="/api/{kind}">View data</a></div>{preview}</section>''')
    all_status = "All three requirements met" if stats_data["all_met"] else "Data collection in progress"
    html = '''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EmoGo • Data export</title><style>
:root{font-family:Inter,system-ui,-apple-system,sans-serif;color:#25322b;background:#f5f7f2}body{margin:0}main{max-width:1020px;margin:auto;padding:42px 20px}header{display:flex;justify-content:space-between;align-items:center;gap:12px}header strong{font-size:20px;color:#277552}.chip{border:1px solid #cbdfcf;border-radius:99px;padding:7px 12px;font-size:12px;color:#347653}.hero{margin:62px 0 42px}h1{font-size:clamp(32px,5vw,56px);line-height:1.06;letter-spacing:-.05em;margin:0}p{line-height:1.6;color:#64736a}.lead{font-size:17px;max-width:620px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}.card{background:white;border:1px solid #e0e8df;border-radius:18px;padding:25px;box-shadow:0 4px 17px #23452108}.top{display:flex;justify-content:space-between;align-items:center}.symbol{font-size:28px;color:#389268}.state{font-size:11px;letter-spacing:.08em;font-weight:800;padding:6px 9px;border-radius:7px}.pass{color:#246f4b;background:#e0f5e7}.pending{color:#9c6d20;background:#fff0d5}h2{font-size:20px;margin:22px 0 5px}.count{font-weight:700;font-size:34px;color:#25322b;margin:8px 0}.count small{font-size:13px;font-weight:400;color:#7d8982}.meta{font-size:13px}.links{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}.recent{list-style:none;margin:9px 0 0;padding:0}.recent li{border-top:1px solid #e4ede6;padding:10px 0;font-size:12px;color:#43554a;display:flex;flex-direction:column;gap:4px}.recent li small{color:#85948b}h3{font-size:13px;margin:22px 0 4px;color:#315c43}a{color:#1d7250;text-decoration:none;background:#eaf6ee;border-radius:9px;padding:9px 12px;font-size:13px;font-weight:600}a:hover{background:#d6eddc}.warning{background:#fff8e9;border:1px solid #f0dda9;border-radius:13px;padding:15px;margin-top:24px;color:#85682d;font-size:13px}footer{margin-top:44px;color:#738077;font-size:12px}</style></head><body><main><header><strong>● EmoGo</strong><span class="chip">Experience sampling · Classroom demo</span></header><section class="hero"><h1>Your data, in<br>one clear place.</h1><p class="lead">Browse and export the three streams collected by the EmoGo Android application. All dates are generated server-side in UTC.</p><p><b>STATUS_PLACEHOLDER</b></p></section><div class="grid">CARDS_PLACEHOLDER</div><div class="warning"><b>Public demonstration dataset.</b> Everyone with this link can download the records and vlog videos. Upload only consented test content; do not record home locations or identifiable bystanders. The app never uploads GPS without permission.</div><footer>FastAPI + MongoDB Atlas · <a href="/docs">API reference</a> · <a href="/health">Health</a> · <a href="/api/stats">Raw statistics</a></footer></main></body></html>'''
    return HTMLResponse(html.replace("STATUS_PLACEHOLDER", escape(all_status)).replace("CARDS_PLACEHOLDER", "".join(blocks)), headers={"Cache-Control": "no-store"})

# Register generic list route AFTER fixed paths such as /api/stats.
app.add_api_route("/api/{kind}", list_records, methods=["GET"])
