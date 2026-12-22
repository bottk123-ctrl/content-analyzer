"""Единая визуальная тема дашборда: палитры, CSS, переключатель, компоненты.

Бренд-палитра: бумажный фон ``paper``, белые панели-«листы», чернильный текст
``ink`` и кобальтовый акцент. Типографика: Unbounded — заголовки и крупные
цифры KPI, Golos Text — основной текст, JetBrains Mono — технические подписи.

Streamlit задаёт тему только при старте через config.toml, поэтому смену
темы на лету делаем переопределением CSS-переменных Streamlit и собственных
переменных ``--ca-*`` для кастомных компонентов (hero, карточки KPI).
"""

from __future__ import annotations

from html import escape

import streamlit as st

LIGHT = {
    "bg": "#F2F3EE",
    "sidebar_bg": "#F2F3EE",
    "card": "#FFFFFF",
    "panel": "#F2F3EE",
    "text": "#101B2D",
    "muted": "#4C5872",
    "primary": "#1E3FFF",
    "primary_hover": "#1733D9",
    "accent": "#1E3FFF",
    "primary_soft": "#E6E9FF",
    "border": "#D5DAE2",
    "border_strong": "#B9C2D2",
    "grid": "rgba(16, 27, 45, 0.08)",
    "plotly_template": "plotly_white",
    "positive": "#0B6B3D",
    "negative": "#B42318",
    "positive_bg": "#E3F1E8",
    "negative_bg": "#FBE8E6",
    "flat_bg": "#EDEFE9",
    "toggle_bg": "#FFFFFF",
    "toggle_sel_bg": "#101B2D",
    "toggle_sel_fg": "#F2F3EE",
    "code_bg": "#E6E9FF",
    "code_fg": "#101B2D",
    "hover_bg": "#101B2D",
    "hover_fg": "#F2F3EE",
    "hover_border": "#101B2D",
    "bar_base": "#FFFFFF",
    "area_alpha": 0.18,
    "on_primary": "#FFFFFF",
}

DARK = {
    "bg": "#0B1424",
    "sidebar_bg": "#101B2D",
    "card": "#16233A",
    "panel": "#101B2D",
    "text": "#F2F3EE",
    "muted": "#B9C4D8",
    "primary": "#1E3FFF",
    "primary_hover": "#1733D9",
    "accent": "#96A8FF",
    "primary_soft": "rgba(150, 168, 255, 0.14)",
    "border": "#24344F",
    "border_strong": "#3A4F73",
    "grid": "rgba(242, 243, 238, 0.08)",
    "plotly_template": "plotly_dark",
    "positive": "#6FE39A",
    "negative": "#FF9A91",
    "positive_bg": "rgba(111, 227, 154, 0.14)",
    "negative_bg": "rgba(255, 154, 145, 0.14)",
    "flat_bg": "rgba(185, 196, 216, 0.12)",
    "toggle_bg": "#16233A",
    "toggle_sel_bg": "#F2F3EE",
    "toggle_sel_fg": "#101B2D",
    "code_bg": "#1D2C47",
    "code_fg": "#F2F3EE",
    "hover_bg": "#16233A",
    "hover_fg": "#F2F3EE",
    "hover_border": "#3A4F73",
    "bar_base": "#16233A",
    "area_alpha": 0.30,
    "on_primary": "#FFFFFF",
}

PALETTES = {"light": LIGHT, "dark": DARK}

_THEME_KEY = "theme"
_CHOICE_KEY = "theme_choice"
_LIGHT_LABEL = "Светлая"
_DARK_LABEL = "Тёмная"


def get_palette(theme: str) -> dict:
    """Палитра по имени темы (неизвестная -> светлая)."""
    return PALETTES.get(theme, LIGHT)


def current_theme() -> str:
    """Текущая тема из session_state (по умолчанию светлая)."""
    return st.session_state.get(_THEME_KEY, "light")


def render_theme_toggle() -> str:
    """Переключатель темы для сайдбара. Возвращает выбранную тему."""
    st.session_state.setdefault(_THEME_KEY, "light")
    labels = [_LIGHT_LABEL, _DARK_LABEL]
    st.session_state.setdefault(
        _CHOICE_KEY, labels[1] if current_theme() == "dark" else labels[0]
    )

    choice = st.segmented_control(
        "Тема оформления", labels, key=_CHOICE_KEY, label_visibility="collapsed"
    )
    theme = "dark" if choice == _DARK_LABEL else "light"
    st.session_state[_THEME_KEY] = theme
    return theme


def inject_css(theme: str) -> None:
    """Внедряем CSS-переменные и стили компонентов под выбранную тему."""
    p = get_palette(theme)
    scheme = "dark" if theme == "dark" else "light"

    # Таблица данных рисуется на canvas с темой из config.toml (светлой),
    # поэтому в тёмной теме инвертируем её и смешиваем с фоном панели:
    # ячейки становятся тёмными, текст — светлым, как остальная панель.
    dark_rules = ""
    if theme == "dark":
        dark_rules = f"""
        [data-testid="stDataFrameResizable"] {{
            background: {p['card']} !important;
        }}
        .stDataFrameGlideDataEditor {{
            filter: invert(1) !important;
            mix-blend-mode: screen !important;
            background: transparent !important;
        }}
        """

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&family=Unbounded:wght@500;600;700&display=swap');

        :root, .stApp {{
            --ca-bg: {p['bg']};
            --ca-sidebar-bg: {p['sidebar_bg']};
            --ca-card: {p['card']};
            --ca-panel: {p['panel']};
            --ca-text: {p['text']};
            --ca-muted: {p['muted']};
            --ca-primary: {p['primary']};
            --ca-primary-hover: {p['primary_hover']};
            --ca-accent: {p['accent']};
            --ca-primary-soft: {p['primary_soft']};
            --ca-border: {p['border']};
            --ca-border-strong: {p['border_strong']};
            --ca-grid: {p['grid']};
            --ca-positive: {p['positive']};
            --ca-negative: {p['negative']};
            --ca-positive-bg: {p['positive_bg']};
            --ca-negative-bg: {p['negative_bg']};
            --ca-flat-bg: {p['flat_bg']};
            --ca-toggle-bg: {p['toggle_bg']};
            --ca-toggle-sel-bg: {p['toggle_sel_bg']};
            --ca-toggle-sel-fg: {p['toggle_sel_fg']};
            --ca-code-bg: {p['code_bg']};
            --ca-code-fg: {p['code_fg']};
            --ca-radius: 18px;
            --ca-radius-sm: 12px;
            --ca-font-display: 'Unbounded', 'Golos Text', system-ui, sans-serif;
            --ca-font-body: 'Golos Text', system-ui, -apple-system, 'Segoe UI', sans-serif;
            --ca-font-mono: 'JetBrains Mono', ui-monospace, Consolas, monospace;

            --background-color: {p['bg']};
            --secondary-background-color: {p['card']};
            --text-color: {p['text']};
            --primary-color: {p['accent']};
            --link-color: {p['accent']};
            --border-color: {p['border']};
            --sidebar-background-color: {p['sidebar_bg']};
            color-scheme: {scheme};
        }}

        html, body {{ background: var(--ca-bg); }}
        .stApp, [data-testid="stAppViewContainer"] {{
            background: var(--ca-bg);
            color: var(--ca-text);
            font-family: var(--ca-font-body);
            -webkit-font-smoothing: antialiased;
        }}
        .stApp p, .stApp li, .stApp label {{ font-family: var(--ca-font-body); }}
        .stApp a {{ color: var(--ca-accent); }}
        .stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p {{
            font-family: var(--ca-font-mono);
            font-size: 0.72rem;
            font-weight: 500;
            color: var(--ca-muted);
        }}
        .stApp code {{
            font-family: var(--ca-font-mono) !important;
            font-size: 0.8em;
            background: var(--ca-code-bg) !important;
            color: var(--ca-code-fg) !important;
            border-radius: 5px;
            padding: 1px 6px;
        }}

        /* Контейнер с <style> не должен занимать место в потоке */
        .stElementContainer:has(style) {{ display: none !important; }}
        /* Streamlit вешает отрицательный отступ снизу на markdown-контейнеры;
           для собственных блоков он ломает ритм — обнуляем. */
        [data-testid="stMarkdownContainer"]:has(> [class^="ca-"]),
        [data-testid="stMarkdownContainer"]:has(> hr) {{
            margin-bottom: 0 !important;
        }}

        /* Иконки Material Symbols: не даём общему шрифту их перебить */
        [data-testid="stIconMaterial"],
        .material-symbols-rounded,
        .material-symbols-outlined,
        .material-icons {{
            font-family: 'Material Symbols Rounded', 'Material Symbols Outlined',
                'Material Icons' !important;
        }}

        /* Доступный фокус */
        .stApp button:focus-visible,
        .stApp [role="tab"]:focus-visible,
        .stApp [role="radio"]:focus-visible,
        .stApp summary:focus-visible,
        .stApp a:focus-visible {{
            outline: 2px solid var(--ca-accent) !important;
            outline-offset: 2px;
        }}

        /* Верхняя служебная панель: без Deploy и меню */
        header[data-testid="stHeader"] {{ background: transparent; }}
        [data-testid="stToolbar"] {{ background: transparent; }}
        [data-testid="stAppDeployButton"],
        [data-testid="stToolbarActions"],
        #MainMenu,
        [data-testid="stDecoration"],
        footer {{ display: none !important; }}

        /* Основная колонка */
        [data-testid="stMainBlockContainer"] {{
            padding: 2.2rem 2.6rem 2.4rem !important;
            max-width: 1340px;
        }}

        /* Боковая панель */
        [data-testid="stSidebar"] {{
            background: var(--ca-sidebar-bg) !important;
            border-right: 1px solid var(--ca-border);
        }}
        [data-testid="stSidebar"] > div,
        [data-testid="stSidebarContent"] {{
            background: var(--ca-sidebar-bg) !important;
            color: var(--ca-text);
        }}
        [data-testid="stSidebarHeader"] {{
            height: 48px;
            margin-bottom: 4px;
            padding-top: 8px;
        }}
        [data-testid="stSidebarCollapseButton"] button {{
            color: var(--ca-muted) !important;
        }}
        [data-testid="stSidebarCollapseButton"] button:hover {{
            background: var(--ca-primary-soft) !important;
            color: var(--ca-accent) !important;
        }}
        [data-testid="stSidebarCollapseButton"] span {{ color: inherit !important; }}
        [data-testid="stSidebarUserContent"] {{
            padding: 0.2rem 0 1.6rem !important;
        }}
        [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{ gap: 12px; }}
        [data-testid="stSidebar"] hr {{
            margin: 0.5rem 0;
            border: none;
            border-top: 1px solid var(--ca-border);
        }}
        [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
            font-family: var(--ca-font-mono);
            font-size: 0.7rem;
            font-weight: 600;
            color: var(--ca-muted);
            margin: 0 0 2px;
        }}
        [data-testid="stSidebar"] [data-testid="stImage"] img {{
            border-radius: 12px;
            border: 1px solid var(--ca-border);
        }}

        /* Бренд в сайдбаре */
        .ca-brand {{ padding-top: 2px; }}
        .ca-brand-name {{
            font-family: var(--ca-font-display);
            font-weight: 700;
            font-size: 1.1rem;
            line-height: 1.15;
            letter-spacing: -0.025em;
            color: var(--ca-text);
        }}
        .ca-brand-name span {{ color: var(--ca-accent); }}
        .ca-brand-sub {{
            margin-top: 5px;
            font-family: var(--ca-font-mono);
            font-size: 0.67rem;
            font-weight: 500;
            color: var(--ca-muted);
        }}

        /* Заголовок секции в сайдбаре */
        .ca-side-label {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-family: var(--ca-font-mono);
            font-size: 0.69rem;
            font-weight: 600;
            line-height: 1;
            color: var(--ca-muted);
            margin: 2px 0 0;
        }}
        .ca-side-label::before {{
            content: "";
            width: 6px;
            height: 6px;
            border-radius: 1px;
            background: var(--ca-accent);
            flex: none;
        }}

        /* Переключатель темы: сегмент-контрол (stButtonGroup) */
        .st-key-theme_choice,
        .st-key-theme_choice [data-testid="stButtonGroup"] {{ width: 100%; }}
        [data-testid="stButtonGroup"] [role="radiogroup"] {{
            display: flex;
            width: 100% !important;
            max-width: none !important;
            box-sizing: border-box;
            background: var(--ca-toggle-bg);
            border: 1px solid var(--ca-border);
            border-radius: 11px;
            padding: 3px;
            gap: 3px;
        }}
        [data-testid="stButtonGroup"] [role="radiogroup"] button {{
            flex: 1 1 0;
            justify-content: center;
            min-height: 30px;
            padding: 4px 8px !important;
            border: none !important;
            border-radius: 8px !important;
            background: transparent !important;
            color: var(--ca-muted) !important;
            font-family: var(--ca-font-body);
            transition: background-color .15s ease, color .15s ease;
        }}
        [data-testid="stButtonGroup"] [role="radiogroup"] button p {{
            font-size: 0.84rem;
            font-weight: 600;
            color: inherit !important;
        }}
        [data-testid="stButtonGroup"] [role="radiogroup"] button:hover {{
            color: var(--ca-text) !important;
        }}
        [data-testid="stButtonGroup"] [role="radiogroup"] button[aria-checked="true"] {{
            background: var(--ca-toggle-sel-bg) !important;
            color: var(--ca-toggle-sel-fg) !important;
        }}

        /* Радио «Источник данных»: список строк-карточек */
        [data-testid="stRadioGroup"] {{ gap: 6px; width: 100%; }}
        [data-testid="stRadioGroup"] > div {{
            border: 1px solid var(--ca-border);
            border-radius: 10px;
            background: var(--ca-card);
            transition: border-color .15s ease, background-color .15s ease;
        }}
        [data-testid="stRadioGroup"] > div:hover {{ border-color: var(--ca-border-strong); }}
        [data-testid="stRadioGroup"] > div[data-selected="true"] {{
            border-color: var(--ca-accent);
            background: var(--ca-primary-soft);
        }}
        [data-testid="stRadioOption"] {{
            width: 100%;
            padding: 8px 10px;
            align-items: center;
            cursor: pointer;
        }}
        /* Маркер радио: перекрашиваем под тему (у Streamlit он светлый) */
        [data-testid="stRadioOption"] > div > div:first-child {{
            display: inline-flex !important;
            align-items: center;
            justify-content: center;
            width: 16px !important;
            height: 16px !important;
            box-sizing: border-box;
            border: 1.5px solid var(--ca-border-strong) !important;
            border-radius: 50%;
            background: transparent !important;
        }}
        [data-testid="stRadioOption"] > div > div:first-child > div {{
            width: 8px !important;
            height: 8px !important;
            border-radius: 50%;
            background: transparent !important;
        }}
        [data-testid="stRadioGroup"] > div[data-selected="true"] [data-testid="stRadioOption"] > div > div:first-child {{
            border-color: var(--ca-accent) !important;
        }}
        [data-testid="stRadioGroup"] > div[data-selected="true"] [data-testid="stRadioOption"] > div > div:first-child > div {{
            background: var(--ca-accent) !important;
        }}
        [data-testid="stRadioOption"] p {{
            font-size: 0.9rem;
            font-weight: 500;
            color: var(--ca-text) !important;
        }}
        [data-testid="stRadioGroup"] > div[data-selected="true"] p {{ font-weight: 600; }}

        /* Кнопки */
        .stButton > button, .stDownloadButton > button {{
            min-height: 40px;
            border-radius: 11px !important;
            border: 1px solid var(--ca-border-strong) !important;
            background: var(--ca-card) !important;
            color: var(--ca-text) !important;
            font-family: var(--ca-font-body);
            font-weight: 600;
            transition: border-color .15s ease, color .15s ease, background-color .15s ease;
        }}
        .stButton > button p, .stDownloadButton > button p {{
            font-size: 0.9rem;
            font-weight: 600;
            color: inherit !important;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            border-color: var(--ca-accent) !important;
            color: var(--ca-accent) !important;
            background: var(--ca-card) !important;
        }}
        .st-key-ca-login button, .st-key-ca-load-youtube button {{
            background: var(--ca-primary) !important;
            border-color: var(--ca-primary) !important;
            color: {p['on_primary']} !important;
        }}
        .st-key-ca-login button p, .st-key-ca-load-youtube button p {{
            color: {p['on_primary']} !important;
        }}
        .st-key-ca-login button:hover, .st-key-ca-load-youtube button:hover {{
            background: var(--ca-primary-hover) !important;
            border-color: var(--ca-primary-hover) !important;
            color: {p['on_primary']} !important;
        }}
        .st-key-ca-login button:hover p, .st-key-ca-load-youtube button:hover p {{
            color: {p['on_primary']} !important;
        }}

        /* Загрузка CSV */
        [data-testid="stFileUploaderDropzone"] {{
            background: var(--ca-card) !important;
            border: 1.5px dashed var(--ca-border-strong) !important;
            border-radius: var(--ca-radius-sm) !important;
            padding: 12px !important;
            transition: border-color .15s ease;
        }}
        [data-testid="stFileUploaderDropzone"]:hover {{ border-color: var(--ca-accent) !important; }}
        [data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] {{
            background: var(--ca-primary) !important;
            border: 1px solid var(--ca-primary) !important;
            border-radius: 9px !important;
            color: {p['on_primary']} !important;
            min-height: 32px;
            padding: 4px 12px !important;
        }}
        [data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] p,
        [data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] span {{
            color: {p['on_primary']} !important;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        [data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"]:hover {{
            background: var(--ca-primary-hover) !important;
            border-color: var(--ca-primary-hover) !important;
        }}
        [data-testid="stFileUploaderDropzone"] button[aria-label="Add files"] {{
            background: transparent !important;
            border: 1px solid var(--ca-border) !important;
            color: var(--ca-accent) !important;
        }}
        [data-testid="stFileUploaderDropzone"] button[aria-label="Add files"] span {{
            color: var(--ca-accent) !important;
        }}
        [data-testid="stFileUploaderDropzone"] button[aria-label="Add files"]:hover {{
            background: var(--ca-primary-soft) !important;
            border-color: var(--ca-accent) !important;
        }}
        [data-testid="stFileUploaderDropzoneInstructions"] * {{
            color: var(--ca-muted) !important;
            font-family: var(--ca-font-mono);
            font-size: 0.66rem;
        }}
        [data-testid="stFileChip"] {{
            background: var(--ca-card) !important;
            border: 1px solid var(--ca-border) !important;
            border-radius: 10px !important;
            color: var(--ca-text) !important;
        }}
        [data-testid="stFileChipName"] {{
            font-family: var(--ca-font-mono);
            font-size: 0.76rem;
            font-weight: 600;
            color: var(--ca-text) !important;
        }}
        [data-testid="stFileChip"] > div:nth-child(2) > div:nth-child(2) {{
            font-family: var(--ca-font-mono);
            font-size: 0.64rem;
            color: var(--ca-muted) !important;
        }}
        [data-testid="stFileChipDeleteBtn"] button {{
            background: transparent !important;
            border: none !important;
            color: var(--ca-muted) !important;
            min-height: 24px;
            padding: 2px 4px !important;
        }}
        [data-testid="stFileChipDeleteBtn"] button:hover {{
            background: var(--ca-negative-bg) !important;
            color: var(--ca-negative) !important;
        }}

        /* Уведомления */
        [data-testid="stAlert"] {{
            border-radius: var(--ca-radius-sm) !important;
            border: 1px solid var(--ca-border) !important;
            background: var(--ca-card) !important;
            color: var(--ca-text) !important;
        }}
        [data-testid="stAlert"] * {{ color: var(--ca-text) !important; }}
        [data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {{
            border-color: var(--ca-negative) !important;
        }}
        [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {{
            border-left: 3px solid var(--ca-accent) !important;
        }}

        /* Шапка страницы: спокойная типографика на бумаге */
        .ca-hero {{
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 24px;
            margin: 0;
            padding: 20px 0 20px;
            border-top: 2px solid var(--ca-text);
            border-bottom: 1px solid var(--ca-border);
            background: transparent;
        }}
        .ca-hero-copy {{ min-width: 0; }}
        .ca-hero [data-testid="stHeading"] {{ margin: 0 !important; padding: 0 !important; }}
        .ca-hero h1 {{
            margin: 0 !important;
            padding: 0 !important;
            font-family: var(--ca-font-display) !important;
            font-weight: 600 !important;
            font-size: clamp(1.65rem, 2.8vw, 2.3rem) !important;
            line-height: 1.12 !important;
            letter-spacing: -0.03em !important;
            color: var(--ca-text) !important;
        }}
        .ca-hero h1::after {{ content: "."; color: var(--ca-accent); }}
        .ca-hero h1 span[data-heading-text] {{ font-family: inherit !important; }}
        .ca-hero [data-testid="stHeaderActionElements"] {{ display: none !important; }}
        .ca-hero p {{
            margin: 10px 0 0;
            max-width: 62ch;
            font-family: var(--ca-font-body);
            font-size: 1rem;
            line-height: 1.5;
            color: var(--ca-muted);
        }}
        .ca-hero-badge {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 7px 12px;
            border: 1px solid var(--ca-border-strong);
            border-radius: 10px;
            background: var(--ca-card);
            font-family: var(--ca-font-mono);
            font-size: 0.72rem;
            font-weight: 600;
            color: var(--ca-text);
            white-space: nowrap;
        }}
        .ca-hero-badge .ca-hero-badge-k {{ color: var(--ca-muted); font-weight: 500; }}
        .ca-hero-badge .ca-hero-badge-v {{ max-width: 32ch; overflow: hidden; text-overflow: ellipsis; }}

        /* KPI-карточки */
        .ca-kpi {{
            display: flex;
            flex-direction: column;
            height: 100%;
            background: var(--ca-card);
            border: 1px solid var(--ca-border);
            border-radius: var(--ca-radius);
            padding: 16px 20px 14px;
            transition: border-color .15s ease;
        }}
        .ca-kpi:hover {{ border-color: var(--ca-border-strong); }}
        .ca-kpi-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
        }}
        .ca-kpi-label {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.85rem;
            font-weight: 500;
            line-height: 1.2;
            color: var(--ca-muted);
        }}
        .ca-kpi-label::before {{
            content: "";
            width: 6px;
            height: 6px;
            border-radius: 1px;
            background: var(--ca-accent);
            flex: none;
        }}
        .ca-kpi-delta {{
            padding: 4px 7px;
            border-radius: 7px;
            font-family: var(--ca-font-mono);
            font-size: 0.68rem;
            font-weight: 600;
            line-height: 1;
            white-space: nowrap;
            font-variant-numeric: tabular-nums;
        }}
        .ca-kpi-delta.up {{ color: var(--ca-positive); background: var(--ca-positive-bg); }}
        .ca-kpi-delta.down {{ color: var(--ca-negative); background: var(--ca-negative-bg); }}
        .ca-kpi-delta.flat {{ color: var(--ca-muted); background: var(--ca-flat-bg); }}
        .ca-kpi-value {{
            margin-top: 16px;
            font-family: var(--ca-font-display);
            font-size: clamp(1.7rem, 2.3vw, 2.25rem);
            font-weight: 600;
            line-height: 1.04;
            letter-spacing: -0.035em;
            color: var(--ca-text);
            font-variant-numeric: tabular-nums;
        }}
        .ca-kpi-note {{
            margin-top: auto;
            padding-top: 12px;
            font-family: var(--ca-font-mono);
            font-size: 0.64rem;
            font-weight: 500;
            color: var(--ca-muted);
        }}

        /* Вкладки */
        [data-testid="stTabs"] [role="tablist"] {{
            gap: 26px;
            border-bottom: 1px solid var(--ca-border);
            padding: 0;
        }}
        [data-testid="stTab"] {{
            padding: 2px 0 11px;
            border-radius: 0;
            background: transparent !important;
            color: var(--ca-muted);
        }}
        [data-testid="stTab"] p {{
            margin: 0;
            font-size: 0.96rem;
            font-weight: 600;
            color: inherit !important;
        }}
        [data-testid="stTab"]:hover {{ color: var(--ca-text); }}
        [data-testid="stTab"][aria-selected="true"] {{ color: var(--ca-text); }}
        .react-aria-SelectionIndicator {{
            background: var(--ca-accent) !important;
            height: 2px !important;
            border-radius: 2px !important;
        }}
        [data-testid="stTabPanel"] {{ padding-top: 4px; }}

        /* Карточки-контейнеры (st.container(border=True, key="ca-card-...")) */
        [class*="st-key-ca-card"] {{
            background: var(--ca-card);
            border: 1px solid var(--ca-border) !important;
            border-radius: var(--ca-radius) !important;
            padding: 16px 20px 10px !important;
            transition: border-color .15s ease;
        }}
        [class*="st-key-ca-card"]:hover {{
            border-color: var(--ca-border-strong) !important;
        }}

        /* Заголовок секции внутри карточки */
        .ca-section-title {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            margin: 2px 0 4px;
        }}
        .ca-section-name {{
            padding-left: 11px;
            border-left: 3px solid var(--ca-accent);
            font-family: var(--ca-font-body);
            font-size: 1.02rem;
            font-weight: 700;
            line-height: 1.25;
            letter-spacing: -0.01em;
            color: var(--ca-text);
        }}
        .ca-section-meta {{
            font-family: var(--ca-font-mono);
            font-size: 0.68rem;
            font-weight: 500;
            color: var(--ca-muted);
            white-space: nowrap;
        }}

        /* Графики Plotly */
        [data-testid="stPlotlyChart"] {{ border-radius: 10px; overflow: hidden; }}
        [data-testid="stPlotlyChart"] .modebar {{ display: none !important; }}

        /* Таблица данных */
        [data-testid="stDataFrameResizable"] {{
            border: 1px solid var(--ca-border) !important;
            border-radius: 12px !important;
            overflow: hidden;
        }}
        .stDataFrameGlideDataEditor {{
            --gdg-accent-color: {p['primary']} !important;
            --gdg-accent-fg: #FFFFFF !important;
            --gdg-accent-light: {p['primary_soft']} !important;
            --gdg-text-dark: {p['text']} !important;
            --gdg-text-medium: {p['muted']} !important;
            --gdg-text-light: {p['muted']} !important;
            --gdg-text-bubble: {p['text']} !important;
            --gdg-bg-cell: {p['card']} !important;
            --gdg-bg-cell-medium: {p['card']} !important;
            --gdg-bg-header: {p['panel']} !important;
            --gdg-bg-header-has-focus: {p['panel']} !important;
            --gdg-bg-header-hovered: {p['panel']} !important;
            --gdg-bg-group-header: {p['panel']} !important;
            --gdg-bg-group-header-hovered: {p['panel']} !important;
            --gdg-bg-bubble: {p['panel']} !important;
            --gdg-bg-bubble-selected: {p['card']} !important;
            --gdg-bg-search-result: {p['primary_soft']} !important;
            --gdg-border-color: {p['border']} !important;
            --gdg-horizontal-border-color: {p['border']} !important;
            --gdg-drilldown-border: {p['border']} !important;
            --gdg-link-color: {p['accent']} !important;
            --gdg-text-header: {p['muted']} !important;
            --gdg-text-group-header: {p['muted']} !important;
            --gdg-text-header-selected: #FFFFFF !important;
            --gdg-bg-icon-header: {p['muted']} !important;
            --gdg-fg-icon-header: {p['card']} !important;
            --gdg-font-family: var(--ca-font-body) !important;
        }}
        [data-testid="stElementToolbar"] {{
            background: var(--ca-card) !important;
            border: 1px solid var(--ca-border) !important;
            border-radius: 9px !important;
        }}
        [data-testid="stElementToolbar"] button {{ color: var(--ca-muted) !important; }}
        [data-testid="stElementToolbar"] button:hover {{ color: var(--ca-accent) !important; }}

        /* Пустое состояние */
        .ca-empty {{
            margin: 0;
            padding: 30px 32px 30px;
            background: var(--ca-card);
            border: 1px solid var(--ca-border);
            border-left: 3px solid var(--ca-accent);
            border-radius: var(--ca-radius);
        }}
        .ca-empty-kicker {{
            margin-bottom: 10px;
            font-family: var(--ca-font-mono);
            font-size: 0.7rem;
            font-weight: 600;
            color: var(--ca-accent);
        }}
        .ca-empty h3 {{
            margin: 0 0 8px;
            font-family: var(--ca-font-display);
            font-size: 1.35rem;
            font-weight: 600;
            line-height: 1.2;
            letter-spacing: -0.02em;
            color: var(--ca-text);
        }}
        .ca-empty p {{
            margin: 0;
            max-width: 54ch;
            font-family: var(--ca-font-body);
            font-size: 0.97rem;
            line-height: 1.55;
            color: var(--ca-muted);
        }}

        /* Раскрывающийся блок с колонками CSV */
        [data-testid="stExpander"] {{
            margin: 0;
            background: var(--ca-card) !important;
            border: 1px solid var(--ca-border) !important;
            border-radius: var(--ca-radius-sm) !important;
            overflow: hidden;
        }}
        [data-testid="stExpander"] details {{ border: none !important; }}
        [data-testid="stExpander"] summary {{
            padding: 12px 14px;
            color: var(--ca-text);
        }}
        [data-testid="stExpander"] summary p {{
            margin: 0;
            font-size: 0.92rem;
            font-weight: 600;
            color: var(--ca-text);
        }}
        [data-testid="stExpander"] summary:hover p {{ color: var(--ca-accent); }}
        [data-testid="stExpander"] [data-testid="stExpanderDetails"] {{
            padding: 12px 16px 14px !important;
            border-top: 1px solid var(--ca-border) !important;
        }}
        [data-testid="stExpander"] li {{
            font-size: 0.92rem;
            line-height: 1.55;
            color: var(--ca-text);
        }}

        /* Футер */
        .ca-footer {{
            display: flex;
            align-items: baseline;
            justify-content: space-between;
            gap: 16px;
            margin-top: 26px;
            padding-top: 14px;
            border-top: 1px solid var(--ca-border);
            color: var(--ca-muted);
            font-family: var(--ca-font-mono);
            font-size: 0.68rem;
            font-weight: 500;
            line-height: 1.5;
        }}
        .ca-footer-brand {{
            font-family: var(--ca-font-display);
            font-weight: 600;
            font-size: 0.8rem;
            letter-spacing: -0.02em;
            color: var(--ca-text);
        }}
        .ca-footer-brand span {{ color: var(--ca-accent); }}

        @media (max-width: 800px) {{
            [data-testid="stMainBlockContainer"] {{
                padding: 1.4rem 1rem 1.8rem !important;
            }}
            .ca-hero {{ flex-direction: column; align-items: flex-start; gap: 14px; }}
            .ca-footer {{ flex-direction: column; gap: 6px; }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            .stApp *, .stApp *::before, .stApp *::after {{
                transition: none !important;
                animation: none !important;
            }}
        }}
        {dark_rules}
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_brand() -> None:
    """Бренд-блок в верхней части сайдбара."""
    st.markdown(
        '<div class="ca-brand">'
        '<div class="ca-brand-name">content-analyzer<span>.</span></div>'
        '<div class="ca-brand-sub">аналитика YouTube и CSV</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def sidebar_label(text: str) -> None:
    """Короткий моно-заголовок секции сайдбара."""
    st.markdown(
        f'<div class="ca-side-label">{escape(text)}</div>',
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str, badge: str | None = None) -> None:
    """Типографическая шапка страницы (без градиентной плашки)."""
    badge_html = (
        '<div class="ca-hero-badge">'
        '<span class="ca-hero-badge-k">канал</span>'
        f'<span class="ca-hero-badge-v">{escape(badge)}</span></div>'
        if badge
        else ""
    )
    st.markdown(
        f'<div class="ca-hero"><div class="ca-hero-copy">'
        f"<h1>{escape(title)}</h1>"
        f"<p>{escape(subtitle)}</p></div>{badge_html}</div>",
        unsafe_allow_html=True,
    )


def kpi_card(
    value: str,
    label: str,
    delta: float | None = None,
    note: str | None = None,
) -> None:
    """Карточка ключевого показателя с опциональным бейджем тренда.

    ``delta`` — изменение в процентах; None скрывает бейдж.
    ``note`` — техническая подпись внизу карточки (показывается при delta).
    """
    delta_html = ""
    if delta is not None:
        if delta > 0.05:
            cls, arrow, sign = "up", "▲", "+"
        elif delta < -0.05:
            cls, arrow, sign = "down", "▼", "−"
        else:
            cls, arrow, sign = "flat", "■", ""
        delta_html = (
            f'<div class="ca-kpi-delta {cls}">{arrow} {sign}{abs(delta):.1f}%</div>'
        )
    note_html = (
        f'<div class="ca-kpi-note">{escape(note)}</div>'
        if note and delta is not None
        else ""
    )
    st.markdown(
        f'<div class="ca-kpi"><div class="ca-kpi-top">'
        f'<div class="ca-kpi-label">{escape(label)}</div>{delta_html}</div>'
        f'<div class="ca-kpi-value">{escape(value)}</div>'
        f"{note_html}</div>",
        unsafe_allow_html=True,
    )


def section_title(text: str, meta: str | None = None) -> None:
    """Заголовок секции внутри карточки с необязательной моно-меткой справа."""
    meta_html = (
        f'<span class="ca-section-meta">{escape(meta)}</span>' if meta else ""
    )
    st.markdown(
        f'<div class="ca-section-title">'
        f'<span class="ca-section-name">{escape(text)}</span>'
        f"{meta_html}</div>",
        unsafe_allow_html=True,
    )


def empty_state(title: str, hint: str, marker: str = "нет данных") -> None:
    """Стилизованный блок пустого состояния."""
    st.markdown(
        f'<div class="ca-empty"><div class="ca-empty-kicker">{escape(marker)}</div>'
        f"<h3>{escape(title)}</h3><p>{escape(hint)}</p></div>",
        unsafe_allow_html=True,
    )


def footer(text: str) -> None:
    """Футер: бренд слева, техническая подпись справа."""
    st.markdown(
        '<div class="ca-footer">'
        '<span class="ca-footer-brand">content-analyzer<span>.</span></span>'
        f"<span>{escape(text)}</span></div>",
        unsafe_allow_html=True,
    )
