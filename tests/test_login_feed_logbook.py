def test_login_ok(client):
    response = client.post("/api/session/login", json={"username": "can01", "password": "can01"})
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["username"] == "can01"
    assert body["token"]


def test_login_bad_password(client):
    response = client.post("/api/session/login", json={"username": "can01", "password": "wrong"})
    assert response.status_code == 401
    assert response.json()["ok"] is False


def test_health_open(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["port"] == 15311


def test_feed_lands_in_logbook(client, auth):
    listed = client.get("/api/logbook", headers=auth)
    assert listed.status_code == 200
    rows = listed.json()["rows"]
    assert len(rows) >= 3
    nxt = max(row["sequence"] for row in rows if row["channel"] == "CAN_A") + 1
    fed = client.post(
        "/api/feed",
        headers=auth,
        json={
            "channel": "CAN_A",
            "arbitration_hex": "1A0",
            "extended": False,
            "brs": 1,
            "esi": 0,
            "dlc": 8,
            "payload_hex": "0102030405060708",
            "remote": False,
            "sequence": nxt,
            "ecu_name": "INV-A",
            "nominal_bitrate": 500000,
            "data_bitrate": 2000000,
        },
    )
    assert fed.status_code == 200, fed.text
    body = fed.json()
    assert body["disposition"] == "folio"
    assert body["report"]["armed_cuts"] == 0
    assert body["report"]["cut_mutated"] is False
    again = client.get("/api/logbook", headers=auth)
    sequences = [row["sequence"] for row in again.json()["rows"] if row["channel"] == "CAN_A"]
    assert nxt in sequences


def test_dlc_mismatch_goes_to_scrap_not_folio(client, auth):
    before = client.get("/api/logbook", headers=auth).json()["rows"]
    nxt = max(row["sequence"] for row in before if row["channel"] == "CAN_A") + 1
    fed = client.post(
        "/api/feed",
        headers=auth,
        json={
            "channel": "CAN_A",
            "arbitration_hex": "1A0",
            "extended": False,
            "brs": 1,
            "esi": 0,
            "dlc": 8,
            "payload_hex": "0102",
            "sequence": nxt,
            "ecu_name": "INV-A",
        },
    )
    assert fed.status_code == 200
    assert fed.json()["disposition"] == "scrap"
    texts = [item["text"] for item in fed.json()["report"]["reasons"]]
    assert any("长度码" in text for text in texts)
    after = client.get("/api/logbook", headers=auth).json()["rows"]
    assert len(after) == len(before)
    scrap = client.get("/api/scrap", headers=auth).json()["rows"]
    assert scrap
    assert all(row["source"] == "scrap" for row in scrap)
    assert not any(row["source"] == "folio" for row in scrap)


def test_preview_does_not_persist(client, auth):
    folio_before = len(client.get("/api/logbook", headers=auth).json()["rows"])
    scrap_before = len(client.get("/api/scrap", headers=auth).json()["rows"])
    response = client.post(
        "/api/preview",
        headers=auth,
        json={
            "channel": "CAN_A",
            "arbitration_hex": "1A0",
            "extended": False,
            "brs": 1,
            "brs_data": 0,
            "esi": 0,
            "dlc": 8,
            "payload_hex": "0102030405060708",
            "sequence": 60000,
            "ecu_name": "INV-A",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["persisted"] is False
    assert body["disposition"] == "preview"
    assert body["would"] == "scrap"
    folio_after = len(client.get("/api/logbook", headers=auth).json()["rows"])
    scrap_after = len(client.get("/api/scrap", headers=auth).json()["rows"])
    assert folio_after == folio_before
    assert scrap_after == scrap_before


def test_retry_keeps_original(client, auth):
    rows = client.get("/api/logbook?channel=CAN_A", headers=auth).json()["rows"]
    nxt = max(row["sequence"] for row in rows) + 1
    payload = "A1B2C3D4E5F60718"
    form = {
        "channel": "CAN_A",
        "arbitration_hex": "1A0",
        "extended": False,
        "brs": 1,
        "esi": 0,
        "dlc": 8,
        "payload_hex": payload,
        "sequence": nxt,
        "ecu_name": "INV-A",
    }
    first = client.post("/api/feed", headers=auth, json=form)
    assert first.status_code == 200
    assert first.json()["disposition"] == "folio"
    folio_id = first.json()["folio_id"]
    second = client.post("/api/feed", headers=auth, json=form)
    assert second.status_code == 200
    assert second.json()["disposition"] == "retry"
    assert second.json()["folio_id"] == folio_id
    detail = client.get(f"/api/logbook/{folio_id}", headers=auth).json()["row"]
    assert detail["payload_hex"] == payload.lower()
    assert detail["retry_count"] == 1
    assert detail["stub"]["crc_hex"] == detail["crc_hex"]


def test_load_alarm_and_calm(client, auth):
    board = client.get("/api/loadboard", headers=auth)
    assert board.status_code == 200
    by_name = {item["channel"]: item for item in board.json()["channels"]}
    assert by_name["CAN_B"]["tone"] == "alarm"
    assert by_name["CAN_B"]["lamp"] == "越阈"
    assert by_name["CAN_B"]["load_pct"] > by_name["CAN_B"]["threshold_pct"]
    assert by_name["CAN_A"]["tone"] == "calm"
    assert by_name["CAN_A"]["lamp"] == "平稳"


def test_feed_requires_login(client):
    response = client.post(
        "/api/feed",
        json={
            "channel": "CAN_A",
            "arbitration_hex": "1A0",
            "dlc": 8,
            "payload_hex": "0102030405060708",
            "sequence": 1,
        },
    )
    assert response.status_code == 401
