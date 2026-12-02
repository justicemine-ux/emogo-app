"""Run with: pip install -r backend/requirements-dev.txt && pytest -q"""
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import mongomock
from mongomock.gridfs import enable_gridfs_integration
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
import main

enable_gridfs_integration()


def setup_function():
    main._db = mongomock.MongoClient().emogo_test
    main._client = None


def test_health_and_sentiment_and_gps():
    client = TestClient(main.app)
    assert client.get('/').status_code == 200
    assert client.post('/api/sentiments', json={'score':4,'note':'study day'}).status_code == 201
    assert client.post('/api/gps',json={'latitude':25.04,'longitude':121.55,'source':'manual'}).status_code == 201
    assert len(client.get('/api/sentiments').json()['records']) == 1
    assert len(client.get('/api/gps').json()['records']) == 1
    assert client.get('/export/sentiments.csv').status_code == 200
    assert client.get('/export/gps.json').status_code == 200
    assert client.get('/export').status_code == 200
    assert client.get('/api/stats').json()['all_met'] is False


def test_vlog_upload_download_and_validation():
    client = TestClient(main.app)
    r = client.post('/api/vlogs',data={'participant_id':'demo','note':'test'},files={'file':('clip.mp4',b'fictional-test-video-bytes','video/mp4')})
    assert r.status_code == 201, r.text
    url = r.json()['video_url']
    got = client.get(url)
    assert got.status_code == 200 and got.content == b'fictional-test-video-bytes'
    assert client.get('/export/vlogs.csv').status_code == 200
    assert client.post('/api/vlogs',files={'file':('evil.txt',b'a','text/plain')}).status_code == 415
    assert client.get('/api/vlogs/invalid/video').status_code == 404


def test_time_span_is_strictly_more_than_twelve_hours():
    coll = main._db['sentiments']
    now = datetime.now(timezone.utc)
    for i, hours in enumerate((0,6,12)):
        coll.insert_one({'score': 3,'created_at':now+timedelta(hours=hours)})
    client = TestClient(main.app)
    stats = client.get('/api/stats').json()['types']['sentiments']
    assert stats['count']==3 and stats['requirement_met'] is False
    coll.insert_one({'score':4,'created_at':now+timedelta(hours=13)})
    assert client.get('/api/stats').json()['types']['sentiments']['requirement_met'] is True
