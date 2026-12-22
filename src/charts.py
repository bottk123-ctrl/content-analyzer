"""Построение графиков Plotly. Функции чистые: DataFrame (+тема) -> Figure."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.theme import get_palette

_FONT_BODY = "Golos Text, sans-serif"
_FONT_MONO = "JetBrains Mono, monospace"
_MAX_LABEL = 28


def _rgba(hex_color: str, alpha: float) -> str:
    """#RRGGBB -> rgba(r,g,b,alpha)."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def _mix(color_a: str, color_b: str, t: float) -> str:
    """Линейная интерполяция двух hex-цветов: t=0 -> a, t=1 -> b."""
    a = color_a.lstrip("#")
    b = color_b.lstrip("#")
    ar, ag, ab = (int(a[i : i + 2], 16) for i in (0, 2, 4))
    br, bg_, bb = (int(b[i : i + 2], 16) for i in (0, 2, 4))
    r = round(ar + (br - ar) * t)
    g = round(ag + (bg_ - ag) * t)
    bl = round(ab + (bb - ab) * t)
    return f"#{r:02x}{g:02x}{bl:02x}"


def _truncate(text: str) -> str:
    """Обрезаем длинные названия, чтобы не ломать разметку графика."""
    text = str(text)
    return text if len(text) <= _MAX_LABEL else text[: _MAX_LABEL - 1] + "…"


def _fmt(value: float) -> str:
    """Число с пробелом как разделителем тысяч."""
    return f"{int(value):,}".replace(",", " ")


def _tick_font(palette: dict) -> dict:
    """Шрифт подписей осей: моно, как технические пометки."""
    return dict(family=_FONT_MONO, size=11, color=palette["muted"])


def _base_layout(palette: dict) -> dict:
    """Общие настройки оформления для обоих графиков (без заголовка)."""
    return dict(
        template=palette["plotly_template"],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=_FONT_BODY, color=palette["text"], size=13),
        margin=dict(l=10, r=10, t=16, b=10),
        hoverlabel=dict(
            bgcolor=palette["hover_bg"],
            bordercolor=palette["hover_border"],
            font=dict(family=_FONT_BODY, color=palette["hover_fg"], size=13),
        ),
        showlegend=False,
        colorway=[palette["accent"]],
    )


def views_line_chart(views_df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Линейный график просмотров по датам с мягкой заливкой.

    Дополнительно: пунктирная линия среднего и аннотация пикового значения.
    """
    p = get_palette(theme)
    accent = p["accent"]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=views_df["Дата"],
            y=views_df["Просмотры"],
            mode="lines+markers",
            line=dict(color=accent, width=2.6, shape="linear"),
            marker=dict(
                size=7, color=accent, line=dict(width=2, color=p["card"])
            ),
            fill="tozeroy",
            fillgradient=dict(
                type="vertical",
                colorscale=[
                    [0, _rgba(accent, 0.0)],
                    [1, _rgba(accent, p["area_alpha"])],
                ],
            ),
            name="Просмотры",
            hovertemplate="Просмотры: <b>%{y:,}</b><extra></extra>",
        )
    )

    y_max = float(views_df["Просмотры"].max()) if not views_df.empty else 0.0

    if not views_df.empty:
        avg = float(views_df["Просмотры"].mean())
        fig.add_hline(
            y=avg,
            line=dict(color=p["muted"], width=1.2, dash="dot"),
        )

        peak = views_df.loc[views_df["Просмотры"].idxmax()]
        fig.add_trace(
            go.Scatter(
                x=[peak["Дата"]],
                y=[peak["Просмотры"]],
                mode="markers",
                marker=dict(
                    size=12, color=accent, line=dict(width=2.5, color=p["card"])
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig.add_annotation(
            x=peak["Дата"],
            y=peak["Просмотры"],
            text=f"макс {_fmt(peak['Просмотры'])}",
            showarrow=True,
            arrowhead=0,
            arrowwidth=1.2,
            arrowcolor=accent,
            ax=0,
            ay=-32,
            font=dict(size=11, color=p["text"], family=_FONT_MONO),
            bgcolor=p["card"],
            bordercolor=p["border"],
            borderwidth=1,
            borderpad=5,
        )

    fig.update_layout(
        **_base_layout(p),
        hovermode="x unified",
        height=380,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        showline=True,
        linecolor=p["border"],
        linewidth=1,
        ticks="outside",
        ticklen=4,
        tickcolor=p["border"],
        tickfont=_tick_font(p),
        tickformat="%d.%m.%y",
        hoverformat="%d.%m.%Y",
        nticks=8,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=p["grid"],
        gridwidth=1,
        zeroline=False,
        showline=False,
        tickfont=_tick_font(p),
        tickformat="~s",
        separatethousands=True,
        title=None,
        range=[0, y_max * 1.24] if y_max > 0 else None,
    )
    return fig


def top_videos_bar_chart(top_df: pd.DataFrame, theme: str = "light") -> go.Figure:
    """Горизонтальная гистограмма Топ-5 видео по лайкам.

    Цвет баров по рангу: лидер — насыщенный кобальт, ниже — светлее.
    """
    p = get_palette(theme)
    df = top_df.sort_values("Лайки").copy()  # лидер — сверху
    labels = df["Название"].map(_truncate)
    values_text = [_fmt(v) for v in df["Лайки"]]

    n = len(df)
    if n > 1:
        colors = [
            _mix(p["bar_base"], p["accent"], 0.38 + 0.62 * (i / (n - 1)))
            for i in range(n)
        ]
    else:
        colors = [p["accent"]] * n

    fig = go.Figure(
        go.Bar(
            x=df["Лайки"],
            y=labels,
            orientation="h",
            marker=dict(color=colors, line=dict(width=0), cornerradius=4),
            text=values_text,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=p["text"], family=_FONT_MONO, size=11),
            hovertemplate="Лайки: <b>%{x:,}</b><extra></extra>",
        )
    )
    layout = _base_layout(p)
    layout["margin"] = dict(l=10, r=56, t=8, b=8)
    layout["height"] = 320
    layout["bargap"] = 0.42
    fig.update_layout(**layout)
    fig.update_xaxes(
        showgrid=True,
        gridcolor=p["grid"],
        gridwidth=1,
        showline=False,
        zeroline=False,
        tickfont=_tick_font(p),
        tickformat="~s",
        separatethousands=True,
        title=None,
        # Запас справа, чтобы подписи значений не обрезались у края.
        range=[0, float(df["Лайки"].max()) * 1.18] if n else None,
    )
    fig.update_yaxes(
        showgrid=False,
        zeroline=False,
        showline=False,
        title=None,
        tickfont=dict(family=_FONT_BODY, size=12.5, color=p["text"]),
    )
    return fig
