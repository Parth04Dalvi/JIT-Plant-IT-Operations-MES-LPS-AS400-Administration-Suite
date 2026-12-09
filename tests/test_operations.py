def test_as400_lifecycle_and_rbac_drift_remediation(client):
    # Provision user with higher privilege (*SECOFR) than allowed by AD_PLANT_OPERATORS (*USER)
    res = client.post(
        "/api/as400/users",
        json={
            "username": "MLEE_OP",
            "full_name": "Marcus Lee",
            "department": "Production",
            "user_class": "*SECOFR",
            "ad_group": "AD_PLANT_OPERATORS",
        },
    )
    assert res.status_code == 200
    assert res.json()["user_class"] == "*SECOFR"

    # Trigger automated RBAC policy audit & remediation
    audit = client.post("/api/rbac/audit").json()
    assert audit["drifts_remediated"] >= 1

    # Verify user class was corrected to *USER
    users = client.get("/api/as400/users").json()
    target = next(u for u in users if u["username"] == "MLEE_OP")
    assert target["user_class"] == "*USER"

    # Deprovision user
    del_res = client.delete("/api/as400/users/MLEE_OP")
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "DELETED"


def test_mes_lps_part_drift_and_reconciliation(client):
    res = client.post(
        "/api/mes-lps/parts",
        json={
            "part_number": "JIT-PNL-9901",
            "description": "Door Inner Reinforcement Panel",
            "production_line": "Line-A-Weld",
            "mes_revision": "REV-05",
            "lps_revision": "REV-04",
            "bom_quantity": 2,
        },
    )
    assert res.status_code == 200
    assert res.json()["sync_status"] == "DRIFT_DETECTED"

    rec = client.post("/api/mes-lps/reconcile").json()
    assert rec["reconciled_parts"] >= 1

    parts = client.get("/api/mes-lps/parts").json()
    synced = next(p for p in parts if p["part_number"] == "JIT-PNL-9901")
    assert synced["sync_status"] == "SYNCED"
    assert synced["lps_revision"] == "REV-05"


def test_shift_incident_triage_kpis(client):
    inc = client.post(
        "/api/incidents",
        json={
            "line_area": "Shipping",
            "shift": "Shift-3 (Night)",
            "severity": "P1-Critical",
            "category": "AS400-Lock",
            "summary": "EDI ASN batch job hung on subsystem QBATCH",
            "baseline_triage_mins": 50.0,
        },
    ).json()

    resolved = client.post(
        f"/api/incidents/{inc['ticket_code']}/resolve",
        json={"actual_triage_mins": 29.0},
    ).json()
    assert resolved["status"] == "RESOLVED"

    kpis = client.get("/api/kpis").json()
    assert kpis["triage_speedup_pct"] == 42.0
