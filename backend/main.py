import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from fastapi import FastAPI, Body, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BACKEND_DIR = Path(__file__).resolve().parent
BASE_DIR = BACKEND_DIR.parent
FRONTEND_DIR = BASE_DIR / "frontend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import ai_agent
from database import (
    register_teacher,
    login_teacher,
    get_user_by_token,
    add_evaluation_record,
    get_evaluation_records,
    delete_evaluation_record,
    get_tracking_stats,
    save_lesson_to_db,
    get_lessons_from_db,
    delete_lesson_from_db,
    get_academy_categories,
    get_academy_articles,
    add_academy_article,
    delete_academy_article,
    save_video_analysis_to_db,
    get_video_analyses_from_db,
    delete_video_analysis_from_db,
)


def get_active_model() -> str:
    if os.getenv("GROQ_API_KEY"):
        return "Groq Cloud (Llama-3.3-70B)"
    fn = getattr(ai_agent, "get_active_ollama_model", None)
    return fn() if callable(fn) else "qwen2.5:7b"


def call_hybrid_llm(prompt: str, max_tokens: int = 800) -> str:
    """يستخدم الذكاء الاصطناعي السحابي (Groq) عند رفعه على الإنترنت، أو Ollama المحلي على الحاسوب."""
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.35,
                "max_tokens": max_tokens,
            }
            req = urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {groq_key}",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                txt = data["choices"][0]["message"]["content"].strip()
                return re.sub(r"[#*]+", "", txt).strip()
        except Exception as exc:
            return f"⚠️ خطأ في الاتصال بالخادم السحابي: {exc}"

    # التشغيل المحلي عبر Ollama
    try:
        fn = getattr(ai_agent, "get_active_ollama_model", None)
        local_model = fn() if callable(fn) else "qwen2.5:7b"
        payload = {
            "model": local_model,
            "stream": False,
            "options": {"temperature": 0.35, "repeat_penalty": 1.32, "num_predict": max_tokens},
            "messages": [{"role": "user", "content": prompt}],
        }
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            txt = data.get("message", {}).get("content", "").strip()
            txt = re.sub(r"[\u4e00-\u9fff#*]+", "", txt).strip()
            if txt:
                return txt
    except Exception as exc:
        return f"⚠️ تعذر الاتصال بنموذج الذكاء الاصطناعي: {exc}"

    return "⚠️ لم يُرجع النموذج إجابة."


def generate_direct_academy_text(topic: str, category: str) -> str:
    web_snippets = []
    search_fn = getattr(ai_agent, "search_live_web", None)
    if callable(search_fn):
        try:
            for r in search_fn(f"{topic} {category}", max_results=5) or []:
                if r.get("snippet"):
                    web_snippets.append(f"- {r.get('title', '').strip()}: {r.get('snippet', '').strip()}")
        except Exception:
            pass

    refs = ("استعن بهذه المعطيات المرجعية:\n" + "\n".join(web_snippets) + "\n\n") if web_snippets else ""
    prompt = (
        f"أنت المساعد العلمي الذكي لمنصة «حِصّتي» (خبير في علوم الرياضة وقوانين التحكيم).\n"
        f"اشرح للأستاذ باللغة العربية الفصحى وبأسلوب تفاعلي مباشر ومفصل حول: «{topic}» ضمن محور «{category}».\n"
        f"{refs}"
        f"نظّم إجابتك وفق الهيكل التالي:\n"
        f"📌 أولاً — الإطار المفاهيمي\n"
        f"📏 ثانياً — المعطيات الرقمية والقانونية\n"
        f"⚙️ ثالثاً — القواعد الأساسية وآلية التطبيق\n"
        f"⚠️ رابعاً — الأخطاء الشائعة والمخالفات\n"
        f"🎯 خامساً — التوجيه البيداغوجي للأستاذ\n"
        f"يمنع استخدام رموز ### أو ** أو تكرار أي جملة."
    )
    return call_hybrid_llm(prompt, max_tokens=850)


app = FastAPI(
    title="حِصّتي - Hissati | المنصة السحابية لأستاذ التربية البدنية",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if (FRONTEND_DIR / "css").exists():
    app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
if (FRONTEND_DIR / "js").exists():
    app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


def current_teacher(x_auth_token: str = "") -> dict:
    return get_user_by_token(x_auth_token or "")


@app.get("/")
async def serve_index():
    return FileResponse(
        FRONTEND_DIR / "index.html",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/api/health")
@app.get("/api/status")
async def health_check():
    return {"status": "ok", "app": "حِصّتي (Hissati Cloud)", "model": get_active_model()}


# --- مسارات حسابات الأساتذة ---
@app.post("/api/auth/register")
async def api_register(payload: dict = Body(...)):
    return register_teacher(payload)


@app.post("/api/auth/login")
async def api_login(payload: dict = Body(...)):
    return login_teacher(payload)


@app.get("/api/auth/me")
async def api_me(x_auth_token: str = Header(default="")):
    return {"status": "ok", "user": current_teacher(x_auth_token)}


@app.get("/api/stats")
async def stats_endpoint(x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return {"status": "ok", "stats": get_tracking_stats(user["id"])}


@app.post("/api/chat")
@app.post("/api/ai/chat")
async def chat_endpoint(payload: dict = Body(...)):
    user_message = (payload.get("message") or payload.get("prompt") or payload.get("text") or "").strip()
    lang = payload.get("lang", "ar")
    if not user_message:
        err = "الرجاء كتابة سؤالك أولاً." if lang == "ar" else "Veuillez saisir votre question."
        return {"status": "error", "reply": err, "response": err}

    if os.getenv("GROQ_API_KEY"):
        reply = call_hybrid_llm(
            f"أنت المساعد البيداغوجي الذكي لمنصة «حِصّتي» الخاص بأساتذة التربية البدنية والرياضية في الجزائر. أجب باحترافية على: {user_message}",
            max_tokens=900,
        )
        return {"status": "ok", "reply": reply, "response": reply}

    result = ai_agent.ask_pedagogical_assistant(user_message=user_message, lang=lang)
    result["response"] = result.get("reply", "")
    return result


@app.post("/api/lesson-plan")
async def lesson_plan_endpoint(payload: dict = Body(...)):
    return ai_agent.generate_pedagogical_lesson_plan(payload)


@app.get("/api/lessons")
async def list_saved_lessons(x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return {"status": "ok", "lessons": get_lessons_from_db(user["id"])}


@app.post("/api/lessons")
async def create_saved_lesson(payload: dict = Body(...), x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return save_lesson_to_db(payload, user["id"])


@app.delete("/api/lessons/{lesson_id}")
async def remove_saved_lesson(lesson_id: int, x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return delete_lesson_from_db(lesson_id, user["id"])


@app.get("/api/evaluations")
async def list_evaluations(class_group: str = "", x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return {
        "status": "ok",
        "records": get_evaluation_records(class_group=class_group, user_id=user["id"]),
        "stats": get_tracking_stats(user["id"]),
    }


@app.post("/api/evaluations")
async def create_evaluation(payload: dict = Body(...), x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    res = add_evaluation_record(payload, user["id"])
    res["stats"] = get_tracking_stats(user["id"])
    return res


@app.delete("/api/evaluations/{record_id}")
async def remove_evaluation(record_id: int, x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    res = delete_evaluation_record(record_id, user["id"])
    res["stats"] = get_tracking_stats(user["id"])
    return res


@app.get("/api/academy")
async def list_academy(category: str = "", search: str = "", x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return {
        "status": "ok",
        "articles": get_academy_articles(category=category, search=search, user_id=user["id"]),
        "categories": get_academy_categories(user["id"]),
    }


@app.post("/api/academy")
async def create_academy_item(payload: dict = Body(...), x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    res = add_academy_article(payload, user["id"])
    res["categories"] = get_academy_categories(user["id"])
    return res


@app.delete("/api/academy/{article_id}")
async def remove_academy_item(article_id: int, x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    res = delete_academy_article(article_id, user["id"])
    res["categories"] = get_academy_categories(user["id"])
    return res


@app.post("/api/academy/generate")
async def generate_academy_card(payload: dict = Body(...), x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    topic = str(payload.get("topic", "")).strip()
    category = str(payload.get("category", "")).strip() or "مرجع علمي وبيداغوجي"
    if not topic:
        return {"status": "error", "message": "يرجى إدخال عنوان الموضوع."}

    generated_content = generate_direct_academy_text(topic=topic, category=category)
    summary_line = f"إجابة ذكية مفصّلة حول {topic}"

    saved = add_academy_article(
        {"category": category, "title": topic, "summary": summary_line, "content": generated_content},
        user["id"],
    )
    return {
        "status": "ok",
        "id": saved.get("id"),
        "article": {"title": topic, "summary": summary_line, "content": generated_content},
        "categories": get_academy_categories(user["id"]),
    }


@app.post("/api/video-lab/analyze")
async def analyze_biomechanics_endpoint(payload: dict = Body(...)):
    activity = str(payload.get("activity", "الوثب الطويل")).strip() or "الوثب الطويل"
    joint_name = str(payload.get("joint_name", "مفصل الركبة")).strip() or "مفصل الركبة"
    angle_deg = payload.get("angle_deg", 0)
    teacher_note = str(payload.get("teacher_note", "")).strip()

    prompt = (
        f"أنت خبير في البيوميكانيك الرياضي لمنصة «حِصّتي».\n"
        f"قام الأستاذ بتحليل فيديو لأداء تلميذ في نشاط «{activity}»:\n"
        f"- المفصل المقاس: {joint_name}\n"
        f"- الزاوية المسجلة: {angle_deg} درجة\n"
        f"- ملاحظة الأستاذ: {teacher_note or 'لا توجد'}\n\n"
        f"قدّم تحليلاً علميًا وبيداغوجيًا باللغة العربية الفصحى في 4 نقاط:\n"
        f"1. التقييم البيوميكانيكي للزاوية ({angle_deg}°)\n"
        f"2. الأثر الحركي على الأداء\n"
        f"3. الخطأ الشائع المحتمل\n"
        f"4. 3 تمارين تصحيحية عملية\n"
        f"يمنع استخدام رموز ### أو **."
    )
    analysis_text = call_hybrid_llm(prompt, max_tokens=700)
    return {"status": "ok", "analysis": analysis_text}


@app.get("/api/video-lab/saved")
async def list_saved_video_analyses(x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return {"status": "ok", "analyses": get_video_analyses_from_db(user["id"])}


@app.post("/api/video-lab/save")
async def create_saved_video_analysis(payload: dict = Body(...), x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return save_video_analysis_to_db(payload, user["id"])


@app.delete("/api/video-lab/saved/{analysis_id}")
async def remove_saved_video_analysis(analysis_id: int, x_auth_token: str = Header(default="")):
    user = current_teacher(x_auth_token)
    return delete_video_analysis_from_db(analysis_id, user["id"])
    import os
import sqlite3
import hashlib
import secrets
from pydantic import BaseModel
from fastapi import HTTPException

# إعداد قاعدة بيانات حسابات الأساتذة
os.makedirs("data", exist_ok=True)
USERS_DB_PATH = "data/hissati_users.db"

def init_users_db():
    conn = sqlite3.connect(USERS_DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_users_db()

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/api/register")
def register_teacher(req: RegisterRequest):
    pw_hash = hashlib.sha256(req.password.encode()).hexdigest()
    conn = sqlite3.connect(USERS_DB_PATH)
    try:
        conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (req.name, req.email.lower(), pw_hash)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="هذا البريد الإلكتروني مسجل مسبقاً")
    conn.close()
    return {"token": secrets.token_hex(16), "name": req.name, "email": req.email.lower()}

@app.post("/api/login")
def login_teacher(req: LoginRequest):
    pw_hash = hashlib.sha256(req.password.encode()).hexdigest()
    conn = sqlite3.connect(USERS_DB_PATH)
    row = conn.execute(
        "SELECT name, email FROM users WHERE email = ? AND password_hash = ?",
        (req.email.lower(), pw_hash)
    ).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة")
    return {"token": secrets.token_hex(16), "name": row[0], "email": row[1]}