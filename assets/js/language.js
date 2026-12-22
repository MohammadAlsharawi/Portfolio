/* ==========================================================================
   English / Arabic (RTL) switcher.
   The English copy lives in the HTML itself; Arabic strings live here and are
   applied to elements carrying data-lang="key". Anything without an Arabic
   string stays in English (project names, certificate titles, tech terms).
   ========================================================================== */
(() => {
  'use strict';

  /* Strings carried over from the original site (keys end in "-ar"; normalised below). */
  const legacy = {
    'nav-home': 'الرئيسية',
    'nav-about': 'حولي',
    'nav-skills': 'المهارات',
    'nav-projects': 'المشاريع',
    'nav-experience': 'الخبرة',
    'nav-education': 'التعليم',
    'nav-certifications': 'الشهادات',
    'nav-services': 'الخدمات',
    'nav-testimonials': 'الآراء',
    'nav-contact': 'التواصل',
    'programming-languages-ar': 'لغات البرمجة',
    'ai-ml-data-ar': 'الذكاء الاصطناعي / التعلم الآلي / علوم البيانات',
    'backend-systems-ar': 'الخلفية والأنظمة',
    'devops-deployment-ar': 'DevOps والنشر',
    'security-networking-ar': 'الأمان والشبكات',
    'cloud-integrations-ar': 'السحابة والتكاملات',
    'project-team-ar': 'مهارات المشروع والفريق',
    'real-time-systems-ar': 'التطبيقات الزمنية / الأنظمة المتقدمة',
    'other-skills-ar': 'مهارات تقنية أخرى',
    'java-ar': 'جافا',
    'git-ar': 'Git',
    'github-ar': 'GitHub',
    'gitlab-ar': 'GitLab',
    'postman-ar': 'Postman',
    'payment-gateways-ar': 'بوابات الدفع',
    'network-security-ar': 'أمان الشبكة',
    'ethical-hacking-ar': 'الاختراق الأخلاقي',
    'cybersecurity-ar': 'الأمن السيبراني',
    'dns-management-ar': 'إدارة DNS',
    'security-management-ar': 'إدارة الأمان',
    'project-management-ar': 'إدارة المشاريع',
    'time-management-ar': 'إدارة الوقت',
    'team-management-ar': 'إدارة الفريق',
    'communication-ar': 'التواصل',
    'tensorflow-ar': 'TensorFlow',
    'pytorch-ar': 'PyTorch',
    'seaborn-ar': 'Seaborn',
    'pandas-ar': 'Pandas',
    'scikit-learn-ar': 'Scikit-learn',
    'numpy-ar': 'NumPy',
    'opencv-ar': 'OpenCV',
    'matplotlib-ar': 'Matplotlib',
    'system-administration-ar': 'إدارة النظام',
    'authentication-ar': 'المصادقة',
    'authorization-ar': 'التفويض',
    'docker-ar': 'Docker',
    'system-deployment-ar': 'نشر النظام',
    'cloudflare-ar': 'Cloudflare',
    'cloud-applications-ar': 'تطبيقات السحابة',
    'firebase-ar': 'Firebase',
    'pusher-ar': 'Pusher',
    'notification-systems-ar': 'أنظمة الإشعارات',
    'sns-ar': 'Amazon SNS',
    'filament-dashboard-ar': 'لوحة Filament',
    'rag-systems-ar': 'أنظمة RAG',
    'generative-ai-ar': 'ذكاء اصطناعي توليدي',
    'fuzzy-systems-ar': 'أنظمة ضبابية',
    'neural-networks-ar': 'شبكات عصبية',
    'prompt-engineering-ar': 'هندسة التلقين',
    'computer-vision-ar': 'رؤية الحاسوب',
    'llm-ar': 'LLM',
    'nlp-ar': 'معالجة اللغة الطبيعية',
    'real-time-apps-ar': 'تطبيقات زمنية حقيقية',
    'trading-systems-ar': 'أنظمة تداول',
    'payment-systems-ar': 'أنظمة دفع',
    'blockchain-ar': 'بلوكشين',
    'icdl-ar': 'ICDL',
    'a-plus-ar': 'A+',
    'rifad-title-ar': 'ريفاد',
    'rifad-short-ar': 'مؤسسة تعليمية غير ربحية سورية',
    'rifad-desc-ar': 'مؤسسة تعليمية غير ربحية مخصصة لتمكين المعلمين وتطوير الطلاب وإعادة بناء مستقبل التعليم في سوريا.',
    'rifad-role-ar': 'إدارة المشروع، API خلفية، لوحة Filament',
    'rifad-tech-ar': 'Laravel, Filament, MySQL',
    'allnewtech-title-ar': 'All New Tech UK',
    'allnewtech-short-ar': 'مزود حلول أمن بريطاني',
    'allnewtech-desc-ar': 'مزود حلول أمن وتكنولوجيا بريطاني متخصص في CCTV، إنذارات، مراقبة وصول، أتمتة ذكية.',
    'allnewtech-role-ar': 'إدارة المشروع، API خلفية، لوحة Filament',
    'allnewtech-tech-ar': 'Laravel, Filament, MySQL',
    'ai-engineer-ar': 'مهندس ذكاء اصطناعي',
    'backend-developer-ar': 'مطور خلفية',
    'experience-present-ar': '2025 – الحاضر',
    'hero-name-ar': 'محمد أحمد الشعراوي',
  };

  /* Strings written for the redesigned pages. */
  const added = {
    "skip": "تخطَّ إلى المحتوى",
    "brand-name": "محمد أحمد الشعراوي",
    "brand-short": "محمد الشعراوي",
    "menu": "القائمة",
    "menu-foot": "مهندس ذكاء اصطناعي ومطوّر Backend",
    "scroll": "مرّر للأسفل",
    "next-chapter": "الفصل التالي",
    "footer-mark": "الشعراوي",
    "footer-name": "محمد أحمد الشعراوي",
    "rights": "جميع الحقوق محفوظة.",
    "nav-Volunteering": "التطوع",
    "hero-eyebrow": "ملف الأعمال",
    "hero-subtitle": "مهندس ذكاء اصطناعي ومطوّر Backend",
    "hero-academic": "هندسة المعلوماتية والاتصالات - اختصاص الذكاء الاصطناعي",
    "hero-desc": "مهندس ذكاء اصطناعي ومطوّر Backend شغوف، متخصص في أنظمة Laravel المتقدمة والتعلم الآلي والتعلم العميق وتطبيقات النماذج اللغوية الكبيرة. أبني أنظمة ذكية جاهزة للإنتاج وقابلة للتوسع.",
    "view-projects": "عرض المشاريع",
    "download-cv": "تحميل السيرة الذاتية",
    "contact-me": "تواصل معي",
    "portrait-tag": "ذكاء اصطناعي · Backend",
    "chapter-focus": "التركيز",
    "core-expertise": "الخبرات الأساسية",
    "highlights-ai": "حلول الذكاء الاصطناعي",
    "highlights-ai-d": "أنظمة تعلم آلي وتعلم عميق ونماذج لغوية جاهزة للإنتاج",
    "highlights-laravel": "Laravel Backend",
    "highlights-laravel-d": "واجهات برمجية ولوحات تحكم قابلة للتوسع",
    "highlights-integration": "التكامل مع الإنتاج",
    "highlights-integration-d": "دمج الذكاء الاصطناعي في أنظمة الإنتاج",
    "highlights-architecture": "هندسة نظيفة",
    "highlights-architecture-d": "هندسة نظيفة وجاهزية للإنتاج",
    "highlights-scalable": "تطوير قابل للتوسع",
    "highlights-scalable-d": "أنظمة ذكية قابلة للتوسع تحل مشكلات أعمال حقيقية",
    "stat-certs": "شهادة",
    "stat-projects": "مشاريع مميزة",
    "stat-roles": "أدوار مهنية",
    "stat-degree": "التقدم نحو التخرج",
    "chapter-journey": "الرحلة",
    "explore": "استكشف الموقع",
    "about-hero-desc": "مهندس ذكاء اصطناعي ومطوّر Backend شغوف ببناء أنظمة ذكية جاهزة للإنتاج.",
    "experience-hero-desc": "خبرة شاملة في هندسة الذكاء الاصطناعي وتطوير الـ Backend مع أنظمة إنتاجية.",
    "education-hero-desc": "خلفية أكاديمية في هندسة الذكاء الاصطناعي.",
    "certs-hero-desc": "شهادات مهنية تثبت خبرتي التقنية.",
    "skills-hero-desc": "خبرة تقنية شاملة في الذكاء الاصطناعي والـ Backend وDevOps والأمن وغيرها.",
    "projects-hero-desc": "أعمال مختارة تُعرض كدراسات حالة هندسية.",
    "services-hero-desc": "خدمات عالية الجودة في الذكاء الاصطناعي وتطوير الـ Backend لأعمالك.",
    "vol-hero-desc": "رحلتي في العمل التطوعي وخبرتي القيادية.",
    "contact-hero-desc": "لا تتردد في التواصل معي في أي وقت.",
    "closing-eyebrow": "لديك نظام في بالك؟",
    "closing-title": "لنبنِ معًا شيئًا ذكيًا",
    "start-project": "ابدأ مشروعك",
    "about-me": "نبذة عنّي",
    "my-experience": "الخبرة المهنية",
    "my-education": "الخلفية الأكاديمية",
    "certs-title": "شهادات وإنجازات",
    "skills-title": "المهارات التقنية",
    "projects-title": "أعمال مختارة",
    "services-title": "الخدمات المهنية",
    "vol-title": "العمل التطوعي",
    "contact-title": "لنتحدث",
    "who-i-am": "من أنا",
    "who-i-am-desc": "محمد أحمد الشعراوي، طالب في السنة الخامسة في الجامعة العربية الدولية (AIU) اختصاص الذكاء الاصطناعي. التخرج المتوقع: تموز 2027.",
    "about-specialization": "أتقن العربية والإنجليزية. التخصص الرئيسي: مهندس ذكاء اصطناعي ومطوّر Backend (Laravel).",
    "my-focus": "تركيزي",
    "focus-ai": "الذكاء الاصطناعي والتعلم الآلي",
    "focus-dl": "التعلم العميق وتطبيقات النماذج اللغوية",
    "focus-backend": "تطوير الـ Backend وأنظمة Laravel المتقدمة",
    "focus-integration": "دمج الذكاء الاصطناعي في أنظمة الإنتاج",
    "professional-goal": "الهدف المهني",
    "goal-desc": "بناء أنظمة ذكية قابلة للتوسع تحل مشكلات أعمال حقيقية. أركّز على الهندسة النظيفة وجاهزية الإنتاج والتكامل السلس بين الذكاء الاصطناعي والـ Backend.",
    "languages": "اللغات",
    "lang-ar": "العربية",
    "lang-en": "الإنجليزية",
    "lang-native": "اللغة الأم",
    "lang-fluent": "بطلاقة",
    "milestones": "المحطات",
    "role-label": "دور",
    "experience-now": "حتى الآن",
    "exp-ai-d": "تطوير أنظمة ذكية بتقنيات التعلم الآلي والتعلم العميق ودمج النماذج اللغوية وأنظمة RAG والشبكات العصبية ونشر حلول الذكاء الاصطناعي في الإنتاج.",
    "laravel-dev": "مطوّر Laravel",
    "exp-laravel-d": "أنظمة Backend قابلة للتوسع وواجهات برمجية وتحسين قواعد البيانات ومعماريات إنتاجية.",
    "exp-instructor": "مدرّب ومرشد Laravel",
    "aspdotnet-dev": "مطوّر ASP.NET ومدير مشروع",
    "exp-asp-d": "إدارة المشاريع وتطوير Backend بـ .NET وتكامل قواعد البيانات وتنسيق الفريق.",
    "machine-learning": "التعلم الآلي",
    "deep-learning": "التعلم العميق",
    "llm": "نماذج لغوية كبيرة (LLM)",
    "llm-apps": "تطبيقات النماذج اللغوية",
    "laravel": "Laravel",
    "mysql": "MySQL",
    "rest-apis": "REST APIs",
    "csharp": "C#",
    "cpp": "C++",
    "php": "PHP",
    "python": "Python",
    "html-css-js": "HTML/CSS/JS",
    "aiu-short": "الجامعة العربية الدولية",
    "aiu-university": "الجامعة العربية الدولية (AIU)",
    "edu-faculty": "هندسة المعلوماتية والاتصالات",
    "major-ai": "الاختصاص: الذكاء الاصطناعي",
    "fifth-year": "السنة الخامسة",
    "grad-2027": "التخرج المتوقع: تموز 2027",
    "progress-grad": "التقدم نحو التخرج",
    "progress-sub": "اكتمال المسيرة الأكاديمية",
    "edu-in-progress": "قيد الدراسة",
    "edu-label": "التعليم",
    "edu-expected": "متوقع",
    "edu-graduation": "التخرج",
    "cert-label": "شهادة",
    "certs-count": "شهادة، الأحدث أولًا — اختر أي شهادة لعرضها كاملة.",
    "year-only": "السنة",
    "vol-label": "تطوع",
    "vol-1-d": "انتقلت من دور المتطوع إلى قيادة مشروع تطوير البرمجيات، وأدير حاليًا فريق المتطوعين والعمليات اللوجستية وفريق البرمجيات لإنجاز فعاليات المبادرة وسير العمل بسلاسة.",
    "vol-2-d": "تمت ترقيتي إلى قائد فريق حيث أدرت المتطوعين ونظّمت المهام ونسّقت الفعاليات وأشرفت على فرق المتطوعين خلال الأنشطة والحملات.",
    "vol-3-d": "عملت كمتطوع عام شاركت في تنظيم الفعاليات ومساعدة الفرق ودعم العمليات اللوجستية والمساهمة في الأنشطة الإنسانية والمجتمعية.",
    "tech": "التقنيات",
    "my-role": "دوري",
    "blink-desc": "نظام ERP متكامل لشركة Blink Advertising لإدارة الحجوزات والجداول عبر شاشات Flex والإلكترونية والخارجية المنظّمة في فترات زمنية. يتضمن خريطة شوارع تفاعلية تعرض موقع كل لوحة أو شاشة مع تفاصيلها ومعاينات الفيديو، وإشعارات آلية، وأربعة أنواع من التقارير لكل فئة شاشات.",
    "dual-desc": "نظام ERP موحّد يجمع بيئتَي إدارة ضمن منصة واحدة لنفس المالك لإدارة وكالة إيمان شبيب ومشروع الفنون الرقمية (برعاية وزارة الثقافة)، ويغطي الأمور المالية والموظفين والمتطوعين والمستخدمين والصلاحيات.",
    "ant-desc": "مزود حلول أمن وتكنولوجيا بريطاني متخصص في أنظمة CCTV وأنظمة الإنذار والتحكم بالدخول والأتمتة الذكية للعقارات السكنية والتجارية، مع تركيز كبير على الموثوقية والأداء وراحة البال.",
    "dae-desc": "منصة لتعزيز الفنون الرقمية والتفاعلية المعاصرة كامتداد طبيعي للفنون البصرية التقليدية. تهدف إلى ترسيخ حضور الفنون الرقمية في المنظومة الثقافية وخلق مساحة داعمة للمستقلين والفنانين في مجالات مثل التصميم الغرافيكي والرسم الرقمي والخط والتصوير الفوتوغرافي والموشن غرافيك ومونتاج الفيديو. وإلى جانب كونها معرضًا افتراضيًا، يعمل الموقع كبوابة تعليمية وتفاعلية يستطيع الزوار من خلالها اكتشاف ورش العمل والمحاضرات المتخصصة والتسجيل فيها مباشرة.",
    "ai-ml-sol": "حلول الذكاء الاصطناعي والتعلم الآلي",
    "ai-ml-sol-desc": "نماذج ذكاء اصطناعي مخصصة وخطوط معالجة للتعلم الآلي ودمج النماذج اللغوية في تطبيقاتك. تعلم آلي وتعلم عميق ونشر في الإنتاج.",
    "laravel-backend": "Laravel Backend",
    "laravel-backend-desc": "واجهات برمجية قابلة للتوسع ومصادقة ولوحات تحكم للمؤسسات بمعمارية Laravel متقدمة.",
    "ai-integration": "دمج الذكاء الاصطناعي",
    "ai-integration-desc": "دمج سلس للذكاء الاصطناعي في الأنظمة القائمة وبيئات الإنتاج بمعمارية نظيفة وقابلة للتوسع.",
    "custom-apis": "واجهات برمجية مخصصة",
    "custom-apis-desc": "واجهات REST وأنظمة زمن حقيقي وخدمات مصغّرة بأداء وأمان عاليين.",
    "system-arch": "هندسة الأنظمة",
    "system-arch-desc": "استشارات الهندسة النظيفة وتصميم أنظمة قابلة للتوسع وتنفيذها وفق أفضل الممارسات.",
    "tech-consult": "استشارات تقنية",
    "tech-consult-desc": "إرشاد خبير في الذكاء الاصطناعي والـ Backend وتصميم الأنظمة واستراتيجيات التحسين.",
    "connect-me": "تواصل معي",
    "contact-big": "هل لديك مشروع أو فكرة أو سؤال؟",
    "send-message": "إرسال رسالة",
    "name": "اسمك",
    "email": "بريدك الإلكتروني",
    "subject": "الموضوع",
    "message": "رسالتك"
  };

  const AR = {};
  Object.keys(legacy).forEach(k => { AR[k.endsWith('-ar') ? k.slice(0, -3) : k] = legacy[k]; });
  Object.assign(AR, added);

  const root = document.documentElement;
  const originals = new WeakMap();
  let current = 'en';
  try { current = localStorage.getItem('lang') === 'ar' ? 'ar' : 'en'; } catch (_) { /* storage blocked */ }

  const nodes = () => Array.from(document.querySelectorAll('[data-lang]'));

  function syncButton() {
    const btn = document.querySelector('.language-switcher');
    if (!btn) return;
    btn.textContent = current === 'en' ? 'AR' : 'EN';
    btn.setAttribute('aria-label', current === 'en' ? 'التبديل إلى العربية (Switch to Arabic)' : 'Switch to English');
    btn.setAttribute('lang', current === 'en' ? 'ar' : 'en');
  }

  function apply(lang) {
    current = lang;
    root.lang = lang;
    root.dir = lang === 'ar' ? 'rtl' : 'ltr';
    nodes().forEach(el => {
      if (!originals.has(el)) originals.set(el, el.innerHTML);   // English source of truth
      const key = el.dataset.lang;
      if (lang === 'ar' && AR[key] !== undefined) el.textContent = AR[key];
      else el.innerHTML = originals.get(el);
    });
    syncButton();
    window.dispatchEvent(new Event('resize'));                   // let the scroll engine re-measure
  }

  function switchLanguage(lang) {
    try { localStorage.setItem('lang', lang); } catch (_) { /* ignore */ }
    apply(lang);
  }

  function init() {
    nodes().forEach(el => originals.set(el, el.innerHTML));
    if (current === 'ar') apply('ar'); else syncButton();
    const btn = document.querySelector('.language-switcher');
    if (btn) btn.addEventListener('click', () => switchLanguage(current === 'en' ? 'ar' : 'en'));
  }

  window.switchLanguage = switchLanguage;
  window.translations = { ar: AR };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
