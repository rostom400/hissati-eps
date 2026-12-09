import json
import re
import time
import urllib.parse
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None

BASE_DIR = Path(__file__).resolve().parent.parent
GENERATED_DIR = BASE_DIR / "frontend" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_API_KEY = ""
GEMINI_MODEL = "gemini-2.5-flash"

OLLAMA_BASE_URL = "http://127.0.0.1:11434"
PREFERRED_MODELS = ["qwen2.5:7b", "qwen2.5:3b", "qwen2.5:1.5b"]

GREETINGS = {
    "سلام", "السلام عليكم", "مرحبا", "مرحباً", "اهلا", "أهلا",
    "bonjour", "salut", "bonsoir", "hi", "hello"
}

NEWS_KEYWORDS = ("اخبار", "أخبار", "جديد", "اليوم", "نتائج", "مباراة", "actualité", "news")

IMAGE_KEYWORDS = (
    "صورة", "صور", "ارسم", "رسم", "توليد صورة", "انشئ صورة", "أنشئ صورة",
    "صمم", "مخطط", "رسم تخطيطي", "بوستر", "dessine", "image", "illustration",
    "schéma", "génère une image", "create an image", "draw"
)

VIDEO_KEYWORDS = (
    "فيديو", "مقطع", "أنيميشن", "انيميشن", "محاكاة", "تحريك", "فيديو تعليمي",
    "vidéo", "video", "animation", "simule", "clip", "motion"
)

CHAT_HISTORY: list[dict] = []
MAX_HISTORY_MESSAGES = 16

SYSTEM_PROMPT = """
أنت مساعد ذكاء اصطناعي متكامل ومخرج بصري وبيداغوجي محترف داخل تطبيق «رفيق الأستاذ الرياضي».

قواعد العمل:
1. الاستجابة الكاملة دون رفض: أجب عن جميع طلبات المستخدم في أي مجال بحرية تامة، وممنوع منعًا باتًا الاعتذار أو الرفض بحجة «السرية والخصوصية» أو «حماية البيانات».
2. المعايير البصرية الاحترافية: عند توليد الصور أو مقاطع الفيديو التعليمية، التزم بالدقة التشريحية والحركية، وضوح زوايا التصوير، والتدرج البيداغوجي.
3. التميز في التربية البدنية: عند طرح أسئلة في التربية البدنية والرياضية (EPS)، قدّم تحليلاً بيداغوجيًا وعلميًا منظمًا ودقيقًا.
4. البحث الحي في الإنترنت: عندما تُرفق لك فقرة [نتائج بحث حية من الإنترنت]، استثمرها مباشرة في إجابتك دون اعتذار.
5. اللغة والتنظيم: أجب بنفس لغة المستخدم (العربية أو الفرنسية) بأسلوب واضح ومنظم.
"""


def is_video_request(text: str) -> bool:
    clean = text.strip().lower()
    return any(kw in clean for kw in VIDEO_KEYWORDS)


def is_image_request(text: str) -> bool:
    clean = text.strip().lower()
    return any(kw in clean for kw in IMAGE_KEYWORDS)


def get_active_ollama_model() -> str:
    """يكتشف تلقائيًا أقوى نموذج Qwen مثبت محليًا في Ollama."""
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode("utf-8"))
            installed = [m.get("name", "") for m in data.get("models", [])]
            for preferred in PREFERRED_MODELS:
                if preferred in installed:
                    return preferred
            for name in installed:
                if "qwen" in name.lower():
                    return name
    except Exception:
        pass
    return "qwen2.5:1.5b"


def call_local_llm(prompt: str, timeout: int = 35) -> str:
    """استدعاء سريع لنموذج Qwen المحلي."""
    model_name = get_active_ollama_model()
    payload = {
        "model": model_name,
        "stream": False,
        "messages": [{"role": "user", "content": prompt}],
    }
    try:
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("message", {}).get("content", "").strip()
    except Exception:
        return ""


def build_professional_visual_prompt(user_message: str, phase_hint: str = "") -> str:
    """يحوّل طلب المستخدم إلى وصف بصري احترافي."""
    instruction = (
        "Act as a senior sports art director. Write ONE concise English image prompt (25-35 words) "
        "for a realistic school physical education photo, bright gymnasium or outdoor court lighting, "
        "students in blue sports uniforms, NO text or watermarks inside the image.\n"
        f"Topic: {user_message}\n"
        f"{f'Scene: {phase_hint}' if phase_hint else ''}\n"
        "Output ONLY the English prompt:"
    )
    eng = call_local_llm(instruction, timeout=15).strip().strip('"').strip("'")
    if eng and len(eng) > 10:
        return f"{eng}, realistic educational sports photography, crisp focus, no text"
    return f"Realistic school physical education class photo, {user_message}, {phase_hint}, students in blue sportswear, bright lighting, no text"


def create_pro_svg_frame(seed: int, index: int, title: str, subtitle: str) -> str:
    """ينشئ رسمًا تكتيكيًا مخصصًا لكل مرحلة أو تمرين عند انقطاع الإنترنت."""
    filename = f"frame_{seed}_{index}.svg"
    filepath = GENERATED_DIR / filename
    safe_title = title[:36].replace("<", "").replace(">", "")
    safe_sub = subtitle[:48].replace("<", "").replace(">", "")

    if index == 0:
        # إحماء حول الأقماع
        elements = """
        <polygon points="180,290 195,255 210,290" fill="#f97316"/>
        <polygon points="385,290 400,255 415,290" fill="#f97316"/>
        <polygon points="590,290 605,255 620,290" fill="#f97316"/>
        <path d="M 150 220 Q 290 140 400 220 T 650 220" fill="none" stroke="#facc15" stroke-width="4" stroke-dasharray="10,6"/>
        <circle cx="210" cy="195" r="18" fill="#38bdf8" stroke="#fff" stroke-width="3"/>
        <circle cx="400" cy="220" r="18" fill="#38bdf8" stroke="#fff" stroke-width="3"/>
        <circle cx="580" cy="195" r="18" fill="#38bdf8" stroke="#fff" stroke-width="3"/>
        """
    elif index == 6:
        # تهدئة وإطالة في نصف دائرة
        elements = """
        <circle cx="400" cy="160" r="22" fill="#f97316" stroke="#fff" stroke-width="3"/>
        <path d="M 230 250 A 170 110 0 0 0 570 250" fill="none" stroke="#86efac" stroke-width="3" stroke-dasharray="8,6"/>
        <circle cx="240" cy="260" r="17" fill="#22c55e" stroke="#fff" stroke-width="3"/>
        <circle cx="320" cy="310" r="17" fill="#22c55e" stroke="#fff" stroke-width="3"/>
        <circle cx="400" cy="325" r="17" fill="#22c55e" stroke="#fff" stroke-width="3"/>
        <circle cx="480" cy="310" r="17" fill="#22c55e" stroke="#fff" stroke-width="3"/>
        <circle cx="560" cy="260" r="17" fill="#22c55e" stroke="#fff" stroke-width="3"/>
        """
    else:
        shift = (index % 4) * 65
        p1_x = 210 + shift
        p2_x = 590 - shift
        elements = f"""
        <path d="M {p1_x} 225 Q 400 135 {p2_x} 225" fill="none" stroke="#facc15" stroke-width="4" stroke-dasharray="8,6"/>
        <polygon points="{p1_x - 12},295 {p1_x},265 {p1_x + 12},295" fill="#f97316"/>
        <polygon points="{p2_x - 12},295 {p2_x},265 {p2_x + 12},295" fill="#f97316"/>
        <circle cx="{p1_x}" cy="225" r="21" fill="#f97316" stroke="#fff" stroke-width="3"/>
        <text x="{p1_x}" y="231" fill="#fff" font-family="Arial" font-size="14" font-weight="bold" text-anchor="middle">A</text>
        <circle cx="{p2_x}" cy="225" r="21" fill="#22c55e" stroke="#fff" stroke-width="3"/>
        <text x="{p2_x}" y="231" fill="#fff" font-family="Arial" font-size="14" font-weight="bold" text-anchor="middle">B</text>
        <circle cx="{(p1_x + p2_x)//2}" cy="180" r="11" fill="#facc15" stroke="#0f172a" stroke-width="2"/>
        """

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 800 450">
  <defs>
    <linearGradient id="courtGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#0369a1"/>
    </linearGradient>
  </defs>
  <rect width="800" height="450" fill="#e0f2fe"/>
  <rect x="40" y="55" width="720" height="330" rx="16" fill="url(#courtGrad)" stroke="#ffffff" stroke-width="4"/>
  <line x1="400" y1="55" x2="400" y2="385" stroke="#ffffff" stroke-width="3" stroke-dasharray="10,8" opacity="0.75"/>
  <circle cx="400" cy="220" r="55" fill="none" stroke="#ffffff" stroke-width="3" opacity="0.75"/>
  {elements}
  <text x="400" y="36" fill="#0f172a" font-family="Arial" font-size="18" font-weight="bold" text-anchor="middle">{safe_title}</text>
  <text x="400" y="422" fill="#334155" font-family="Arial" font-size="14" text-anchor="middle">{safe_sub}</text>
</svg>"""
    filepath.write_text(svg_content, encoding="utf-8")
    return f"/static/generated/{filename}"


def fetch_hd_visual(eng_prompt: str, seed: int, index: int, fallback_title: str, fallback_sub: str, width: int = 800, height: int = 450) -> tuple[str, bool]:
    """يجلب صورة توضيحية ويحفظها محليًا مع بديل تكتيكي فوري عند تعذر الاتصال."""
    encoded = urllib.parse.quote(eng_prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&nologo=true&seed={seed + index}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            img_bytes = resp.read()
            if img_bytes and len(img_bytes) > 1500:
                filename = f"pro_img_{seed}_{index}.jpg"
                (GENERATED_DIR / filename).write_bytes(img_bytes)
                return f"/static/generated/{filename}", True
    except Exception:
        pass
    return create_pro_svg_frame(seed, index, fallback_title, fallback_sub), False


def build_professional_video_package(user_message: str, lang: str = "ar") -> dict:
    """ينشئ تصورًا سينمائيًا من 4 مشاهد احترافية."""
    seed = int(time.time())
    default_scenes = [
        ("المشهد 1: التهيئة والوضعية الابتدائية", "تنظيم الفضاء البيداغوجي والإحماء الموجه", "athletes warming up on school sports field, wide angle"),
        ("المشهد 2: التنفيذ الحركي والأداء", "تفكيك المهارة الحركية والتوافق العضلي", "dynamic athletic movement execution, action shot"),
        ("المشهد 3: التصحيح البيوميكانيكي", "ضبط الارتكاز والتوازن الديناميكي", "physical education teacher guiding student posture"),
        ("المشهد 4: الوضعية التطبيقية الميدانية", "إدماج المهارة في وضعية لعب حقيقية", "students performing sports drill on court"),
    ]
    scenes_payload = []
    online_count = 0
    for idx, (title, caption, phase_hint) in enumerate(default_scenes):
        eng_prompt = build_professional_visual_prompt(user_message, phase_hint)
        frame_url, is_online = fetch_hd_visual(eng_prompt, seed, idx, title, caption, 1024, 576)
        if is_online:
            online_count += 1
        scenes_payload.append({"title": title, "caption": caption, "image_url": frame_url, "duration_ms": 3200})

    synopsis = call_local_llm(
        f"اكتب وصفًا احترافيًا موجزًا (4 نقاط مرقمة) لسيناريو الفيديو التعليمي حول: «{user_message}».",
        timeout=25,
    ) or "\n".join(f"• **{s['title']}**: {s['caption']}" for s in scenes_payload)

    return {
        "video_data": {"title": user_message[:60], "scenes": scenes_payload, "fps": 30},
        "synopsis": synopsis,
        "online": online_count > 0,
    }


def search_live_web(query: str, max_results: int = 5) -> list[dict]:
    clean_q = query.strip().lower().rstrip("؟?!")
    if DDGS is None or clean_q in GREETINGS or len(clean_q) < 4:
        return []
    results = []
    try:
        with DDGS() as ddgs:
            for item in ddgs.text(query, max_results=max_results):
                results.append({"title": item.get("title", ""), "snippet": item.get("body", ""), "url": item.get("href", "")})
    except Exception:
        pass
    return results


def ask_gemini_cloud(final_user_prompt: str) -> str | None:
    if not GEMINI_API_KEY:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    contents = [{"role": ("user" if m["role"] == "user" else "model"), "parts": [{"text": m["content"]}]} for m in CHAT_HISTORY[-MAX_HISTORY_MESSAGES:]]
    contents.append({"role": "user", "parts": [{"text": final_user_prompt}]})
    payload = {"systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]}, "contents": contents}
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=40) as response:
            data = json.loads(response.read().decode("utf-8"))
            candidates = data.get("candidates", [])
            if candidates:
                return "".join(p.get("text", "") for p in candidates[0].get("content", {}).get("parts", [])).strip()
    except Exception:
        return None
    return None


def ask_pedagogical_assistant(user_message: str, lang: str = "ar") -> dict:
    if is_video_request(user_message):
        vid_pkg = build_professional_video_package(user_message, lang=lang)
        full_reply = "🎬 **تم إنتاج الفيديو التعليمي وفق تصور إخراجي متكامل (4 مشاهد):**\n\n" + vid_pkg["synopsis"]
        CHAT_HISTORY.extend([{"role": "user", "content": user_message}, {"role": "assistant", "content": full_reply}])
        return {"status": "ok", "model": "Pro-Video-Studio + Qwen", "online_search": vid_pkg["online"], "video_data": vid_pkg["video_data"], "reply": full_reply}

    if is_image_request(user_message):
        seed = int(time.time())
        eng_prompt = build_professional_visual_prompt(user_message)
        image_url, is_online_img = fetch_hd_visual(eng_prompt, seed, 0, user_message[:40], "رفيق الأستاذ الرياضي", 1024, 576)
        analysis = call_local_llm(f"اكتب 3 نقاط مختصرة حول كيفية استثمار هذه الصورة في درس حول: «{user_message}».", timeout=20) or "• **تصميم بصري واضح جاهز للعرض التعليمي.**"
        full_reply = "🎨 **تم إنشاء الصورة الاحترافية بنجاح:**\n\n" + analysis
        CHAT_HISTORY.extend([{"role": "user", "content": user_message}, {"role": "assistant", "content": full_reply}])
        return {"status": "ok", "model": "Pro-Visual-Studio + Qwen", "online_search": is_online_img, "image_url": image_url, "reply": full_reply}

    web_results = search_live_web(user_message)
    final_user_prompt = user_message
    if web_results:
        ctx = "\n".join(f"- {r['title']}: {r['snippet']}" for r in web_results)
        final_user_prompt = f"[نتائج بحث حية]:\n{ctx}\n\nسؤال المستخدم: {user_message}"

    gemini_reply = ask_gemini_cloud(final_user_prompt)
    if gemini_reply:
        CHAT_HISTORY.extend([{"role": "user", "content": user_message}, {"role": "assistant", "content": gemini_reply}])
        return {"status": "ok", "model": GEMINI_MODEL, "online_search": bool(web_results), "reply": gemini_reply}

    model_name = get_active_ollama_model()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *CHAT_HISTORY[-MAX_HISTORY_MESSAGES:], {"role": "user", "content": final_user_prompt}]
    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/chat", data=json.dumps({"model": model_name, "stream": False, "messages": messages}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=100) as response:
            reply_text = json.loads(response.read().decode("utf-8")).get("message", {}).get("content", "").strip()
            CHAT_HISTORY.extend([{"role": "user", "content": user_message}, {"role": "assistant", "content": reply_text}])
            return {"status": "ok", "model": model_name, "online_search": bool(web_results), "reply": reply_text}
    except Exception as exc:
        return {"status": "error", "model": model_name, "reply": f"تعذر الاتصال بخدمة Ollama: {exc}"}


def generate_pedagogical_lesson_plan(payload: dict | None = None, **kwargs) -> dict:
    """يولّد مذكرة بيداغوجية مزدوجة (إدارية رسمية + إنفوجرافيك مصوّر) مع 7 صور توضيحية."""
    data = {}
    if isinstance(payload, dict):
        data.update(payload)
    data.update(kwargs)

    school = str(data.get("school", "متوسطة الشهيد")).strip() or "متوسطة الشهيد"
    teacher = str(data.get("teacher", "بوجريو رستم")).strip() or "بوجريو رستم"
    level = str(data.get("level", "تلاميذ السنة الثانية متوسط")).strip() or "تلاميذ السنة الثانية متوسط"
    class_group = str(data.get("class_group", "2م1 — مذكرة 01")).strip() or "2م1 — مذكرة 01"
    location = str(data.get("location", "ملعب المؤسسة / القاعة الرياضية")).strip() or "ملعب المؤسسة / القاعة الرياضية"
    domain = str(data.get("domain", "الميدان الجماعي")).strip() or "الميدان الجماعي"
    activity = str(data.get("activity", "كرة اليد")).strip() or "كرة اليد"
    session_type = str(data.get("session_type", "تحسين المهارات الأساسية")).strip() or "تحسين المهارات الأساسية"
    duration = str(data.get("duration", "45 دقيقة")).strip() or "45 دقيقة"
    equipment = str(data.get("equipment", "كرات، أقماع، شواخص، صافرة، صدريات.")).strip() or "كرات، أقماع، شواخص، صافرة."
    custom_obj = str(data.get("objective", "")).strip()

    prompt = (
        f"أنت خبير بيداغوجي في التربية البدنية والرياضية. أنشئ محتوى مذكرة إنفوجرافيك بصيغة JSON صارمة فقط (دون أي نص خارج الأقواس) "
        f"لنشاط: {activity}، الموضوع: {session_type}، المستوى: {level}، الهدف: {custom_obj or session_type}.\n"
        f'البنية المطلوبة:\n'
        f'{{"objectives":["هدف 1","هدف 2","هدف 3"],'
        f'"prep":{{"duration":"10 دقائق","objective":"تهيئة الجسم بدنياً وذهنياً للحصة.","exercises":["تمرين إحماء 1","تمرين إحماء 2","تمرين إحماء 3"]}},'
        f'"main":{{"duration":"30 دقيقة",'
        f'"explain":{{"title":"أولاً: شرح المهارة","duration":"5 د","points":["نقطة شرح 1","نقطة شرح 2","نقطة شرح 3"]}},'
        f'"stages":{{"title":"ثانياً: مراحل الأداء","duration":"10 د","points":["مرحلة أداء 1","مرحلة أداء 2","مرحلة أداء 3"]}},'
        f'"drills":{{"title":"ثالثاً: تطبيقات عملية وتدريبات","duration":"15 د","items":["1. تمرين تطبيقي أول","2. تمرين تطبيقي أثناء الحركة","3. تمرين تطبيقي في وضعيات مختلفة"]}}'
        f'}},'
        f'"final":{{"duration":"5 - 10 د","objective":"استعادة الحالة الطبيعية للجسم.","activities":["تمارين إطالة عضلية (أطراف عليا وسفلى).","تمارين تنفس عميق مع المشي الهادئ."]}},'
        f'"evaluation":{{"intro":"يُعتبر التلميذ متحكماً في المهارة إذا استطاع:","points":["معيار تقويم 1","معيار تقويم 2"]}},'
        f'"safety":["احترام المسافات بين التلاميذ.","التأكد من سلامة أرضية الملعب.","تجنب التمريرات القوية نحو الوجه.","استعمال أدوات وكرات مناسبة لأعمار التلاميذ."],'
        f'"success":["أداء المهارة بتوازن وتنسيق صحيح.","توجيه الأداة نحو المسار الصحيح.","امتصاص القوة والتحكم في الجسم.","تحقيق 8 محاولات ناجحة من أصل 10."],'
        f'"slogan":"{activity}... رياضة تصنع أبطال المستقبل"}}'
    )

    raw = call_local_llm(prompt, timeout=30)
    parsed = None
    if raw:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
            except Exception:
                parsed = None

    if not parsed or "main" not in parsed:
        parsed = {
            "objectives": [
                custom_obj or f"تحسين الأداء التقني في {activity} ({session_type}).",
                "تنمية سرعة رد الفعل والتوافق الحركي.",
                "تعزيز العمل الجماعي وروح الفريق.",
            ],
            "prep": {
                "duration": "10 دقائق",
                "objective": "تهيئة الجسم بدنياً وذهنياً للحصة.",
                "exercises": [
                    "جري خفيف حول الملعب.",
                    "تمارين إحماء عامة (مفاصل، عضلات).",
                    f"تمارين خاصة بالمهارة في {activity}.",
                ],
            },
            "main": {
                "duration": "30 دقيقة",
                "explain": {
                    "title": "أولاً: شرح المهارة",
                    "duration": "5 د",
                    "points": [
                        f"شرح الوضعية الصحيحة في {activity}.",
                        "الاستعداد الحركي والتركيز البصري.",
                        "توجيه الأطراف نحو مسار الحركة.",
                    ],
                },
                "stages": {
                    "title": "ثانياً: مراحل الأداء",
                    "duration": "10 د",
                    "points": [
                        "تنفيذ الحركة بتسلسل صحيح.",
                        "ثني المفاصل لامتصاص القوة والتوازن.",
                        "المحافظة على استقرار الجسم أثناء الأداء.",
                    ],
                },
                "drills": {
                    "title": "ثالثاً: تطبيقات عملية وتدريبات",
                    "duration": "15 د",
                    "items": [
                        f"1. تمرين {activity} من الثبات المباشر",
                        f"2. تمرين {activity} أثناء الحركة والتنقل",
                        f"3. تمرين {activity} في وضعيات مختلفة",
                    ],
                },
            },
            "final": {
                "duration": "5 - 10 د",
                "objective": "استعادة الحالة الطبيعية للجسم.",
                "activities": [
                    "تمارين إطالة عضلية (أطراف عليا وسفلى).",
                    "تمارين تنفس عميق مع المشي الهادئ.",
                ],
            },
            "evaluation": {
                "intro": "يُعتبر التلميذ متحكماً في المهارة إذا استطاع:",
                "points": [
                    f"تنفيذ مهارة {activity} بنجاح مع الحفاظ على التوازن.",
                    "تحقيق 8 من 10 محاولات ناجحة.",
                ],
            },
            "safety": [
                "احترام المسافات بين التلاميذ.",
                "التأكد من سلامة أرضية الملعب.",
                "تجنب التمريرات القوية نحو الوجه.",
                "استعمال كرات وأدوات مناسبة لأعمار التلاميذ.",
            ],
            "success": [
                "أداء المهارة بالوضعية الصحيحة.",
                "توجيه الجسم والأداة نحو المسار الصحيح.",
                "امتصاص القوة والتحكم في التوازن.",
                "نجاح 8 محاولات من أصل 10.",
            ],
            "slogan": f"{activity}... رياضة جماعية تصنع أبطال المستقبل",
        }

    seed = int(time.time())
    drills_list = parsed.get("main", {}).get("drills", {}).get("items", ["تمرين 1", "تمرين 2", "تمرين 3"])
    scene_specs = [
        (0, f"Students jogging and warming up around orange cones in school gym for {activity}", "الإحماء العام"),
        (1, f"Physical education coach demonstrating {activity} technique to a student in blue jersey", "شرح المهارة"),
        (2, f"Close up of hands holding and controlling a {activity} ball in gymnasium", "مراحل الأداء"),
        (3, f"Two students passing and catching a {activity} ball facing each other in gym", drills_list[0]),
        (4, f"Student running between orange cones while performing {activity} drill", drills_list[1] if len(drills_list) > 1 else "تمرين أثناء الحركة"),
        (5, f"Student kneeling on gym floor practicing low {activity} ball control near cone", drills_list[2] if len(drills_list) > 2 else "تمرين وضعيات مختلفة"),
        (6, f"Group of middle school students sitting on gym floor doing leg stretching cool down", "التهدئة والإطالة"),
    ]

    def _gen_one(spec):
        idx, eng_desc, label = spec
        url, _ = fetch_hd_visual(eng_desc, seed, idx, label, activity, 640, 360)
        return idx, url

    images_map = {}
    with ThreadPoolExecutor(max_workers=4) as executor:
        for idx, url in executor.map(_gen_one, scene_specs):
            images_map[idx] = url

    return {
        "status": "ok",
        "model": get_active_ollama_model(),
        "plan": {
            "school": school,
            "teacher": teacher,
            "level": level,
            "class_group": class_group,
            "location": location,
            "domain": domain,
            "activity": activity,
            "session_type": session_type,
            "duration": duration,
            "equipment": equipment,
            "objectives": parsed.get("objectives", []),
            "prep": {**parsed.get("prep", {}), "image_url": images_map.get(0, "")},
            "main": {
                "duration": parsed.get("main", {}).get("duration", "30 دقيقة"),
                "explain": {**parsed.get("main", {}).get("explain", {}), "image_url": images_map.get(1, "")},
                "stages": {**parsed.get("main", {}).get("stages", {}), "image_url": images_map.get(2, "")},
                "drills": {
                    "title": parsed.get("main", {}).get("drills", {}).get("title", "ثالثاً: تطبيقات عملية وتدريبات"),
                    "duration": parsed.get("main", {}).get("drills", {}).get("duration", "15 د"),
                    "items": [
                        {"title": drills_list[0] if len(drills_list) > 0 else "1. تمرين مباشر", "image_url": images_map.get(3, "")},
                        {"title": drills_list[1] if len(drills_list) > 1 else "2. تمرين أثناء الحركة", "image_url": images_map.get(4, "")},
                        {"title": drills_list[2] if len(drills_list) > 2 else "3. تمرين في وضعيات مختلفة", "image_url": images_map.get(5, "")},
                    ],
                },
            },
            "final": {**parsed.get("final", {}), "image_url": images_map.get(6, "")},
            "evaluation": parsed.get("evaluation", {}),
            "safety": parsed.get("safety", []),
            "success": parsed.get("success", []),
            "slogan": parsed.get("slogan", f"{activity}... رياضة تصنع أبطال المستقبل"),
        },
    }