from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class AS400User(Base):
    __tablename__ = "as400_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(10), unique=True, index=True, nullable=False)  # IBM i 10-char limit
    full_name = Column(String(100), nullable=False)
    department = Column(String(50), nullable=False)  # Production, Quality, Shipping, IT
    user_class = Column(String(20), default="*USER")  # *USER, *PGMR, *SYSOPR, *SECOFR
    ad_group = Column(String(64), nullable=False)
    status = Column(String(20), default="ACTIVE")  # ACTIVE, SUSPENDED, DELETED
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)


class ADRbacAuditLog(Base):
    __tablename__ = "ad_rbac_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String(64), nullable=False)
    target_user = Column(String(64), nullable=False)
    action = Column(String(50), nullable=False)  # PROVISION, DEPROVISION, PRIVILEGE_DRIFT, ROLE_SYNC
    ad_group = Column(String(64), nullable=False)
    expected_class = Column(String(20), nullable=False)
    actual_class = Column(String(20), nullable=False)
    is_compliant = Column(Boolean, default=True)
    details = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=utcnow)


class MesLpsPartSync(Base):
    __tablename__ = "mes_lps_part_syncs"

    id = Column(Integer, primary_key=True, index=True)
    part_number = Column(String(40), unique=True, index=True, nullable=False)
    description = Column(String(150), nullable=False)
    production_line = Column(String(50), nullable=False)  # Line-A-Weld, Line-B-Assembly, Line-C-Paint
    mes_revision = Column(String(20), nullable=False)
    lps_revision = Column(String(20), nullable=False)
    bom_quantity = Column(Integer, default=1)
    sync_status = Column(String(20), default="SYNCED")  # SYNCED, DRIFT_DETECTED, FAILED
    last_synced_at = Column(DateTime, default=utcnow)


class ShiftIncident(Base):
    __tablename__ = "shift_incidents"

    id = Column(Integer, primary_key=True, index=True)
    ticket_code = Column(String(20), unique=True, index=True, nullable=False)
    line_area = Column(String(30), nullable=False)  # Production, Quality, Shipping
    shift = Column(String(20), nullable=False)  # Shift-1 (Day), Shift-2 (Swing), Shift-3 (Night)
    severity = Column(String(15), nullable=False)  # P1-Critical, P2-High, P3-Normal
    category = Column(String(50), nullable=False)  # AS400-Lock, Scanner-Offline, LPS-Label, MES-Sync
    summary = Column(String(200), nullable=False)
    status = Column(String(20), default="OPEN")  # OPEN, IN_TRIAGE, RESOLVED
    baseline_triage_mins = Column(Float, default=45.0)
    actual_triage_mins = Column(Float, nullable=True)
    created_at = Column(DateTime, default=utcnow)
    resolved_at = Column(DateTime, nullable=True)
