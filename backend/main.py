import os
import secrets
import smtplib
from email.mime.text import MIMEText
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, EmailStr

app = FastAPI(title="Hissati EPS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

USERS_DB: Dict[str, dict] = {}
PENDING_APPROVALS: Dict[str, str] = {}

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
APP_BASE_URL = os.getenv("APP_BASE_URL", "")

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_INDEX = BASE_DIR / "frontend" / "index.html"


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return HTMLResponse(content="<h3>منصة حِصّتي تعمل — تأكد من وجود ملف frontend/index.html</h3>", status_code=200)


def send_approval_email(teacher_name: str, teacher_email: str, approval_url: str) -> bool:
    if not (ADMIN_EMAIL and SMTP_USER and SMTP_PASSWORD):
        return False

    body = (
        f"وصل طلب إنشاء حساب جديد في منصة حِصّتي:\n\n"
        f"الاسم: {teacher_name}\n"
        f"البريد الإلكتروني: {teacher_email}\n\n"
        f"اضغط على الرابط التالي للموافقة وتفعيل الحساب:\n{approval_url}\n"
    )
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = "طلب موافقة على حساب جديد — منصة حِصّتي"
    msg["From"] = SMTP_USER
    msg["To"] = ADMIN_EMAIL

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, [ADMIN_EMAIL], msg.as_string())
        return True
    except Exception as exc:
        print(f"[APPROVAL EMAIL ERROR]: {exc}")
        return False


@app.post("/api/register")
def register_teacher(payload: RegisterRequest, request: Request):
    email_key = payload.email.lower().strip()

    if email_key in USERS_DB:
        if USERS_DB[email_key].get("active"):
            raise HTTPException(status_code=400, detail="هذا البريد الإلكتروني مسجل ومفعّل بالفعل.")
        raise HTTPException(
            status_code=202,
            detail="طلب الحساب قيد المراجعة؛ تم إرسال رابط الموافقة إلى بريد المسؤول."
        )

    token = secrets.token_urlsafe(24)
    teacher_name = payload.name.strip() or "أستاذ"

    USERS_DB[email_key] = {
        "name": teacher_name,
        "email": email_key,
        "password": payload.password,
        "active": False,
        "approval_token": token,
    }
    PENDING_APPROVALS[token] = email_key

    base_url = APP_BASE_URL.rstrip("/") if APP_BASE_URL else str(request.base_url).rstrip("/")
    approval_url = f"{base_url}/api/approve/{token}"

    email_sent = send_approval_email(
        teacher_name=teacher_name,
        teacher_email=email_key,
        approval_url=approval_url,
    )

    print(f"[NEW ACCOUNT REQUEST] Name: {teacher_name} | Email: {email_key} | Email Sent: {email_sent}")
    print(f"[APPROVAL LINK] -> {approval_url}")

    return {
        "status": "pending_approval",
        "email_sent": email_sent,
        "message": (
            "تم إرسال طلب إنشاء الحساب؛ سيصلك رابط الموافقة على البريد الإلكتروني لتفعيل الحساب."
        ),
    }


@app.get("/api/approve/{token}", response_class=HTMLResponse)
def approve_teacher(token: str):
    email_key = PENDING_APPROVALS.get(token)
    if not email_key or email_key not in USERS_DB:
        return HTMLResponse(
            content="<h3 dir='rtl' style='font-family:sans-serif;color:#b91c1c;'>رابط الموافقة غير صالح أو مستخدم من قبل.</h3>",
            status_code=404,
        )

    USERS_DB[email_key]["active"] = True
    USERS_DB[email_key].pop("approval_token", None)
    PENDING_APPROVALS.pop(token, None)

    return HTMLResponse(
        content=(
            "<div dir='rtl' style='font-family:sans-serif;max-width:480px;margin:40px auto;padding:24px;"
            "border:1px solid #d1fae5;border-radius:12px;background:#ecfdf5;color:#065f46;'>"
            "<h2>تمت الموافقة وتفعيل الحساب بنجاح</h2>"
            f"<p>تم تفعيل حساب الأستاذ: <strong>{USERS_DB[email_key]['email']}</strong>.</p>"
            "<p>يمكن لصاحب الحساب الآن تسجيل الدخول إلى منصة حِصّتي.</p>"
            "</div>"
        ),
        status_code=200,
    )


@app.post("/api/login")
def login_teacher(payload: LoginRequest):
    email_key = payload.email.lower().strip()
    user = USERS_DB.get(email_key)

    if not user or user.get("password") != payload.password:
        raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة.")

    if not user.get("active"):
        raise HTTPException(
            status_code=403,
            detail="حسابك بانتظار موافقة المسؤول عبر رابط الموافقة المرسل بالبريد.",
        )

    return {
        "status": "ok",
        "name": user["name"],
        "email": user["email"],
    }