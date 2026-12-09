from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db, SessionLocal
from app import models, schemas, services

STATIC_DIR = Path(__file__).parent / "static"


def seed_initial_plant_data(db: Session):
    if db.query(models.AS400User).count() > 0:
        return

    # Seed AS400 Users (including 1 intentional RBAC privilege drift for demo)
    services.provision_as400_user(
        db,
        schemas.AS400UserCreate(
            username="JDOE_PROD",
            full_name="John Doe",
            department="Production",
            user_class="*USER",
            ad_group="AD_PLANT_OPERATORS",
        ),
    )
    services.provision_as400_user(
        db,
        schemas.AS400UserCreate(
            username="ASMITH_QA",
            full_name="Alice Smith",
            department="Quality",
            user_class="*PGMR",  # Intentional drift vs AD_QUALITY_INSPECTORS (*USER)
            ad_group="AD_QUALITY_INSPECTORS",
        ),
    )

    # Seed MES / LPS Parts
    services.upsert_mes_lps_part(
        db,
        schemas.PartSyncRequest(
            part_number="JIT-CHS-8841",
            description="Subframe Crossmember Assembly LH",
            production_line="Line-A-Weld",
            mes_revision="REV-04",
            lps_revision="REV-04",
            bom_quantity=2,
        ),
    )
    services.upsert_mes_lps_part(
        db,
        schemas.PartSyncRequest(
            part_number="JIT-BRK-2094",
            description="Rear Axle Mounting Bracket",
            production_line="Line-B-Assembly",
            mes_revision="REV-07",
            lps_revision="REV-06",  # Revision drift between MES and LPS
            bom_quantity=4,
        ),
    )

    # Seed Shift Incidents demonstrating ~42% triage speedup
    inc1 = services.create_shift_incident(
        db,
        schemas.IncidentCreate(
            line_area="Production",
            shift="Shift-1 (Day)",
            severity="P1-Critical",
            category="AS400-Lock",
            summary="Record lock on JITORDP file halting Line-A sequence broadcast",
            baseline_triage_mins=50.0,
        ),
    )
    services.resolve_shift_incident(db, inc1.ticket_code, actual_mins=28.0)

    inc2 = services.create_shift_incident(
        db,
        schemas.IncidentCreate(
            line_area="Shipping",
            shift="Shift-2 (Swing)",
            severity="P2-High",
            category="LPS-Label",
            summary="ASN barcode mismatch on dock door 4 palletizer",
            baseline_triage_mins=40.0,
        ),
    )
    services.resolve_shift_incident(db, inc2.ticket_code, actual_mins=24.0)

    services.create_shift_incident(
        db,
        schemas.IncidentCreate(
            line_area="Quality",
            shift="Shift-1 (Day)",
            severity="P2-High",
            category="MES-Sync",
            summary="Torque controller telemetry lag on Station Q-12",
            baseline_triage_mins=45.0,
        ),
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_plant_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="JIT Plant IT Operations, MES / LPS AS400 Administration Suite",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def serve_console():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health_check():
    return {"status": "operational", "subsystem": "IBM-i / MES-LPS / AD-RBAC"}


# --- AS400 User Lifecycle & AD RBAC Endpoints ---
@app.get("/api/as400/users", response_model=list[schemas.AS400UserResponse])
def list_as400_users(db: Session = Depends(get_db)):
    return db.query(models.AS400User).all()


@app.post("/api/as400/users", response_model=schemas.AS400UserResponse)
def create_as400_user(payload: schemas.AS400UserCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(models.AS400User)
        .filter(models.AS400User.username == payload.username.upper().strip())
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="AS400 user profile already exists")
    return services.provision_as400_user(db, payload)


@app.delete("/api/as400/users/{username}", response_model=schemas.AS400UserResponse)
def delete_as400_user(username: str, db: Session = Depends(get_db)):
    user = services.deprovision_as400_user(db, username)
    if not user:
        raise HTTPException(status_code=404, detail="AS400 user profile not found")
    return user


@app.post("/api/rbac/audit")
def trigger_rbac_audit(db: Session = Depends(get_db)):
    return services.run_ad_rbac_audit(db)


@app.get("/api/rbac/logs")
def get_rbac_logs(db: Session = Depends(get_db)):
    return (
        db.query(models.ADRbacAuditLog)
        .order_by(models.ADRbacAuditLog.timestamp.desc())
        .limit(50)
        .all()
    )


# --- MES / LPS Part Sync Endpoints ---
@app.get("/api/mes-lps/parts", response_model=list[schemas.PartSyncResponse])
def list_parts(db: Session = Depends(get_db)):
    return db.query(models.MesLpsPartSync).all()


@app.post("/api/mes-lps/parts", response_model=schemas.PartSyncResponse)
def sync_part(payload: schemas.PartSyncRequest, db: Session = Depends(get_db)):
    return services.upsert_mes_lps_part(db, payload)


@app.post("/api/mes-lps/reconcile")
def reconcile_parts(db: Session = Depends(get_db)):
    return services.reconcile_all_lps_parts(db)


# --- Shift Workload Queues & KPIs ---
@app.get("/api/incidents", response_model=list[schemas.IncidentResponse])
def list_incidents(db: Session = Depends(get_db)):
    return (
        db.query(models.ShiftIncident)
        .order_by(models.ShiftIncident.created_at.desc())
        .all()
    )


@app.post("/api/incidents", response_model=schemas.IncidentResponse)
def open_incident(payload: schemas.IncidentCreate, db: Session = Depends(get_db)):
    return services.create_shift_incident(db, payload)


@app.post("/api/incidents/{ticket_code}/resolve", response_model=schemas.IncidentResponse)
def close_incident(
    ticket_code: str, payload: schemas.IncidentResolve, db: Session = Depends(get_db)
):
    inc = services.resolve_shift_incident(db, ticket_code, payload.actual_triage_mins)
    if not inc:
        raise HTTPException(status_code=404, detail="Shift incident ticket not found")
    return inc


@app.get("/api/kpis")
def get_kpis(db: Session = Depends(get_db)):
    return services.compute_shift_kpis(db)
