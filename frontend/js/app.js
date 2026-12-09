// التحقق من حالة الدخول فور فتح الموقع (منع ظهور أي اسم للزائر)
function checkVisitorAuthGate() {
  const token = localStorage.getItem("hissati_token");
  const teacherName = localStorage.getItem("hissati_user_name");
  const teacherEmail = localStorage.getItem("hissati_user_email");

  const gate = document.getElementById("visitorAuthGate");
  const app = document.getElementById("mainAppContainer");

  if (token && teacherName) {
    gate.style.display = "none";
    app.style.display = "block";
    document.getElementById("profileTeacherName").textContent = teacherName;
    document.getElementById("profileTeacherEmail").textContent = teacherEmail || "";
  } else {
    gate.style.display = "flex";
    app.style.display = "none";
    document.getElementById("profileTeacherName").textContent = "";
    document.getElementById("profileTeacherEmail").textContent = "";
  }
}

// التبديل بين تبويب تسجيل الدخول وإنشاء حساب
function switchAuthTab(mode) {
  const isLogin = mode === "login";
  document.getElementById("gateLoginForm").style.display = isLogin ? "block" : "none";
  document.getElementById("gateRegisterForm").style.display = isLogin ? "none" : "block";
  document.getElementById("tabLoginBtn").classList.toggle("active", isLogin);
  document.getElementById("tabRegisterBtn").classList.toggle("active", !isLogin);
  document.getElementById("gateAuthError").textContent = "";
}

// تنفيذ تسجيل الدخول
async function handleGateLogin(event) {
  event.preventDefault();
  const email = document.getElementById("gateLoginEmail").value.trim();
  const password = document.getElementById("gateLoginPass").value;
  const errEl = document.getElementById("gateAuthError");
  errEl.textContent = "";

  try {
    const res = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();

    if (!res.ok) {
      errEl.textContent = data.detail || "بيانات الدخول غير صحيحة.";
      return;
    }

    localStorage.setItem("hissati_token", data.token || "logged_in");
    localStorage.setItem("hissati_user_name", data.name || data.full_name || "أستاذ التربية البدنية");
    localStorage.setItem("hissati_user_email", email);
    checkVisitorAuthGate();
  } catch (err) {
    errEl.textContent = "تعذر الاتصال بالخادم، حاول مجدداً.";
  }
}

// تنفيذ إنشاء حساب جديد
async function handleGateRegister(event) {
  event.preventDefault();
  const name = document.getElementById("gateRegName").value.trim();
  const email = document.getElementById("gateRegEmail").value.trim();
  const password = document.getElementById("gateRegPass").value;
  const errEl = document.getElementById("gateAuthError");
  errEl.textContent = "";

  try {
    const res = await fetch("/api/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, full_name: name, email, password })
    });
    const data = await res.json();

    if (!res.ok) {
      errEl.textContent = data.detail || "تعذر إنشاء الحساب، ربما البريد مستخدم مسبقاً.";
      return;
    }

    localStorage.setItem("hissati_token", data.token || "logged_in");
    localStorage.setItem("hissati_user_name", name);
    localStorage.setItem("hissati_user_email", email);
    checkVisitorAuthGate();
  } catch (err) {
    errEl.textContent = "تعذر الاتصال بالخادم، حاول مجدداً.";
  }
}

// تسجيل الخروج النهائي والعودة لبوابة الزوار
function logoutTeacher() {
  localStorage.removeItem("hissati_token");
  localStorage.removeItem("hissati_user_name");
  localStorage.removeItem("hissati_user_email");
  checkVisitorAuthGate();
}

// التنقل بين أقسام المنصة
function openSection(sectionId, btnEl) {
  document.querySelectorAll(".app-section").forEach(sec => sec.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach(btn => btn.classList.remove("active"));
  const target = document.getElementById(sectionId);
  if (target) target.classList.add("active");
  if (btnEl) btnEl.classList.add("active");
}

// توليد مذكرة بيداغوجية
async function generateLessonPlan() {
  const activity = document.getElementById("lessonActivity").value.trim();
  const level = document.getElementById("lessonLevel").value.trim();
  const mode = document.getElementById("lessonMode").value;
  const out = document.getElementById("lessonOutput");
  if (!activity) return;

  out.textContent = "جاري توليد المذكرة...";
  try {
    const res = await fetch("/api/lesson", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${localStorage.getItem("hissati_token") || ""}`
      },
      body: JSON.stringify({ activity, level, mode })
    });
    const data = await res.json();
    out.textContent = data.content || data.result || "تم التوليد.";
  } catch {
    out.textContent = "حدث خطأ أثناء الاتصال بالذكاء الاصطناعي.";
  }
}

// المساعد الذكي
async function askAssistant() {
  const prompt = document.getElementById("aiPromptInput").value.trim();
  const out = document.getElementById("aiResponseOutput");
  if (!prompt) return;

  out.textContent = "جاري التفكير...";
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${localStorage.getItem("hissati_token") || ""}`
      },
      body: JSON.stringify({ message: prompt })
    });
    const data = await res.json();
    out.textContent = data.reply || data.response || "لا يوجد رد.";
  } catch {
    out.textContent = "حدث خطأ أثناء الاتصال بالخادم.";
  }
}

// إضافة نقطة تلميذ وحساب المعدل
function addStudentGrade() {
  const name = document.getElementById("studentName").value.trim();
  const c = parseFloat(document.getElementById("gradeContinuous").value) || 0;
  const t = parseFloat(document.getElementById("gradeTest").value) || 0;
  const e = parseFloat(document.getElementById("gradeExam").value) || 0;
  if (!name) return;

  const avg = ((c + t + e * 2) / 4).toFixed(2);
  const note = avg >= 16 ? "ممتاز" : avg >= 14 ? "جيد جداً" : avg >= 12 ? "جيد" : avg >= 10 ? "متوسط" : "يحتاج دعماً";

  const tbody = document.getElementById("gradesTableBody");
  tbody.innerHTML += `<tr><td>${name}</td><td>${c}</td><td>${t}</td><td>${e}</td><td><b>${avg}</b></td><td>${note}</td></tr>`;
  document.getElementById("studentName").value = "";
}

// مختبر الفيديو
function loadVideoPreview(event) {
  const file = event.target.files[0];
  if (!file) return;
  const video = document.getElementById("analysisVideo");
  video.src = URL.createObjectURL(file);
  video.style.display = "block";
}

function setVideoSpeed(rate) {
  const video = document.getElementById("analysisVideo");
  if (video) video.playbackRate = rate;
}

// تحميل الإضافات البيداغوجية من ملف الأستاذ
function downloadExtra(type) {
  let content = "";
  let filename = "document.doc";
  let mime = "application/msword";

  if (type === "lesson_template") {
    filename = "نموذج_مذكرة_بيداغوجية_حصتي.doc";
    content = `<html dir="rtl"><head><meta charset="utf-8"></head><body>
      <h2 style="text-align:center;">مذكرة بيداغوجية - التربية البدنية والرياضية</h2>
      <p><b>المؤسسة:</b> ...................... | <b>المستوى:</b> ......................</p>
      <p><b>النشاط:</b> ...................... | <b>الهدف الإجرائي:</b> ......................</p>
      <table border="1" style="width:100%; border-collapse:collapse;">
        <tr><th>المراحل</th><th>الوضعيات التعليمية</th><th>التوجيهات والتنظيم</th><th>المدة</th></tr>
        <tr><td>المرحلة التحضيرية</td><td>تسخين عام وخاص</td><td>تنظيم الفوج</td><td>15 د</td></tr>
        <tr><td>المرحلة الرئيسية</td><td>موقف تعلمي + لعبة شبه رياضية</td><td>تصحيح الأخطاء</td><td>35 د</td></tr>
        <tr><td>المرحلة الختامية</td><td>تهدئة وتقييم الحصة</td><td>مناقشة سريعة</td><td>10 د</td></tr>
      </table></body></html>`;
  } else if (type === "grading_sheet") {
    filename = "شبكة_التقويم_حصتي.csv";
    mime = "text/csv;charset=utf-8;";
    content = "\uFEFFالرقم,اللقب والاسم,التقويم المستمر,الفرض,الامتحان,المعدل,الملاحظة\n1,تلميذ تجريبي,15,14,16,15.25,جيد جداً\n";
  } else if (type === "safety_charter") {
    filename = "ميثاق_القسم_والسلامة_حصتي.doc";
    content = `<html dir="rtl"><head><meta charset="utf-8"></head><body>
      <h2>ميثاق القسم وقواعد الأمن والسلامة في حصة التربية البدنية</h2>
      <ul>
        <li>ارتداء البذلة الرياضية والحذاء الرياضي المناسب إلزامي.</li>
        <li>الالتزام بالتسخين الجيد قبل أي مجهود بدني لتفادي الإصابات.</li>
        <li>احترام الزملاء، قواعد اللعب، والعتاد الرياضي للمؤسسة.</li>
      </ul></body></html>`;
  }

  const blob = new Blob([content], { type: mime });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
}

document.addEventListener("DOMContentLoaded", checkVisitorAuthGate);