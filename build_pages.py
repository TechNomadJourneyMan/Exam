#!/usr/bin/env python3
# Генерирует marketing.html и digital.html из общего шаблона,
# вытаскивая массивы данных из исходных HTML-файлов.
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT.parent / "Маркетинг"

def slice_array(text, start_token):
    """Вернуть JS-литерал массива, начиная с '[' после start_token до парного ']'."""
    i = text.index(start_token)
    i = text.index("[", i)
    depth = 0
    for j in range(i, len(text)):
        ch = text[j]
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return text[i:j+1]
    raise ValueError("array not closed for " + start_token)

mk = (SRC / "marketing-exam.html").read_text(encoding="utf-8")
dg = (SRC / "Digital" / "digital-marketing-exam.html").read_text(encoding="utf-8")

THEORY = slice_array(mk, "var THEORY=")
PRACTICAL = slice_array(mk, "var PRACTICAL=")
CARDS = slice_array(dg, "const CARDS")
CATEGORIES = slice_array(dg, "const CATEGORIES")

MK_CATS = """[
  {id:'basics',label:'Основы маркетинга'},
  {id:'research',label:'Исследования'},
  {id:'segmentation',label:'Сегментация и позиционирование'},
  {id:'product',label:'Товарная политика'},
  {id:'price',label:'Ценообразование'},
  {id:'distribution',label:'Сбыт'},
  {id:'communications',label:'Коммуникации'},
  {id:'strategy',label:'Стратегия'}
]"""

# у digital категории содержат лишние поля color/icon — оставляем как есть, exam.js берёт только id/label.

PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300..700&family=Playfair+Display:wght@400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/theme.css">
<link rel="stylesheet" href="assets/exam.css">
</head>
<body>
<div class="app">
  <header class="header">
    <div class="header-inner">
      <a class="logo" href="index.html">
        <svg class="logo-mark" viewBox="0 0 36 36" fill="none" aria-label="ExamPrep">
          <rect width="36" height="36" rx="9" fill="var(--primary)"/>
          <path d="M10 24 L18 10 L26 24" stroke="white" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M13.5 19 H22.5" stroke="white" stroke-width="2.4" stroke-linecap="round"/>
        </svg>
        <div>
          <div class="logo-text">ExamPrep</div>
          <div class="logo-sub">{logo_sub}</div>
        </div>
      </a>
      <nav class="nav">
        <a href="index.html">Главная</a>
        <a href="marketing.html"{mk_active}>Маркетинг</a>
        <a href="digital.html"{dg_active}>Digital</a>
        <a href="topics.html">Темы</a>
      </nav>
      <div class="header-right">
        <button class="theme-toggle" data-theme-toggle aria-label="Переключить тему"></button>
      </div>
    </div>
  </header>

  <main class="main">
    <section class="hero fade-in">
      <div class="hero-badge">⭐ {badge}</div>
      <h1>{h1}</h1>
      <p>{lead}</p>
      <div class="stats-row">{stats}</div>
    </section>

    <div class="tabs fade-in delay-1">
      <button class="tab-btn active" data-action="mode-browse" id="tab-browse">📚 Все карточки</button>
      <button class="tab-btn" data-action="mode-quiz" id="tab-quiz">🎯 Режим теста</button>
      {practical_tab}
    </div>

    <!-- ОБЗОР -->
    <div id="browse-section">
      <div class="toolbar">
        <div class="search-wrap">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
          <input class="search-input" type="text" placeholder="Поиск по вопросам..." id="search-input">
        </div>
        <select class="filter-select" id="category-filter">
          <option value="">Все темы</option>
        </select>
        <span class="count-badge" id="count-badge"></span>
      </div>
      <div class="section-header" id="theory-header">
        <h2>{theory_title}</h2>
        <span class="pill pill-theory" id="theory-count-badge"></span>
      </div>
      <div class="cards-grid" id="theory-grid"></div>
      {practical_browse}
      <div class="empty" id="empty-state" style="display:none">
        <div class="empty-icon">🔍</div>
        <h3>Ничего не найдено</h3>
        <p>Попробуйте изменить запрос или выбрать другую тему</p>
      </div>
    </div>

    <!-- ТЕСТ -->
    <div id="quiz-section" style="display:none">
      <div class="quiz-section" id="quiz-game">
        <div class="quiz-card-wrap">
          <div class="progress-label">
            <span id="quiz-progress-label">Вопрос 1</span>
            <span id="quiz-score-label">✓ 0 · ✗ 0</span>
          </div>
          <div class="progress-bar-wrap"><div class="progress-bar" id="quiz-progress-bar" style="width:0%"></div></div>
          <div class="quiz-card" id="quiz-card">
            <div class="quiz-card-inner">
              <div class="quiz-flipper" id="quiz-flipper">
                <div class="quiz-face front">
                  <div class="quiz-counter" id="quiz-type-label">Вопрос</div>
                  <div class="quiz-q" id="quiz-question">Загрузка...</div>
                  <div class="quiz-hint">💡 Нажмите, чтобы увидеть ответ</div>
                </div>
                <div class="quiz-face back">
                  <div class="quiz-a-label">Ответ</div>
                  <div class="quiz-answer" id="quiz-answer">...</div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="quiz-controls" id="quiz-controls-before">
          <button class="btn btn-ghost" data-action="shuffle">🔀 Перемешать</button>
          <button class="btn btn-ghost" data-action="prev">←</button>
          <button class="btn btn-primary" data-action="flip">Показать ответ</button>
          <button class="btn btn-ghost" data-action="next">→</button>
        </div>
        <div class="quiz-controls" id="quiz-controls-after" style="display:none">
          <button class="btn btn-success" data-action="know">✓ Знаю</button>
          <button class="btn btn-danger" data-action="dont-know">✗ Не знаю</button>
        </div>
      </div>
      <div class="quiz-section" id="quiz-score-section" style="display:none">
        <div class="score-card fade-in">
          <div class="score-emoji" id="score-emoji">🎉</div>
          <div class="score-title" id="score-title">Отлично!</div>
          <div class="score-sub" id="score-sub">Тест завершён</div>
          <div class="score-nums">
            <div class="score-item"><span class="score-item-n knew" id="score-knew">0</span><span class="score-item-l">Знаю</span></div>
            <div class="score-item"><span class="score-item-n unknown" id="score-unknown">0</span><span class="score-item-l">Не знаю</span></div>
            <div class="score-item"><span class="score-item-n" id="score-pct" style="color:var(--primary)">0%</span><span class="score-item-l">Результат</span></div>
          </div>
          <div style="display:flex;gap:var(--space-3);flex-wrap:wrap;justify-content:center">
            <button class="btn btn-primary" data-action="restart">🔁 Начать заново</button>
            <button class="btn btn-ghost" data-action="only-unknown">🎯 Только незнакомые</button>
          </div>
        </div>
      </div>
    </div>
    {practical_section}
  </main>

  <footer class="footer">
    <div class="footer-inner">
      <span>© <span id="year"></span> ExamPrep · Учебный тренажёр</span>
      <span><a href="index.html">Главная</a> · <a href="topics.html">Темы</a></span>
    </div>
  </footer>
</div>

<div class="toast" id="toast"></div>

<script>
window.EXAM_DATA = {{
  categories: {cats},
  theory: {theory},
  practical: {practical}
}};
</script>
<script src="assets/theme.js"></script>
<script src="assets/exam.js"></script>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script>
</body>
</html>
"""

# ---------- Маркетинг ----------
mk_stats = (
  '<div class="stat"><span class="stat-n">74</span><span class="stat-l">Теория</span></div>'
  '<div class="stat"><span class="stat-n">30</span><span class="stat-l">Практика</span></div>'
  '<div class="stat"><span class="stat-n">8</span><span class="stat-l">Тем</span></div>'
)
mk_practical_browse = (
  '<div class="section-header" id="practical-header" style="margin-top:var(--space-12)">'
  '<h2>Практические задания</h2>'
  '<span class="pill pill-practical" id="practical-count-badge"></span></div>'
  '<div class="cards-grid" id="practical-grid"></div>'
)
mk_practical_section = (
  '<div id="practical-section" style="display:none">'
  '<div class="section-header"><h2>Практические задания</h2>'
  '<span class="pill pill-practical">30 заданий</span></div>'
  '<p style="color:var(--text-muted);font-size:var(--text-sm);margin-bottom:var(--space-6)">'
  'Нажмите на карточку, чтобы раскрыть рекомендуемый план ответа.</p>'
  '<div class="cards-grid" id="practical-grid-2"></div></div>'
)
marketing = PAGE.format(
  title="Маркетинг — Экзаменационные карточки · ExamPrep",
  desc="Экзаменационные карточки по маркетингу: 74 теоретических вопроса и 30 практических заданий.",
  logo_sub="Маркетинг · 2 курс",
  mk_active=' class="active"', dg_active="",
  badge="Подготовка к экзамену по маркетингу",
  h1="Экзаменационные карточки по маркетингу",
  lead="Интерактивные карточки с вопросами и практическими заданиями. Нажмите на карточку, чтобы увидеть ответ.",
  stats=mk_stats,
  practical_tab='<button class="tab-btn" data-action="mode-practical" id="tab-practical">💼 Практика</button>',
  theory_title="Теоретические вопросы",
  practical_browse=mk_practical_browse,
  practical_section=mk_practical_section,
  cats=MK_CATS, theory=THEORY, practical=PRACTICAL,
)
(ROOT / "marketing.html").write_text(marketing, encoding="utf-8")

# ---------- Digital ----------
dg_stats = (
  '<div class="stat"><span class="stat-n">80</span><span class="stat-l">Вопросов</span></div>'
  '<div class="stat"><span class="stat-n">8</span><span class="stat-l">Блоков</span></div>'
  '<div class="stat"><span class="stat-n">SEO·SMM·PPC</span><span class="stat-l">+ аналитика и ИИ</span></div>'
)
digital = PAGE.format(
  title="Digital-маркетинг — Экзаменационные карточки · ExamPrep",
  desc="Экзаменационные карточки по digital-маркетингу: 80 вопросов по SEO, рекламе, аналитике, контенту и ИИ.",
  logo_sub="Digital-маркетинг · 2 курс",
  mk_active="", dg_active=' class="active"',
  badge="Подготовка к экзамену по digital",
  h1="Экзаменационные карточки по Digital-маркетингу",
  lead="80 вопросов по 8 тематическим блокам: SEO/SEM, реклама, контент, аналитика, управление и ИИ. Нажмите на карточку, чтобы увидеть ответ.",
  stats=dg_stats,
  practical_tab="",
  theory_title="Вопросы к экзамену",
  practical_browse="",
  practical_section="",
  cats=CATEGORIES, theory=CARDS, practical="[]",
)
(ROOT / "digital.html").write_text(digital, encoding="utf-8")

print("OK: marketing.html", len(marketing), "bytes; digital.html", len(digital), "bytes")
print("THEORY items:", THEORY.count("{id:"), "PRACTICAL:", PRACTICAL.count("{id:"), "CARDS:", CARDS.count("{id:"))
