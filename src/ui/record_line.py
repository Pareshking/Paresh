"""One measure against its own record (S237 G3, tipsheet's valuation and breadth pages): the figure now, its usual
range (the middle half of the days held, as the site's other bands), the highest and lowest day, a year ago, and
the line chart that shows them, the band shaded and the two extremes labelled.
"""
from __future__ import annotations

import re
from collections.abc import Callable

import pandas as pd

from src.engine import indices_page as ip
from src.ui import formats as _fmt


def facts(series: pd.Series, as_of: pd.Timestamp | None = None, since: pd.Timestamp | None = None,
          min_days: int = 250) -> dict | None:
    """The record's readings; None when it holds fewer than `min_days` days."""
    r = series.dropna()
    if since is not None:
        r = r[r.index >= since]
    if as_of is not None:
        r = r[r.index <= as_of]
    if len(r) < min_days:
        return None
    end = r.index[-1]
    y1 = ip.on_or_before(r, ip.months_back(end, 12))
    return {"now": float(r.iloc[-1]), "day": end, "q25": float(r.quantile(.25)), "q75": float(r.quantile(.75)),
            "hi": float(r.max()), "hi_d": r.idxmax(), "lo": float(r.min()), "lo_d": r.idxmin(),
            "ago": None if y1 is None else float(r[y1]),
            "since": r.index[0], "series": r}


_FIGURE = re.compile(r"-?\d+(?:\.\d+)?")


def shown_value(fmt: Callable[[float], str], v: float) -> float:
    """The figure `fmt` shows for v, as a number: "−3.0%" is -3.0, "+1,234.5 pts" 1234.5, "₹2,906" 2906. Read
    from the text, so two figures that read the same compare equal (S203 rule 4). `float(fmt(v).rstrip("%"))`
    raised on the house minus, a "+", a grouping comma or a "₹" (S264 C06-023). `fmt` gives one figure in one
    unit; a text with no figure ("–") gives v itself."""
    t = str(fmt(v)).replace(_fmt.MINUS, "-").replace(",", "")
    m = _FIGURE.search(t)
    return float(m.group()) if m else float(v)


def words(x: dict, fmt: Callable[[float], str], since_words: str) -> str:
    """"Below its usual range of 21.0 to 22.9, the middle half of days since 31 Mar 2021. The highest was 33.6, in
    April 2021; the lowest 18.9, in June 2022. Down from 22.8 a year ago." Compared as shown, so a figure that
    reads the same is "level"."""
    now, lo, hi = (fmt(v) for v in (x["now"], x["q25"], x["q75"]))
    shown = lambda v: shown_value(fmt, v)  # noqa: E731
    n, a, b = shown(x["now"]), shown(x["q25"]), shown(x["q75"])
    where = "Inside its usual range" if a <= n <= b else "Below its usual range" if n < a else "Above its usual range"
    out = (f"{where} of {lo} to {hi}, the middle half of days since {since_words}. "
           f"The highest was {fmt(x['hi'])}, in {x['hi_d']:%B %Y}; the lowest {fmt(x['lo'])}, in {x['lo_d']:%B %Y}.")
    if x["ago"] is not None:
        g = shown(x["ago"])
        out += " Level with a year ago." if g == n else f" {'Down' if n < g else 'Up'} from {fmt(x['ago'])} a year ago."
    return out


def chart_spec(x: dict, name: str, fmt: Callable[[float], str], yfmt: str = "num", nd: int = 2) -> dict:
    """The "lines" spec: the record as one ink line, the usual range shaded and named, the extremes labelled.
    The caller adds its "range" (S193 H: every date chart states the range it opens on).

    The values go as they are, and the kit rounds them once, half up, to its readout's places. They were rounded
    here first with round(), half to even, so the readout could end on another digit from the sentence and table
    beside it (S264 C06-023: 20.249 went 20.25, then "20.3"; `fmt` gives "20.2"). `nd` is kept for the callers."""
    r = x["series"]
    spec = {"dates": [f"{d:%Y-%m-%d}" for d in r.index], "yfmt": yfmt,
            "series": [{"name": name, "color": "ink", "values": [float(v) for v in r], "width": 1.6}],
            "bands": [{"from": float(x["q25"]), "to": float(x["q75"]), "color": "fill",
                       "label": f"usual range, {fmt(x['q25'])} to {fmt(x['q75'])}"}],
            "marks": [{"date": f"{x['hi_d']:%Y-%m-%d}", "v": float(x["hi"]), "label": f"{fmt(x['hi'])}, {x['hi_d']:%b %Y}"},
                      {"date": f"{x['lo_d']:%Y-%m-%d}", "v": float(x["lo"]), "label": f"{fmt(x['lo'])}, {x['lo_d']:%b %Y}",
                       "below": True}],
            "levels": []}
    return spec


def table(x: dict, fmt: Callable[[float], str]) -> list[list[str]]:
    rows = [["Now", fmt(x["now"])], ["Usual range", f"{fmt(x['q25'])} to {fmt(x['q75'])}"],
            [f"Highest, {_fmt.date(x['hi_d'])}", fmt(x["hi"])], [f"Lowest, {_fmt.date(x['lo_d'])}", fmt(x["lo"])]]
    return rows + ([["A year ago", fmt(x["ago"])]] if x["ago"] is not None else [])


# A small line drawn in the page itself, no frame (S237: small multiples, tipsheet's "every index against its own
# history" and "breadth at a glance"): the record, its usual range shaded, today's point. Static: the frame-drawn
# charts above them carry the pointer readings. st.html's cleaner drops inline SVG, so it is an image with the
# theme's colours written in, as the Dashboard's rank trail (dashboard_home_view.trail_svg).
SPARK_CSS = ".sp{display:block;width:100%;max-width:100%;height:auto}"


def spark_svg(values: list, band: tuple[float, float] | None = None, w: int = 240, h: int = 56, now_cls: str = "",
              aria: str = "", zero: bool = False) -> str:
    """`zero`: a dashed line at 0, for a lead or a gap, where the side of zero is the reading."""
    import html as _h
    from urllib.parse import quote

    from src.ui.tokens import resolve
    vs = [v for v in values if v is not None]
    if len(vs) < 2:
        return ""
    lo, hi = min(vs + ([band[0]] if band else []) + ([0.0] if zero else [])), max(vs + ([band[1]] if band else []) + ([0.0] if zero else []))
    hi = hi if hi > lo else lo + 1
    pad, n = 4, len(values)

    def X(i):
        return pad + (w - 2 * pad) * i / (n - 1)

    def Y(v):
        return pad + (h - 2 * pad) * (1 - (v - lo) / (hi - lo))
    pts = [(X(i), Y(v)) for i, v in enumerate(values) if v is not None]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    rect = ""
    if band:
        y1, y0 = Y(band[1]), Y(band[0])
        rect = (f'<rect x="{pad}" y="{y1:.1f}" width="{w - 2 * pad}" height="{max(1.0, y0 - y1):.1f}" '
                'style="fill:var(--c-rule)"></rect>')
    if zero:
        rect += (f'<line x1="{pad}" x2="{w - pad}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" '
                 'style="stroke:var(--c-muted);stroke-width:1;stroke-dasharray:3 3"></line>')
    x, y = pts[-1]
    dot = {"up": "var(--c-up)", "down": "var(--c-down)"}.get(now_cls, "var(--c-ink)")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{rect}'
           f'<path d="{d}" style="fill:none;stroke:var(--c-ink);stroke-width:1.3;stroke-linejoin:round"></path>'
           f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" style="fill:{dot};stroke:var(--c-white);stroke-width:1.5"></circle></svg>')
    return (f'<img class="sp" width="{w}" height="{h}" alt="{_h.escape(aria)}" '
            f'src="data:image/svg+xml,{quote(resolve(svg))}">')
