const translations = {
  ar: {
    app_title: "رفيق الأستاذ الرياضي",
    nav_main: "القائمة الرئيسية",
    nav_dashboard: "لوحة التحكم الرئيسية",
    nav_assistant: "المساعد الذكي (AI)",
    nav_lessons: "تخطيط الدروس",
    nav_academy: "أكاديمية الأستاذ",
    nav_video: "مختبر تحليل الفيديو",
    nav_eval: "التقييم والمتابعة",
    server_status: "الخادم المحلي نشط (Offline Ready)",
    edu_level: "الطور المتوسط • التربية البدنية والرياضية",
    quick_ask: "+ استشارة ذكية",
    hero_title: "مرحبًا بك في رفيق الأستاذ الرياضي",
    hero_desc: "منصتك الذكية المتكاملة لإعداد البطاقات التقنية للحصص، تطوير الكفاءات البيداغوجية، وتحليل الأداء الحركي للمتعلمين بدقة علمية وخصوصية تامة.",
    hero_cta: "إعداد بطاقة حصة جديدة",
    stat_lessons: "بطاقات تقنية مُعدة",
    stat_modules: "وحدات تدريبية في الأكاديمية",
    stat_modes: "وضعا تحليل الفيديو (أستاذ / متعلم)",
    stat_privacy: "حماية هوية المتعلمين بمعرفات مشفرة",
    card_ai_title: "المساعد الذكي الحواري",
    card_ai_desc: "محادثة ثنائية اللغة (عربية / فرنسية) لحل المشكلات التعليمية وتنظيم مهام الأستاذ اليومية.",
    card_lesson_title: "تخطيط الدروس والحصص",
    card_lesson_desc: "توليد بطاقات تقنية متكاملة تشمل الأهداف الإجرائية، الإحماء، الجزء الرئيسي، والعودة إلى الهدوء.",
    card_acad_title: "أكاديمية الأستاذ",
    card_acad_desc: "دروس نظرية وتطبيقية في علوم الرياضة، مراحل تعلم المهارات الحركية، وتمارين تصحيحية.",
    card_video_title: "مختبر تحليل الفيديو",
    card_video_desc: "تحليل احتمالي للأداء الحركي للمتعلم وتقييم التنظيم البيداغوجي للأستاذ مع احترام الخصوصية.",
    card_eval_title: "التقييم والمتابعة",
    card_eval_desc: "متابعة التطور الحركي للمتعلمين عبر معرفات غير كاشفة للهوية ورسوم بيانية للمقارنة.",
    open_module: "فتح القسم",
    ai_panel_desc: "متصل بنموذج Qwen المحلي (يعمل دون إنترنت وبخصوصية تامة للإجابة عن استفساراتك البيداغوجية في التربية البدنية).",
    ai_welcome: "مرحبًا أستاذ! أنا رفيقك الذكي في التربية البدنية والرياضية. كيف يمكنني مساعدتك اليوم؟",
    send_btn: "إرسال",
    chat_placeholder: "اكتب سؤالك هنا بالعربية أو الفرنسية...",
    chat_thinking: "جاري تحليل سؤالك وصياغة الإجابة البيداغوجية محليًا...",
    chat_conn_error: "تعذر الاتصال بالخادم المحلي. تأكد من تشغيل الخادم في الطرفية.",
    lessons_panel_desc: "إعداد البطاقات التقنية لحصص التربية البدنية في الطور المتوسط (سيتم تفعيل التوليد والحفظ في المرحلة الخامسة).",
    academy_panel_desc: "مكتبة علوم الرياضة، تحليل المهارات الحركية، واختبارات التقييم الذاتي (سيتم بناؤها في المرحلة السادسة).",
    video_panel_desc: "تحليل أداء الأستاذ وتحليل الأداء الحركي للمتعلم باستخدام MediaPipe (سيتم تطويره في المرحلة السابعة).",
    eval_panel_desc: "سجلات المتعلمين بمعرفات غير كاشفة للهوية ومقارنة النتائج عبر المحاولات (سيتم بناؤها في المرحلة الثامنة).",
    lang_btn: "🌐 Français"
  },
  fr: {
    app_title: "Compagnon du Professeur EPS",
    nav_main: "Menu Principal",
    nav_dashboard: "Tableau de bord",
    nav_assistant: "Assistant Intelligent (IA)",
    nav_lessons: "Planification des Cours",
    nav_academy: "Académie de l'Enseignant",
    nav_video: "Laboratoire d'Analyse Vidéo",
    nav_eval: "Évaluation et Suivi",
    server_status: "Serveur local actif (Hors-ligne)",
    edu_level: "Cycle Moyen • Éducation Physique et Sportive",
    quick_ask: "+ Conseil IA",
    hero_title: "Bienvenue sur le Compagnon du Professeur EPS",
    hero_desc: "Votre plateforme intelligente intégrée pour préparer les fiches techniques, développer vos compétences pédagogiques et analyser la motricité des élèves en toute confidentialité.",
    hero_cta: "Nouvelle fiche technique",
    stat_lessons: "Fiches techniques créées",
    stat_modules: "Modules dans l'académie",
    stat_modes: "Modes d'analyse vidéo (Prof / Élève)",
    stat_privacy: "Protection des données (Identifiants anonymes)",
    card_ai_title: "Assistant Conversationnel IA",
    card_ai_desc: "Discussion bilingue (Arabe / Français) pour résoudre les problèmes pédagogiques et organiser vos tâches.",
    card_lesson_title: "Planification des Séances",
    card_lesson_desc: "Génération de fiches techniques complètes : objectifs opérationnels, échauffement, partie principale et retour au calme.",
    card_acad_title: "Académie de l'Enseignant",
    card_acad_desc: "Cours théoriques et pratiques en sciences du sport, apprentissage moteur et exercices correctifs.",
    card_video_title: "Laboratoire d'Analyse Vidéo",
    card_video_desc: "Analyse probabiliste du geste moteur de l'élève et évaluation pédagogique de l'enseignant.",
    card_eval_title: "Évaluation et Suivi",
    card_eval_desc: "Suivi de la progression motrice des élèves via des identifiants anonymes et graphiques comparatifs.",
    open_module: "Ouvrir le module",
    ai_panel_desc: "Connecté au modèle local Qwen (fonctionne 100% hors-ligne pour répondre à vos questions pédagogiques en EPS).",
    ai_welcome: "Bonjour Professeur ! Je suis votre assistant intelligent en EPS. Comment puis-je vous aider aujourd'hui ?",
    send_btn: "Envoyer",
    chat_placeholder: "Écrivez votre question en français ou en arabe...",
    chat_thinking: "Analyse pédagogique en cours via le modèle local Qwen...",
    chat_conn_error: "Impossible de joindre le serveur local. Vérifiez que le serveur est actif.",
    lessons_panel_desc: "Préparation des fiches techniques d'EPS pour le cycle moyen (génération et sauvegarde activées à l'étape 5).",
    academy_panel_desc: "Bibliothèque des sciences du sport, analyse des habiletés motrices et auto-évaluation (étape 6).",
    video_panel_desc: "Analyse de l'enseignant et de la motricité de l'élève avec MediaPipe (étape 7).",
    eval_panel_desc: "Dossiers anonymisés des élèves et comparaison des performances (étape 8).",
    lang_btn: "🌐 العربية"
  }
};

const sectionTitleKeys = {
  dashboard: "nav_dashboard",
  assistant: "nav_assistant",
  lessons: "nav_lessons",
  academy: "nav_academy",
  "video-lab": "nav_video",
  evaluation: "nav_eval"
};

let currentLang = "ar";
let activeSection = "dashboard";

function switchView(targetId) {
  if (!targetId) return;
  activeSection = targetId;

  document.querySelectorAll(".view-section").forEach((sec) => {
    sec.classList.remove("active");
  });

  const targetSection = document.getElementById(`view-${targetId}`);
  if (targetSection) {
    targetSection.classList.add("active");
  }

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.target === targetId);
  });

  const titleEl = document.getElementById("currentPageTitle");
  const titleKey = sectionTitleKeys[targetId] || "nav_dashboard";
  if (titleEl && translations[currentLang][titleKey]) {
    titleEl.textContent = translations[currentLang][titleKey];
  }

  const sidebar = document.getElementById("sidebar");
  if (sidebar) {
    sidebar.classList.remove("open");
  }
}

function applyLanguage(lang) {
  currentLang = lang;
  const dict = translations[lang];

  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (dict[key]) {
      el.textContent = dict[key];
    }
  });

  const titleEl = document.getElementById("currentPageTitle");
  const titleKey = sectionTitleKeys[activeSection] || "nav_dashboard";
  if (titleEl && dict[titleKey]) {
    titleEl.textContent = dict[titleKey];
  }

  const langBtn = document.getElementById("langSwitchBtn");
  if (langBtn) {
    langBtn.textContent = dict.lang_btn;
  }

  const chatInput = document.getElementById("chatInput");
  if (chatInput) {
    chatInput.placeholder = dict.chat_placeholder;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.target));
  });

  document.querySelectorAll("[data-jump]").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.jump));
  });

  const langBtn = document.getElementById("langSwitchBtn");
  if (langBtn) {
    langBtn.addEventListener("click", () => {
      applyLanguage(currentLang === "ar" ? "fr" : "ar");
    });
  }

  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (menuToggle && sidebar) {
    menuToggle.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  const sendChatBtn = document.getElementById("sendChatBtn");
  const chatInput = document.getElementById("chatInput");
  const chatMessages = document.getElementById("chatMessages");

  async function handleChatSend() {
    if (!chatInput || !chatMessages) return;
    const text = chatInput.value.trim();
    if (!text) return;

    const userBubble = document.createElement("div");
    userBubble.className = "chat-bubble user";
    userBubble.style.whiteSpace = "pre-wrap";
    userBubble.textContent = text;
    chatMessages.appendChild(userBubble);
    chatInput.value = "";

    const aiBubble = document.createElement("div");
    aiBubble.className = "chat-bubble ai";
    aiBubble.style.whiteSpace = "pre-wrap";
    aiBubble.textContent = translations[currentLang].chat_thinking;
    chatMessages.appendChild(aiBubble);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    chatInput.disabled = true;
    if (sendChatBtn) sendChatBtn.disabled = true;

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, lang: currentLang })
      });
      const data = await response.json();
      aiBubble.textContent = data.reply || translations[currentLang].chat_conn_error;
    } catch (err) {
      aiBubble.textContent = translations[currentLang].chat_conn_error;
    } finally {
      chatInput.disabled = false;
      if (sendChatBtn) sendChatBtn.disabled = false;
      chatInput.focus();
      chatMessages.scrollTop = chatMessages.scrollHeight;
    }
  }

  if (sendChatBtn) sendChatBtn.addEventListener("click", handleChatSend);
  if (chatInput) {
    chatInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") handleChatSend();
    });
  }
});