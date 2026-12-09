import hashlib
import json
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "rafik.db"

DEFAULT_ACADEMY_ARTICLES = [
    {
        "category": "قوانين الألعاب الجماعية",
        "title": "قوانين كرة السلة الأساسية والتحكيم المدرسي (FIBA)",
        "summary": "أهم قواعد اللعب، الأخطاء، المخالفات، وأبعاد الملعب المطبقة في حصص التربية البدنية.",
        "content": (
            "• تشكيلة الفريق ومدة اللعب: يتكون الفريق من 5 لاعبين داخل الملعب (وحتى 7 احتياط). تُلعب المباراة الرسمية من 4 أرباع (10 دقائق لكل ربع)، وتُكيّف في الوسط المدرسي إلى شوطين من 10–15 دقيقة.\n"
            "• احتساب النقاط: الرمية الحرة = 1 نقطة، التصويب داخل قوس 6.75م = 2 نقطتان، التصويب من خارج قوس 6.75م = 3 نقاط.\n"
            "• المخالفات الزمنية والفنية: المشي بالكرة (أكثر من خطوتين دون تنطيط)، التنطيط المزدوج، قاعدة 3 ثوانٍ داخل المنطقة المحرمة، قاعدة 8 ثوانٍ لعبور منتصف الملعب، وقاعدة 24 ثانية للهجمة.\n"
            "• الأخطاء الشخصية: يُستبعد اللاعب بعد ارتكاب 5 أخطاء شخصية، وتُمنح رميتان حرتان عند إعاقة لاعب في وضعية التصويب."
        ),
    },
    {
        "category": "قوانين الألعاب الجماعية",
        "title": "قوانين كرة اليد الأساسية والتحكيم المدرسي (IHF)",
        "summary": "القواعد التنظيمية لحركة اللاعب بالكرة، منطقة المرمى، والأخطاء في كرة اليد.",
        "content": (
            "• التشكيلة والملعب: 7 لاعبين لكل فريق (6 لاعبين + حارس مرمى) على ملعب أبعاده 40م × 20م، ومنطقة المرمى على بُعد 6 أمتار.\n"
            "• قاعدة الثلاثات: يُسمح للاعب بأخذ 3 خطوات كحد أقصى دون تنطيط، والاحتفاظ بالكرة لمدة 3 ثوانٍ كحد أقصى.\n"
            "• منطقة 6 أمتار: يُمنع على المهاجمين والمدافعين الدخول إلى منطقة المرمى (يُسمح بالارتقاء من خارج الخط والتصويب في الهواء قبل الهبوط).\n"
            "• العقوبات التدريجية: الإنذار (البطاقة الصفراء)، الإقصاء لمدة دقيقتين (2 Min)، والاستبعاد (البطاقة الحمراء)، ورمية 7 أمتار عند إفشال فرصة هدف محققة."
        ),
    },
    {
        "category": "فيزيولوجيا الجهد البدني",
        "title": "أنظمة إنتاج الطاقة وتطبيقاتها في حصة التربية البدنية",
        "summary": "فهم كيفية تزويد العضلة بالطاقة (ATP) لضبط الشدة وفترات الراحة لتلاميذ الطور المتوسط.",
        "content": (
            "1. النظام اللاهوائي اللاحمضي (ATP-PC): يغطي الجهود القصوى القصيرة جدًا (1–8 ثوانٍ) مثل الانطلاق في الجري السريع والارتقاء في الوثب الطويل، ويتطلب راحة تامة (2–3 دقائق).\n"
            "2. النظام اللاهوائي اللاكتيكي: يسود في الجهود عالية الشدة (15 ثانية إلى دقيقتين) ويؤدي لتراكم حمض اللبن.\n"
            "3. النظام الهوائي (Aérobie): يعتمد على الأكسجين في الجهود المتوسطة والمستمرة (أكثر من 3 دقائق) لتطوير التحمل العام."
        ),
    },
    {
        "category": "التعلم الحركي",
        "title": "مراحل اكتساب المهارة الحركية وتوظيف التغذية الراجعة (Feedback)",
        "summary": "تدرج التلميذ من الفهم الذهني للحركة إلى الأداء الآلي المتقن.",
        "content": (
            "• المرحلة المعرفية (التوافق الخام): يكتشف التلميذ الهدف من الحركة ويكثر من الأخطاء؛ دور الأستاذ تقديم نموذج بصري واضح.\n"
            "• المرحلة الترابطية (التوافق الدقيق): تتناقص الأخطاء ويتحسن الربط الحركي؛ دور الأستاذ تصحيح خطأ واحد في كل مرة.\n"
            "• المرحلة الآلية (التثبيت): تؤدى المهارة بانسيابية مع القدرة على التركيز في محيط اللعب."
        ),
    },
    {
        "category": "البيوميكانيك",
        "title": "الأسس البيوميكانيكية للتوازن والارتكاز في الأنشطة الرياضية",
        "summary": "تطبيق مبادئ مركز الثقل وقاعدة الارتكاز لتصحيح وضعيات التلاميذ ميدانيًا.",
        "content": (
            "• قاعدة الارتكاز ومركز الثقل: اتساع قاعدة الارتكاز وانخفاض مركز الثقل (ثني الركبتين) يزيد من ثبات الجسم وتوازنه.\n"
            "• نقل كمية الحركة: في الرمي والتصويب يبدأ الدفع من القدمين ثم الجذع فالكتف والذراع لضمان أقصى سرعة.\n"
            "• امتصاص الصدمات: عند الهبوط من الوثب يجب ثني مفاصل الكاحلين والركبتين والوركين بالتتابع."
        ),
    },
    {
        "category": "البيداغوجيا والمنهاج",
        "title": "هيكلة الحصة التعليمية وفق المقاربة بالكفاءات",
        "summary": "المرجع المنهجي لبناء المذكرة البيداغوجية وتوزيع أزمنة الحصة.",
        "content": (
            "1. المرحلة التحضيرية (10–15 د): تهيئة تنظيمية، تسخين عام ثم خاص يخدم عضلات ومفاصل النشاط.\n"
            "2. المرحلة الرئيسية (30–35 د): موقف تعلمي لاكتساب المهارة وتصحيحها يليه موقف إدماجي أو منافسة مصغرة.\n"
            "3. المرحلة الختامية (5–10 د): العودة للهدوء عبر المشي البطيء، الإطالة، والحوصلة التقويمية."
        ),
    },
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: str = "") -> str:
    if not salt:
        salt = secrets.token_hex(8)
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    if "$" not in stored_hash:
        return False
    salt, _ = stored_hash.split("$", 1)
    return hash_password(password, salt) == stored_hash


def generate_pedagogical_remark(avg_score: float) -> str:
    if avg_score >= 18.0:
        return "امتياز وتفوق بدني ومهاري رائع، واصل"
    if avg_score >= 16.0:
        return "أداء ممتاز ومردود حركي متميز جداً"
    if avg_score >= 14.0:
        return "نتائج جيدة جداً وتحكم سليم في المهارات"
    if avg_score >= 12.0:
        return "أداء جيد ومقبول، بإمكانك تقديم الأفضل"
    if avg_score >= 10.0:
        return "نتائج متوسطة، يحتاج إلى مزيد من العمل والتركيز"
    if avg_score >= 8.0:
        return "دون المتوسط، يستوجب بذل مجهود أكبر في الحصص"
    return "نتائج ضعيفة، يحتاج إلى متابعة وتحفيز مستمر"


def _ensure_column(conn: sqlite3.Connection, table: str, col: str, col_def: str) -> None:
    cols = [r["name"] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]
    if col not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}")


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                school_name TEXT DEFAULT 'متوسطة الشهيد',
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                token TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )

        # إنشاء الحساب الافتراضي للأستاذ بوجريو رستم
        default_email = "rostom@hissati.dz"
        existing_admin = conn.execute("SELECT id FROM users WHERE email = ?", (default_email,)).fetchone()
        if not existing_admin:
            conn.execute(
                "INSERT INTO users (full_name, school_name, email, password_hash, token, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    "بوجريو رستم",
                    "متوسطة الشهيد",
                    default_email,
                    hash_password("123456"),
                    secrets.token_hex(24),
                    datetime.now().strftime("%Y-%m-%d"),
                ),
            )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER DEFAULT 1,
                student_name TEXT NOT NULL,
                class_group TEXT NOT NULL,
                term TEXT DEFAULT 'الفصل الأول',
                activity TEXT NOT NULL,
                test_type TEXT DEFAULT 'تقويم فصلي',
                performance TEXT DEFAULT '',
                eval_score REAL DEFAULT 0,
                continuous_score REAL DEFAULT 0,
                exam_score REAL DEFAULT 0,
                score REAL NOT NULL,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
        _ensure_column(conn, "evaluations", "user_id", "INTEGER DEFAULT 1")
        _ensure_column(conn, "evaluations", "eval_score", "REAL DEFAULT 0")
        _ensure_column(conn, "evaluations", "continuous_score", "REAL DEFAULT 0")
        _ensure_column(conn, "evaluations", "exam_score", "REAL DEFAULT 0")
        _ensure_column(conn, "evaluations", "term", "TEXT DEFAULT 'الفصل الأول'")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS saved_lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER DEFAULT 1,
                school TEXT,
                teacher TEXT,
                level TEXT,
                class_group TEXT,
                activity TEXT,
                session_type TEXT,
                plan_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        _ensure_column(conn, "saved_lessons", "user_id", "INTEGER DEFAULT 1")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS academy_articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER DEFAULT 0,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                summary TEXT DEFAULT '',
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        _ensure_column(conn, "academy_articles", "user_id", "INTEGER DEFAULT 0")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS video_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER DEFAULT 1,
                student_name TEXT DEFAULT '',
                activity TEXT NOT NULL,
                joint_name TEXT NOT NULL,
                angle_deg REAL NOT NULL,
                teacher_note TEXT DEFAULT '',
                analysis_text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        _ensure_column(conn, "video_analyses", "user_id", "INTEGER DEFAULT 1")

        existing_count = conn.execute("SELECT COUNT(*) AS cnt FROM academy_articles").fetchone()["cnt"]
        now_str = datetime.now().strftime("%Y-%m-%d")
        if existing_count == 0:
            for art in DEFAULT_ACADEMY_ARTICLES:
                conn.execute(
                    "INSERT INTO academy_articles (user_id, category, title, summary, content, created_at) VALUES (0, ?, ?, ?, ?, ?)",
                    (art["category"], art["title"], art["summary"], art["content"], now_str),
                )
        conn.commit()


init_db()


# --- إدارة حسابات الأساتذة ---
def register_teacher(payload: dict) -> dict:
    full_name = str(payload.get("full_name", "")).strip()
    school_name = str(payload.get("school_name", "")).strip() or "متوسطة"
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", "")).strip()

    if not full_name or not email or len(password) < 4:
        return {"status": "error", "message": "يرجى إدخال الاسم الكامل، البريد الإلكتروني، وكلمة مرور (4 أحرف على الأقل)."}

    token = secrets.token_hex(24)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO users (full_name, school_name, email, password_hash, token, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (full_name, school_name, email, hash_password(password), token, created_at),
            )
            conn.commit()
            return {
                "status": "ok",
                "user": {
                    "id": cursor.lastrowid,
                    "full_name": full_name,
                    "school_name": school_name,
                    "email": email,
                    "token": token,
                },
            }
    except sqlite3.IntegrityError:
        return {"status": "error", "message": "هذا البريد الإلكتروني مسجل مسبقًا، اختر تسجيل الدخول."}


def login_teacher(payload: dict) -> dict:
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", "")).strip()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not row or not verify_password(password, row["password_hash"]):
            return {"status": "error", "message": "البريد الإلكتروني أو كلمة المرور غير صحيحة."}
        token = secrets.token_hex(24)
        conn.execute("UPDATE users SET token = ? WHERE id = ?", (token, row["id"]))
        conn.commit()
        return {
            "status": "ok",
            "user": {
                "id": row["id"],
                "full_name": row["full_name"],
                "school_name": row["school_name"],
                "email": row["email"],
                "token": token,
            },
        }


def get_user_by_token(token: str) -> dict:
    if token:
        with get_connection() as conn:
            row = conn.execute("SELECT id, full_name, school_name, email FROM users WHERE token = ?", (token,)).fetchone()
            if row:
                return dict(row)
    with get_connection() as conn:
        row = conn.execute("SELECT id, full_name, school_name, email FROM users ORDER BY id ASC LIMIT 1").fetchone()
        return dict(row) if row else {"id": 1, "full_name": "بوجريو رستم", "school_name": "متوسطة الشهيد", "email": "rostom@hissati.dz"}


# --- دوال التقييم المعزولة لكل أستاذ ---
def add_evaluation_record(payload: dict, user_id: int = 1) -> dict:
    student_name = str(payload.get("student_name", "")).strip()
    class_group = str(payload.get("class_group", "2م1")).strip() or "2م1"
    term = str(payload.get("term", "الفصل الأول")).strip() or "الفصل الأول"
    activity = str(payload.get("activity", "كرة اليد")).strip() or "كرة اليد"
    test_type = str(payload.get("test_type", "تقويم فصلي (تقويم + فرض + امتحان)")).strip() or "تقويم فصلي"
    performance = str(payload.get("performance", "")).strip()

    try:
        eval_score = float(payload.get("eval_score", 0))
        continuous_score = float(payload.get("continuous_score", 0))
        exam_score = float(payload.get("exam_score", 0))
        avg_score = round((eval_score + continuous_score + exam_score) / 3.0, 2)
    except (TypeError, ValueError):
        eval_score = continuous_score = exam_score = avg_score = 0.0

    notes = str(payload.get("notes", "")).strip() or generate_pedagogical_remark(avg_score)
    if not student_name:
        return {"status": "error", "message": "يرجى إدخال اسم ولقب التلميذ."}

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM evaluations WHERE user_id = ? AND student_name = ? AND class_group = ? AND term = ?",
            (user_id, student_name, class_group, term),
        ).fetchone()

        if existing:
            conn.execute(
                """
                UPDATE evaluations
                SET activity = ?, test_type = ?, performance = ?, eval_score = ?, continuous_score = ?, exam_score = ?, score = ?, notes = ?, created_at = ?
                WHERE id = ? AND user_id = ?
                """,
                (activity, test_type, performance, eval_score, continuous_score, exam_score, avg_score, notes, created_at, existing["id"], user_id),
            )
            conn.commit()
            return {"status": "ok", "id": existing["id"], "score": avg_score, "notes": notes}

        cursor = conn.execute(
            """
            INSERT INTO evaluations
            (user_id, student_name, class_group, term, activity, test_type, performance, eval_score, continuous_score, exam_score, score, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, student_name, class_group, term, activity, test_type, performance, eval_score, continuous_score, exam_score, avg_score, notes, created_at),
        )
        conn.commit()
        return {"status": "ok", "id": cursor.lastrowid, "score": avg_score, "notes": notes}


def get_evaluation_records(class_group: str = "", user_id: int = 1) -> list[dict]:
    with get_connection() as conn:
        if class_group.strip():
            rows = conn.execute(
                "SELECT * FROM evaluations WHERE user_id = ? AND class_group LIKE ? ORDER BY id DESC",
                (user_id, f"%{class_group.strip()}%"),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM evaluations WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
        return [dict(r) for r in rows]


def delete_evaluation_record(record_id: int, user_id: int = 1) -> dict:
    with get_connection() as conn:
        conn.execute("DELETE FROM evaluations WHERE id = ? AND user_id = ?", (record_id, user_id))
        conn.commit()
    return {"status": "ok"}


def get_tracking_stats(user_id: int = 1) -> dict:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS total, AVG(score) AS avg_score, MAX(score) AS max_score FROM evaluations WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        lessons_count = conn.execute("SELECT COUNT(*) AS cnt FROM saved_lessons WHERE user_id = ?", (user_id,)).fetchone()["cnt"]
        academy_count = conn.execute("SELECT COUNT(*) AS cnt FROM academy_articles WHERE user_id IN (0, ?)", (user_id,)).fetchone()["cnt"]
        return {
            "total_evaluations": row["total"] or 0,
            "average_score": round(float(row["avg_score"] or 0), 2),
            "max_score": round(float(row["max_score"] or 0), 2),
            "saved_lessons_count": lessons_count or 0,
            "academy_articles_count": academy_count or 0,
        }


# --- المذكرات المعزولة لكل أستاذ ---
def save_lesson_to_db(plan: dict, user_id: int = 1) -> dict:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO saved_lessons (user_id, school, teacher, level, class_group, activity, session_type, plan_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                user_id,
                str(plan.get("school", "")),
                str(plan.get("teacher", "")),
                str(plan.get("level", "")),
                str(plan.get("class_group", "")),
                str(plan.get("activity", "")),
                str(plan.get("session_type", "")),
                json.dumps(plan, ensure_ascii=False),
                created_at,
            ),
        )
        conn.commit()
        return {"status": "ok", "id": cursor.lastrowid}


def get_lessons_from_db(user_id: int = 1) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, level, activity, session_type, plan_json, created_at FROM saved_lessons WHERE user_id = ? ORDER BY id DESC",
            (user_id,),
        ).fetchall()
        result = []
        for r in rows:
            try:
                plan_data = json.loads(r["plan_json"])
            except Exception:
                plan_data = {}
            plan_data["db_id"] = r["id"]
            plan_data["created_at"] = r["created_at"]
            result.append(plan_data)
        return result


def delete_lesson_from_db(lesson_id: int, user_id: int = 1) -> dict:
    with get_connection() as conn:
        conn.execute("DELETE FROM saved_lessons WHERE id = ? AND user_id = ?", (lesson_id, user_id))
        conn.commit()
    return {"status": "ok"}


# --- الأكاديمية (المراجع العامة + بطاقات الأستاذ الخاصة) ---
def get_academy_categories(user_id: int = 1) -> list[str]:
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT category FROM academy_articles WHERE user_id IN (0, ?) ORDER BY id ASC", (user_id,)).fetchall()
        return [r["category"] for r in rows if r["category"]]


def get_academy_articles(category: str = "", search: str = "", user_id: int = 1) -> list[dict]:
    with get_connection() as conn:
        query = "SELECT * FROM academy_articles WHERE user_id IN (0, ?)"
        params: list = [user_id]
        if category.strip() and category.strip() != "الكل":
            query += " AND category = ?"
            params.append(category.strip())
        if search.strip():
            query += " AND (category LIKE ? OR title LIKE ? OR summary LIKE ? OR content LIKE ?)"
            term = f"%{search.strip()}%"
            params.extend([term, term, term, term])
        query += " ORDER BY id DESC"
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def add_academy_article(payload: dict, user_id: int = 1) -> dict:
    category = str(payload.get("category", "محور بيداغوجي عام")).strip() or "محور بيداغوجي عام"
    title = str(payload.get("title", "")).strip()
    summary = str(payload.get("summary", "")).strip()
    content = str(payload.get("content", "")).strip()
    if not title or not content:
        return {"status": "error", "message": "يرجى إدخال عنوان البطاقة ومحتواها."}
    created_at = datetime.now().strftime("%Y-%m-%d")
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO academy_articles (user_id, category, title, summary, content, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, category, title, summary, content, created_at),
        )
        conn.commit()
        return {"status": "ok", "id": cursor.lastrowid}


def delete_academy_article(article_id: int, user_id: int = 1) -> dict:
    with get_connection() as conn:
        conn.execute("DELETE FROM academy_articles WHERE id = ? AND user_id IN (0, ?)", (article_id, user_id))
        conn.commit()
    return {"status": "ok"}


# --- تحليلات الفيديو المعزولة لكل أستاذ ---
def save_video_analysis_to_db(payload: dict, user_id: int = 1) -> dict:
    student_name = str(payload.get("student_name", "")).strip() or "تلميذ"
    activity = str(payload.get("activity", "نشاط رياضي")).strip() or "نشاط رياضي"
    joint_name = str(payload.get("joint_name", "مفصل")).strip() or "مفصل"
    try:
        angle_deg = float(payload.get("angle_deg", 0) or 0)
    except (TypeError, ValueError):
        angle_deg = 0.0
    teacher_note = str(payload.get("teacher_note", "")).strip()
    analysis_text = str(payload.get("analysis_text", "")).strip()
    if not analysis_text:
        return {"status": "error", "message": "لا يوجد تحليل لحفظه."}

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO video_analyses (user_id, student_name, activity, joint_name, angle_deg, teacher_note, analysis_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, student_name, activity, joint_name, angle_deg, teacher_note, analysis_text, created_at),
        )
        conn.commit()
        return {"status": "ok", "id": cursor.lastrowid}


def get_video_analyses_from_db(user_id: int = 1) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM video_analyses WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
        return [dict(r) for r in rows]


def delete_video_analysis_from_db(analysis_id: int, user_id: int = 1) -> dict:
    with get_connection() as conn:
        conn.execute("DELETE FROM video_analyses WHERE id = ? AND user_id = ?", (analysis_id, user_id))
        conn.commit()
    return {"status": "ok"}