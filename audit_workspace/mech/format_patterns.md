# Percent / sign / currency formatting patterns in non-test code

## `:\+\.[0-9]f\}%` (6 hits)
```
scripts/build_benchmark_indices.py:146:                f"{'—' if ri is None else f'{ri:+.2f}%'}, ETF {'—' if re_ is None else f'{re_:+.2f}%'}")
scripts/research/exit_diagnostics.py:79:    print(f"  capture: index up months, book {m[up].mean():+.2f}% vs index {bm[up].mean():+.2f}%; "
scripts/research/exit_diagnostics.py:80:          f"index down months, book {m[~up].mean():+.2f}% vs index {bm[~up].mean():+.2f}%")
src/ui/theme.py:80:    "% 50 EMA": "{:+.1f}%",
src/ui/theme.py:93:    "Day Chg %": "{:+.1f}%",
src/ui/theme.py:94:    "Price_Chg_%": "{:+.1f}%",
```

## `:\+\.[0-9]f\} ?%` (6 hits)
```
scripts/build_benchmark_indices.py:146:                f"{'—' if ri is None else f'{ri:+.2f}%'}, ETF {'—' if re_ is None else f'{re_:+.2f}%'}")
scripts/research/exit_diagnostics.py:79:    print(f"  capture: index up months, book {m[up].mean():+.2f}% vs index {bm[up].mean():+.2f}%; "
scripts/research/exit_diagnostics.py:80:          f"index down months, book {m[~up].mean():+.2f}% vs index {bm[~up].mean():+.2f}%")
src/ui/theme.py:80:    "% 50 EMA": "{:+.1f}%",
src/ui/theme.py:93:    "Day Chg %": "{:+.1f}%",
src/ui/theme.py:94:    "Price_Chg_%": "{:+.1f}%",
```

## `:\.[0-9]f\}%` (131 hits)
```
research/compare_existing_vs_profile2.py:378:            f"{int(s['max_drawdown_duration_days'])} | {r['total_turnover']:.1f}% | "
research/compare_existing_vs_profile2.py:512:            f"{runs[kp]['total_turnover']:.1f}% vs {runs[ke]['total_turnover']:.1f}%."
research/evaluate_recent_horizons.py:457:            f"{r['total_turnover']:.1f}% | {r['friction_bps']:.0f} bps | {holds} |"
scripts/build_benchmark_indices.py:81:              f"({r.diff_pct:.2f}%); NSE's close is kept")
scripts/research/combos_factorial.py:98:    print(f"  skip 5 alone {s_only['a year %']:.2f}% worst {s_only['worst fall %']:.1f}; S+B {sb['a year %']:.2f}% worst "
scripts/research/combos_factorial.py:102:        print(f"  neighbour %B {thr}: {x['a year %']:.2f}% ({x['a year %'] - s_only['a year %']:+.2f} vs skip 5 alone)")
scripts/research/combos_factorial.py:106:        print(f"  neighbour skip {sk}: alone {alone['a year %']:.2f}%, with B {x['a year %']:.2f}% ({x['a year %'] - alone['a year %']:+.2f
scripts/research/combos_factorial.py:115:    print(f"  on skip 5's new buys: %B > 1 blocks {100 * q:.1f}%; 3M <= 0 blocks {100 * (1 - ok_r.mean()):.1f}%")
scripts/research/ema_cross.py:43:            f" worst fall {x['worst fall %']:.1f}% (base {base['worst fall %']:.1f}%)  {'PASS' if ok else 'fail'}")
scripts/research/ema_cross.py:63:            print(f"  EMA {fast}/{slow} {mode:5s}  a year {stats(e)['a year %']:.2f}%  {verdict(stats(e), base)}", flush=True)
scripts/research/ema_cross.py:66:    print(f"\nB. daily exit on the bearish cross (replay without exits: {rbase['a year %']:.2f}% a year, cash at 6.5%):")
scripts/research/ema_cross.py:69:        print(f"  EMA {fast}/{slow} daily exit  a year {x['a year %']:.2f}%  {verdict(x, rbase)}", flush=True)
scripts/research/exit_grid.py:52:        print(f"\n=== {base_name} ({b['a year %']:.2f}% a year, worst {b['worst fall %']:.1f}%): change in a year, pts "
scripts/research/exit_grid.py:81:            print(f"  {base_name:8s} exit EMA {e} + top {k}: {b['a year %']:.2f}% -> {x['a year %']:.2f}% "
scripts/research/exit_grid.py:82:                  f"({x['a year %'] - b['a year %']:+.2f}); worst {b['worst fall %']:.1f}% -> {x['worst fall %']:.1f}%")
scripts/research/exit_rules.py:115:    print(f"  replay without stops: {plain['a year %']:.2f}% a year, worst {plain['worst fall %']:.1f}%")
scripts/research/exit_rules.py:119:              f" 2018-26 {x['2018-26 %'] - plain['2018-26 %']:+.2f}); worst {x['worst fall %']:.1f}%  {verdict(x, plain)}")
scripts/research/exit_universes.py:77:            print(f"  {n} holdings: today {t['a year %']:.2f}%", flush=True)
scripts/research/exit_universes.py:95:            line = f"  {n} holdings: today {t['a year %']:.1f}% (worst {t['worst fall %']:.0f}%, turnover {t['turnover %/mo']:.0f}%)"
scripts/research/loose_exit_checks.py:163:            print(f"   {r:18s} {b:9s} largest {x['largest industry %']:.1f}%  top three {x['top 3 industries %']:.1f}%  "
scripts/research/loose_exit_checks.py:164:                  f"industries {x['industries held']:.1f}  largest is 'Other' in {x['largest is Other, % of months']:.0f}% of months")
scripts/research/loose_exit_checks.py:171:              f"Other's average weight 2010-12: today {df.loc[(r, 'today'), 'Other % 2010-12']:.1f}%, loose "
scripts/research/loose_exit_checks.py:172:              f"{df.loc[(r, 'loose'), 'Other % 2010-12']:.1f}%")
scripts/research/midbreadth_lowvol.py:46:        print(f"  {label:16s} {b['a year %']:.2f}% -> {x['a year %']:.2f}%  adds {d['a year %']:+.2f} "
scripts/research/overextension_gate.py:64:        print(f"{name}: blocks {100 * q_new[name]:.1f}% of new buys, {100 * (1 - ok[~new].mean()):.1f}% of kept names", flush=True)
scripts/research/overextension_gate.py:81:        print(f"  {name} (q={100 * q:.1f}%): mean {d.mean():+.2f}, p90 {np.percentile(d, 90):+.2f}, max {d.max():+.2f}; "
scripts/research/regime_audit.py:161:          f"({100 * (real['t'].abs() >= 2).mean():.0f}%), placebo {int((plac['t'].abs() >= 2).sum())} of {len(plac)} "
scripts/research/regime_audit.py:162:          f"({100 * (plac['t'].abs() >= 2).mean():.0f}%)")
scripts/research/rs_daily_exit.py:93:    print(f"   replay without exits: {ps['a year %']:.2f}% a year (engine 18.81% with monthly costs) worst {ps['worst fall %']:.1f}%")
scripts/research/rs_daily_exit.py:101:              f" worst {x['worst fall %']:.1f}%  {'PASS' if ok else 'fail'}")
scripts/research/rs_daily_exit.py:122:        print(f"   {name:38s} {x['a year %']:.2f}% ({x['a year %'] - base['a year %']:+.2f})  2010-17 "
scripts/research/rs_daily_exit.py:123:              f"{x['2010-17 %'] - base['2010-17 %']:+.2f}  2018-26 {x['2018-26 %'] - base['2018-26 %']:+.2f}  worst {x['worst fall %']:.1f}%")
scripts/research/rs_daily_exit_cash.py:66:    print(f"replay without exits: {ps['a year %']:.2f}% a year, max drawdown {ps['worst fall %']:.1f}% (cash at 6.5%)")
scripts/research/rs_daily_exit_cash.py:74:              f" max drawdown {x['worst fall %']:.1f}%  {'PASS' if ok else 'fail'}")
scripts/research/rs_supertrend.py:199:        print(f"\nNULL: random gate failing {100 * (1 - p_pass):.0f}% of candidates, {seeds} seeds, change against the baseline (pts):")
scripts/research/verify_exit.py:135:        print(f"  {label:30s} {x['a year %']:.2f}% a year (2010-17 {x['2010-17 %']:.2f}, 2018-26 {x['2018-26 %']:.2f}); "
scripts/research/verify_exit.py:136:              f"worst {x['worst fall %']:.1f}%", flush=True)
src/engine/backtester.py:365:        return f"Failed 52W High Filter (< {high_pct*100:.0f}%)"
src/engine/backtester.py:367:        return f"Failed ATH Filter (< {(ath_pct or 0)*100:.0f}% of all-time high)"
src/engine/exit_watch.py:174:            out.append((float(v), rule, f"{float(v) * 100:.1f}%"))
src/ui/components.py:176:        dist_text = f"{abs(dist):.1f}% {'above' if dist >= 0 else 'below'}"
src/ui/components.py:195:            <strong>{above_ema} <em>({pct_above_ema:.0f}%)</em></strong>
src/ui/components.py:197:        {"" if near_high is None else f'<div class="mkt-item"><span class="mkt-label" title="Within 20% of the 52-week high">Near 52W high</span><strong>{n
src/ui/page_kit.py:217:            f'<span class="pg-bar-t"><i class="{"warn" if flagged else ""}" style="width:{w:.1f}%"></i></span>'
src/ui/screener_table.py:365:    r3_txt = "–" if r3 is None else f"{'+' if r3 > 0 else '−' if r3 < 0 else ''}{abs(r3) * 100:.1f}%"
src/ui/screener_table.py:426:    cells["ffill"] = f'<td class="n" data-v="{0 if ff is None else ff}">{0 if ff is None else ff:.1f}%</td>'
src/ui/screener_table.py:453:                  (cell_title_ema(em), f"−{abs(em):.1f}%")),
src/ui/screener_table.py:456:                  f"−{abs(hi_v):.0f}%")),
src/ui/stock_lines.py:224:            sub += f", {holding.weight:.1f}% of the book"
src/ui/stock_lines.py:436:        bits.append(f"{h.weight:.1f}% of the book")
src/ui/theme.py:79:    "% High": "{:.1f}%",
src/ui/theme.py:81:    "% 20 EMA": "{:.1f}%",
src/ui/theme.py:82:    "% 52W High": "{:.1f}%",
src/ui/theme.py:83:    "ATR %": "{:.1f}%",
src/ui/theme.py:84:    "Persistence": "{:.1f}%",
src/ui/theme.py:85:    "Max DD 3M": "{:.1f}%",
src/ui/theme.py:86:    "FFill %": "{:.1f}%",
src/ui/theme.py:87:    "Weight %": "{:.1f}%",
src/ui/theme.py:88:    "Del %": "{:.1f}%",
src/ui/theme.py:89:    "Del% 20D Avg": "{:.1f}%",
src/ui/theme.py:90:    "Del% Prev20D": "{:.1f}%",
src/ui/theme.py:91:    "Turnover %": "{:.1f}%",
src/ui/theme.py:92:    "Cost Drag %": "{:.1f}%",
src/ui/tokens.py:173:    pct = lambda v: f"{v / target['upm'] / scale * 100:.2f}%"  # noqa: E731
src/ui/tokens.py:174:    return {"size-adjust": f"{scale * 100:.2f}%", "ascent-override": pct(target["ascent"]),
src/ui/views/actions_page.py:211:    rows = "".join(f'<tr><th scope="row">{e(k)}</th><td class="dh-num">{now.get(k, 0):.1f}%</td><td class="dh-num dh-b">{aft.get(k, 0):.1f}%</td>'
src/ui/views/actions_page.py:215:    srows = "".join(f'<tr><th scope="row">{e(_fmt.size(k))}</th><td class="dh-num">{sn.get(k, 0):.1f}%</td><td class="dh-num dh-b">{sa.get(k, 0):.1
src/ui/views/actions_page.py:230:                 f'<tr><th scope="row">Cash</th><td class="dh-num">{cash_now:.1f}%</td><td class="dh-num dh-b">{cash_after:.1f}%</td>'
src/ui/views/actions_page.py:342:                 f'<td class="dh-num ac-wide">{b["w"] * 100:.1f}%</td>'
src/ui/views/actions_page.py:398:                 f'<td class="dh-num {"dh-watch" if pd.notna(ema) and ema < 0.03 else ""}">{"–" if pd.isna(ema) else f"{ema * 100:.1f}%"}</td>'
src/ui/views/actions_page.py:399:                 f'<td class="dh-num {"dh-watch" if pd.notna(hi) and hi < 0.03 else ""}">{"–" if pd.isna(hi) else f"{hi * 100:.1f}%"}</td>'
src/ui/views/backtest_view.py:610:        + (f". NSE’s file puts the {bm}’s dividend yield at {dy:.1f}% a year on average since "
src/ui/views/backtest_view.py:611:           f"{f['div_yield_from']:%b %Y}; in a test of {BOOK_YIELD_TEST} the book’s was about {BOOK_YIELD:.1f}%, measured "
src/ui/views/backtest_view.py:640:            ["Turnover, one way, a month", f"{st_.get('avg_turnover', 0):.0f}%", mw.NOT_APPLICABLE] + extra(mw.NOT_APPLICABLE)]
src/ui/views/config_view.py:452:        f'<span style="width:{w * 100:.2f}%;background:{c};color:{"var(--c-ink)" if i < 2 else "var(--c-white)"}">'
src/ui/views/dashboard_home_view.py:817:                     f'<span class="dh-dbar"><span><i class="dh-f-neg" style="width:{neg:.0f}%"></i></span>'
src/ui/views/dashboard_home_view.py:818:                     f'<span><i class="dh-f-pos" style="width:{pos:.0f}%"></i></span></span><span class="dh-sub">{e(note)}</span></div>')
src/ui/views/dashboard_home_view.py:840:            f'<td><span class="dh-dbar"><span><i class="dh-f-neg" style="width:{w if d is not None and d < 0 else 0:.0f}%"></i></span>'
src/ui/views/dashboard_home_view.py:841:            f'<span><i class="dh-f-pos" style="width:{w if d is not None and d >= 0 else 0:.0f}%"></i></span></span>'
src/ui/views/dashboard_home_view.py:1178:        f'<td class="dh-num{" dh-b" if book_sizes.get(s, 0) >= 20 else " dh-muted"}">{book_sizes.get(s, 0):.0f}%</td>'
src/ui/views/dashboard_home_view.py:1180:    strip = "".join(f'<i class="{size_class(k)}" style="width:{v:.0f}%">{e(_fmt.size(k)) + " " + f"{v:.0f}%" if v >= 20 else ""}</i>'
src/ui/views/dashboard_home_view.py:1239:            f'holding{"s" if x[1] > 1 else ""}</span></span><b class="dh-mono">{x[2]:.1f}%</b></div>'
src/ui/views/dashboard_home_view.py:1244:                     f'<b class="dh-{cls} dh-mono">{tot[k]:.1f}%</b></div><p>{e(desc[k])}</p>{body}</div>')
src/ui/views/dashboard_home_view.py:1250:                [[x[0], f"{x[2]:.1f}%", x[6].capitalize()] for x in sorted(segs, key=lambda x: -x[2])]),
src/ui/views/dashboard_home_view.py:1274:                      [[d, f"{n:,.1f}", "–" if a is None else f"{a:.0f}%"] for d, n, a in list(zip(breadth["dates"], breadth["n500"], bre
src/ui/views/dashboard_home_view.py:1954:    pct = lambda v: "–" if v is None else f"{v:.0f}%"  # noqa: E731
src/ui/views/dashboard_home_view.py:1975:        return (f"Higher than {p:.0f}% of {unit} since {yr}" if p >= 50
src/ui/views/dashboard_home_view.py:1976:                else f"Lower than {100 - p:.0f}% of {unit} since {yr}")
src/ui/views/dashboard_home_view.py:2024:                f" · the test reads month-ends: {me_at:%-d %b} {me_tr[2]:.0f}%")
src/ui/views/dashboard_home_view.py:2027:        row("qualify", "Stocks that qualify", f"Nifty 500 above 50D EMA, near the high · {cut:.0f}% or fewer: on" + note,
src/ui/views/dashboard_home_view.py:2029:            f"Above {cut:.0f}% at the next month-end" if on else f"{cut:.0f}% or fewer at a month-end",
src/ui/views/dashboard_home_view.py:2134:    rows_b = [("Above their 200D EMA", f"{t200[2]:.0f}% ({t200[1]:.0f}% a month ago)", ""),
src/ui/views/dashboard_home_view.py:2135:              ("Above their 50D EMA", f"{t50[2]:.0f}% ({t50[1]:.0f}% a month ago)", "")]
src/ui/views/dashboard_home_view.py:2138:              ("Volatility, a year", f"{rr.vol:.1f}% vs {rr.market_vol:.1f}%" if rr else "–",
src/ui/views/guide_view.py:83:    weights = " · ".join(f"{k} {float(v) * 100:.0f}%" for k, v in w.items())
src/ui/views/indices_view.py:148:    dy = "–" if y.dy_now is None else f"{y.dy_now:.1f}%"
src/ui/views/indices_view.py:220:                      [_ord(v.pct_1m), "a month ago"], [f"{v.pb_now:.2f}", "P/B"], [f"{v.dy_now:.1f}%", "dividend yield"]]}
src/ui/views/indices_view.py:247:                  [[v.name, f"{v.pe_now:.2f}", f"{v.pb_now:.2f}", f"{v.dy_now:.1f}%", f"{v.pct_now:.0f}",
src/ui/views/indices_view.py:739:                        None if dy is None else f"dividend yield {dy:.1f}%") if b]
src/ui/views/indices_view.py:740:    tail = "" if pe_pct is None else f"; its P/E is higher than on {pe_pct:.0f}% of days since {_dy(ip.PE_FROM)}"
src/ui/views/indices_view.py:787:        f1 = lambda v: f"{v:.1f}%"  # noqa: E731   one decimal on a percentage (house rule)
src/ui/views/market_questions_view.py:89:    dots = (f'<i class="y" style="left:{_pos(a.score_year_ago):.1f}%"></i>' if a.score_year_ago is not None else "")
src/ui/views/market_questions_view.py:90:    dots += (f'<i class="m" style="left:{_pos(a.score_month_ago):.1f}%"></i>' if a.score_month_ago is not None else "")
src/ui/views/market_questions_view.py:91:    dots += f'<i class="now" style="left:{_pos(a.score):.1f}%"></i>'
src/ui/views/market_questions_view.py:305:            f'<i class="m" style="left:{x(q1):.1f}%;width:{max(1.0, x(q3) - x(q1)):.1f}%"></i>'
src/ui/views/market_questions_view.py:306:            f'<i class="d {m.vote}" style="left:{x(m.now):.1f}%"></i></span>')
src/ui/views/market_view.py:88:                    f"{usual[0]:.0f}% to {usual[1]:.0f}%.")
src/ui/views/market_view.py:123:    txt = f"On {day:%-d %b}, {last[cols[0]]:.0f}% of the stocks are above their {cols[0]} {ma_type}"
src/ui/views/market_view.py:125:        txt += f" and {last[cols[1]]:.0f}% above their {cols[1]}"
src/ui/views/market_view.py:256:                             f"{pct:.0f}% · {int(_obs.sum())}", pct <= 40))
src/ui/views/portfolio_page.py:529:                      f'<td class="dh-num pf-hc" style="background:color-mix(in srgb,var(--c-ink) {max(0.0, v) * 70:.0f}%,var(--c-white));'
src/ui/views/portfolio_page.py:559:                 f'<span class="pf-ibar"><i style="width:{v / top * 100:.1f}%"></i><b style="left:{m / top * 100:.1f}%"></b></span>'
src/ui/views/portfolio_page.py:560:                 f'<span class="dh-num dh-b">{f"{v:.1f}%" if v else "–"}</span><span class="dh-num dh-muted">{m:.1f}%</span>'
src/ui/views/portfolio_page.py:569:        segs = "".join(f'<i class="{size_class(k)}" style="width:{float(r.get(k, 0)):.1f}%" title="{_fmt.size(k)} {float(r.get(k, 0)):.0f}%">'
src/ui/views/portfolio_page.py:583:                    f'<td class="dh-num pf-hc" style="background:color-mix(in srgb,var(--c-ink) {min(100, v * 1.6):.0f}%,var(--c-white));'
src/ui/views/portfolio_page.py:795:        risk_cells = [("Volatility, a year", f"{rk.vol:.1f}%", "", f"Nifty Total Market {rk.market_vol:.1f}%", "",
src/ui/views/portfolio_page.py:799:                       f"On average, a 1% day for the index is a {rk.beta:.1f}% book day"),
src/ui/views/portfolio_page.py:800:                      ("Tracking error", f"{rk.tracking:.1f}%", "", "How far it strays from Nifty Total Market", "",
src/ui/views/portfolio_page.py:802:                      ("Up / down capture, 60 sessions", f"{cap[0]:.0f}% / {cap[1]:.0f}%" if cap else "–", "",
src/ui/views/portfolio_page.py:817:                  + "".join(f'<tr><th scope="row">{e(r.label)}</th><td class="dh-num">{r.sessions}</td><td class="dh-num">{r.vol:.1f}%</td>'
src/ui/views/portfolio_page.py:818:                            f'<td class="dh-num">{r.market_vol:.1f}%</td><td class="dh-num">{r.beta:.2f}</td><td class="dh-num">{r.tracking:.1f}%
src/ui/views/portfolio_page.py:830:                     [[d, f"{b:.1f}", "–" if mo is None else f"{mo:.1f}", "–" if mk is None else f"{mk:.1f}", f"{dd:.1f}%",
src/ui/views/portfolio_page.py:831:                       "–" if dm is None else f"{dm:.1f}%"]
src/ui/views/portfolio_page.py:844:                     [["Volatility, a year", f"{rk.vol:.1f}%", f"{rk.market_vol:.1f}%"], ["Beta", f"{rk.beta:.2f}", "1.00"],
src/ui/views/portfolio_page.py:845:                      ["Tracking error", f"{rk.tracking:.1f}%", mw.NOT_APPLICABLE], ["Sessions", str(rk.sessions), str(rk.sessions)]] if rk else 
src/ui/views/portfolio_page.py:1034:    cells = [("Trades won", f"{s['wins'] / s['closed'] * 100:.0f}%", "dh-watch" if s["wins"] / s["closed"] < 0.5 else "dh-up",
src/ui/views/qualified_view.py:71:    rows = [(str(k), float(v), f"{v} · {v / n * 100:.0f}%", False)
src/ui/views/qualified_view.py:76:        rows.append((f"{len(rest)} others", float(v), f"{v} · {v / n * 100:.0f}%", False))
src/ui/views/ranking_view.py:1020:        return f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):.1f}%", ("pos" if v > 0 else "neg" if v < 0 else "")
src/ui/views/sector_view.py:760:        txt = {k: ("–" if vals[k] is None else f"{vals[k]:.0f}%") for k in ("b3", "b1", "now", "ema50", "near")}
src/ui/views/stock_view.py:396:        tail = f" on {sales.lower()} {'up' if (g.get('sales') or 0) >= 0 else 'down'} {abs(g['sales']):.1f}%." \
```

## `:\.[0-9]f\} %` (0 hits)
```
```

## `:\.[0-9]%\}` (78 hits)
```
app.py:262:        f"({' · '.join(f'{w:.0%}' for w in DEFAULT_LOOKBACK_WEIGHTS)}). "
research/compare_existing_vs_profile2.py:349:            f"{float((runs[k]['monthly']['Strategy Net'] > 0).mean()):.0%} "
research/compare_existing_vs_profile2.py:436:        f"({len(both) / TOP_N:.0%}).** {len(dropped)} dropped, {len(added)} added."
research/evaluate_recent_horizons.py:422:            f"{float((runs[k]['monthly']['Strategy Net'] > 0).mean()):.0%} "
research/evaluate_recent_horizons.py:478:        f"the three profiles, EW returned {ew_ret:+.2%} at {ew_vol:.2%} "
research/evaluate_recent_horizons.py:480:        f"{ew_sortino:+.2f}; IV returned {iv_ret:+.2%} at {iv_vol:.2%} for "
research/evaluate_recent_horizons.py:543:        + f", so the {float(SIZING['IV']['stock_cap']):.0%} stock cap left real "
research/evaluate_recent_horizons.py:564:        f"{float(stats0['risk_free_rate']):.2%} risk-free rate; the Sortino "
scripts/build_breadth_history.py:115:    print(f"{QUALIFIED.name}: " + ", ".join(f"{d:%d %b} {v:.0%}" for d, v in sorted(q.items())))
scripts/build_momentum_health.py:178:              f"over 12 months, same sign {(np.sign(m['spread']) == np.sign(m['WML'])).mean():.0%}")
scripts/build_momentum_health.py:195:            print(f"latest qualified {latest['qualified']:.1%} at {latest['date']} -> {LATEST}")
scripts/check_corporate_actions.py:171:        f"{adj.shape[1]} symbols at +/-{args.threshold:.0%}"
scripts/check_symbol_changes.py:237:    print(f"{len(pairs)} contiguous handovers within {NEAR:.0%} on price; "
scripts/nse_classification.py:273:        share = f"{r['agree'] / r['checked']:.1%}" if r["checked"] else "–"
scripts/nse_compare.py:212:                 "stocks stepping": f"{v:.0%}"} for d, v in gaps.items()]
scripts/nse_history_audit.py:225:        lines.append(f"- {pd.Timestamp(d).date()}: {share:.0%} of stocks")
scripts/r2_inventory.py:261:              f"{limit['bytes'] / 10**9:.2f} GB, {limit['share']:.0%} of Cloudflare's 10 GB free storage "
scripts/r2_inventory.py:262:              f"(warn at {STORAGE_WARN_SHARE:.0%}, fail at {STORAGE_FAIL_SHARE:.0%}); see the STORAGE lines")
scripts/r2_inventory.py:284:        lines.append(f"STORAGE_LIMIT={limit['status']} SHARE_OF_FREE={limit['share']:.1%} "
scripts/r2_inventory.py:285:                     f"(warn {limit['warn_at']:.0%}, fail {limit['fail_at']:.0%} of 10 GB) "
scripts/research/crash_state_vs_portfolio.py:50:    print(f"portfolio {cagr:.1%} a year; Nifty 500 {(1 + pm['n500'] / 100).prod() ** (12 / len(pm)) - 1:.1%}")
scripts/research/let_winners_run.py:75:        for name, cap in (("reset to 5%", None), (f"run to {HOLD_CAP:.0%}", HOLD_CAP)):
scripts/research/let_winners_run.py:84:    a, b = monthly[("record", "reset to 5%")], monthly[("record", f"run to {HOLD_CAP:.0%}")]
scripts/research/let_winners_run.py:86:                      f"run to {HOLD_CAP:.0%}": b.set_axis(b.index.strftime("%Y-%m")) * 100})
scripts/research/let_winners_run.py:89:    h_a, h_b = monthly[("history", "reset to 5%")], monthly[("history", f"run to {HOLD_CAP:.0%}")]
scripts/research/long_only_momentum_health.py:86:        print(f"  {c:10s} {r12[c].corr(r12['book']):+.2f}   same sign {same:.0%}")
scripts/research/rrg_vs_stockcharts.py:105:    print(f"  {r[0]:.0%} ({r[1]}/{r[2]})  {r[3]} n={r[4]} m={r[5]}")
scripts/research/rrg_vs_stockcharts.py:109:print(f"\nHOLDOUT {HOLDOUT} with {best[3]} n={best[4]} m={best[5]}: {h}/{t} = {h / t:.0%}")
scripts/research/rrg_vs_stockcharts.py:113:print(f"fitting notes: {h}/{t} = {h / t:.0%}")
scripts/research/rrg_vs_stockcharts.py:121:    print(f"  {r[3]} n={r[4]} m={r[5]}: fit {r[0]:.0%}, holdout {h}/{t} = {h / t:.0%}")
scripts/research/special_dividend_line.py:54:print(f"dividends 2%-10%: {n} found, {applied} applied (price fell by half the payout or more); median yield {np.median(ys) if ys else 
scripts/research/special_dividend_line.py:68:    print(f"{name}: CAGR {cagr:.2%}, max drawdown {dd:.1%}, {eq.index[0]:%d %b %Y} to {eq.index[-1]:%d %b %Y}, last book {len(held)} na
scripts/research_lookback_sweep.py:76:    return " / ".join(f"{w:.0%}" for w in weights)
scripts/research_lookback_sweep.py:370:        by_window[f"{m}M"] = {f"{k:.0%}": round(float(v), 3) for k, v in g.items()}
scripts/research_regime_sweep.py:276:             f"at {full.max():.2f}. Probability of backtest overfitting: {pbo:.0%}.", ""]
scripts/s198_measure.py:459:        left = f"{t['left']} ({t['rate']:.0%})" if t and t.get("rate") is not None else "–"
scripts/s198_measure.py:480:        L.append(f"Median monthly one-way list turnover: new {pd.Series(tov).median():.1%}, "
scripts/s198_measure.py:481:                 f"today's {pd.Series(tt).median():.1%}." if tt else
scripts/s198_measure.py:482:                 f"Median monthly one-way list turnover: new {pd.Series(tov).median():.1%}.")
scripts/s226_measure.py:234:              f"({rec['coverage']:.0%}), under {nc.MIN_COVERAGE:.0%}: run the full Screener sweep first, "
scripts/s226_measure.py:267:              f"({r['coverage']:.0%}){' [TRIAL, below the guard]' if r['trial_below_coverage'] else ''}; "
scripts/screener_earnings.py:371:    print(f"complete quarters (>= {COMPLETE_SHARE:.0%} of the Nifty 500's members): {', '.join(done)}")
scripts/update_track_record.py:117:            "rule": f"{low:.0%} invested when breadth <= {threshold:.0%}",
scripts/update_track_record.py:126:                     f"{'n/a' if breadth is None else f'{breadth:.1%}'} on {signal_day:%d %b %Y}"
scripts/update_track_record.py:127:                     f" -> {exposure:.0%} invested, {'n/a' if ret is None else f'{ret:+.2%}'}")
scripts/update_track_record.py:349:              + (f" ({info.get('share_of_cells_from_screener', 0):.0%} of cells from Screener; NSE only: "
scripts/update_track_record.py:435:        f"(tolerance ±{parity['tolerance']:.4%})"
src/engine/exit_watch.py:116:            broken.append(f"more than {(1 - rules.high_pct):.0%} below its 52-week high" if pd.notna(hi_pct)
src/engine/exit_watch.py:136:                close.append(f"can fall {_fixed(hi_c * 100)}% before it reaches the −{(1 - rules.high_pct):.0%} line "
src/engine/exit_watch.py:171:                      ("High cushion", f"−{(1 - rules.high_pct):.0%} line")):
src/loaders/bse_fill.py:271:            refuse("junction: BSE more than 2% off NSE", f"{side}: {max(jb, ja):.1%}")
src/loaders/price_source.py:531:                             f"sparse stretch, under {min_coverage:.0%}")
src/loaders/price_source.py:716:                f"from Screener's by more than {WEEKLY_FILL_TOLERANCE:.0%})"]
src/loaders/ss_prices.py:211:                return f"history restated (close on {day} moved {off.max():.1%})"
src/ui/theme.py:76:    "Max Drawdown": "{:.1%}",
src/ui/theme.py:77:    "Win Rate": "{:.0%}",
src/ui/views/actions_page.py:368:    gap = f"{(1 - rules.high_pct):.0%}"
src/ui/views/actions_page.py:370:            f"{RANK_SCALE:.0%} fall. “To 50D EMA” and “To −{gap} from 52W high” are how far the price can fall from "
src/ui/views/actions_page.py:407:                 f'<th scope="col" class="dh-num">To −{(1 - p.rules.high_pct):.0%} from 52W high</th>'
src/ui/views/backtest_view.py:593:         f"{sm.ahead / max(sm.months, 1):.0%} · up in {_count(sm.up, 'month')}"),
src/ui/views/backtest_view.py:634:            [f"Sharpe, over a fixed {RISK_FREE_RATE:.1%} a year, ± one standard error",
src/ui/views/backtest_view.py:637:            [f"Sortino, over a fixed {RISK_FREE_RATE:.1%} a year",
src/ui/views/backtest_view.py:1014:    h2 = (f'{ts["closed"]:,} trades closed; ' + (f'<span class="dh-down">fewer than half won ({won:.0%})</span>.'
src/ui/views/backtest_view.py:1015:                                                if won < 0.5 else f'<span class="dh-up">{won:.0%} won</span>.'))
src/ui/views/backtest_view.py:1021:        ("Won", f"{won:.0%}", "", "of closed trades"),
src/ui/views/config_view.py:453:        f"{html.escape(lbl)} {w:.0%}</span>"
src/ui/views/config_view.py:458:        + " · ".join(f"{w:.0%}" for w in norm_w)
src/ui/views/config_view.py:500:            f"({' · '.join(f'{w:.0%}' for w in DEFAULT_LOOKBACK_WEIGHTS)}) "
src/ui/views/guide_view.py:95:    gap = f"{1 - high_pct:.0%}"
src/ui/views/guide_view.py:97:    buy_size, hold_cap = f"{float(cfg['buy_size']):.0%}", f"{float(cfg['hold_cap']):.0%}"
src/ui/views/guide_view.py:165:<li><b>Near the high:</b> the close at or above {high_pct:.0%} of its 52-week high.</li>
src/ui/views/guide_view.py:191:<li><b>Caps:</b> a new buy is {stock_cap:.0%} of the account as it stood at the last reset (a little more
src/ui/views/guide_view.py:192:than {stock_cap:.0%} of today's if the book has fallen since) and no NSE sector is above
src/ui/views/guide_view.py:193:{sector_cap:.0%} of the book at a rebalance, so at most {per_industry} of the {top_n} from one sector; the
src/ui/views/guide_view.py:195:is kept is trimmed only above {hold_cap}, not back to {stock_cap:.0%} (see Weighting), so a holding whose price
src/ui/views/guide_view.py:214:<p>No sector is above {sector_cap:.0%} after a rebalance. In the test behind
src/ui/views/qualified_view.py:59:            f"They are a close above the 50D EMA and within {1 - high_pct:.0%} of the 52-week high.")
src/ui/views/ranking_view.py:861:    return {"gap": f"{1 - cfg['high_pct']:.0%}", "buy": cfg["top_n"], "keep": cfg["buffer_n"],
```

## `:\+\.[0-9]%\}` (26 hits)
```
research/evaluate_recent_horizons.py:478:        f"the three profiles, EW returned {ew_ret:+.2%} at {ew_vol:.2%} "
research/evaluate_recent_horizons.py:480:        f"{ew_sortino:+.2f}; IV returned {iv_ret:+.2%} at {iv_vol:.2%} for "
scripts/reconcile_report.py:181:                f"{c:+.2%}" if pd.notna(c) else "—" for c in cells) + " |")
scripts/reconcile_report.py:188:            lines.append(f"| {r.symbol} | {pd.Timestamp(r.date).date()} | {r.shift:+.2%} | {act} |")
scripts/replay_frozen_month.py:109:    print(f"PASS  {meta['system']} {meta['month']}: strategy {meta['results']['strategy']:+.6%}, "
scripts/update_track_record.py:127:                     f" -> {exposure:.0%} invested, {'n/a' if ret is None else f'{ret:+.2%}'}")
scripts/update_track_record.py:441:                f"{name} {row[f'{name}_stored']:+.2%} → "
scripts/update_track_record.py:442:                f"{row[f'{name}_recomputed']:+.2%} "
scripts/update_track_record.py:443:                f"(Δ {row[f'{name}_drift']:+.2%})"
scripts/update_track_record.py:511:        print(f"  + {key}  strategy {e['strategy']:+.2%}"
scripts/update_track_record.py:512:              + (f"  bench {b:+.2%}  alpha {e['alpha']:+.2%}" if b is not None else ""))
scripts/update_track_record.py:547:          f"{s['first']} → {s['last']}, total {s['total_return']:+.2%}")
src/loaders/nse_prices.py:404:        return f"price moves {jump:+.0%} across the join"
src/loaders/ss_prices.py:216:            return f"latest session moved {move:+.1%}"
src/ui/theme.py:65:    "3M Return": "{:+.1%}",
src/ui/theme.py:66:    "6M Return": "{:+.1%}",
src/ui/theme.py:67:    "1M Return": "{:+.1%}",
src/ui/theme.py:68:    "6M Net Return": "{:+.1%}",
src/ui/theme.py:69:    "6M Alpha": "{:+.1%}",
src/ui/theme.py:70:    "Return %": "{:+.1%}",
src/ui/theme.py:71:    "MTD %": "{:+.1%}",
src/ui/theme.py:72:    "Strategy Net": "{:+.1%}",
src/ui/theme.py:73:    "Benchmark": "{:+.1%}",
src/ui/theme.py:74:    "Outperform": "{:+.1%}",
src/ui/theme.py:75:    "CAGR": "{:+.1%}",
src/ui/theme.py:112:    "Alpha": "{:+.1%}",
```

## `\* ?100` (339 hits)
```
app.py:271:sector_cap = resolve("cfg_sc", round(DEFAULT_SECTOR_CAP * 100), lo=15, hi=50) / 100.0
app.py:272:stock_cap = resolve("cfg_stc", round(DEFAULT_STOCK_CAP * 100), lo=2, hi=15) / 100.0
app.py:1342:pct_above_ema = (above_ema / total_stocks * 100) if total_stocks > 0 else 0.0
scripts/audit_page_bench.py:78:    page.wait_for_selector('[data-testid="stApp"]', timeout=PAGE_TIMEOUT_S * 1000)
scripts/audit_page_bench.py:142:                    page.goto(url, timeout=PAGE_TIMEOUT_S * 1000)
scripts/build_backtest_reference.py:151:    gap = abs(out["after_tax"]["replay_before_tax"] - out["rows"]["as_tested"]) * 100
scripts/canonical_parity_check.py:282:                             if r["status"] != "accepted"), default=0) * 100,
scripts/canonical_parity_check.py:328:        if (w.max() > stock_cap * 100 + TOL_PCT
scripts/canonical_parity_check.py:329:                or by_ind.max() > TRACK_RECORD_CONFIG["sector_cap"] * 100 + TOL_PCT
scripts/canonical_parity_check.py:353:        wdiff = float(((plan.weights * 100).reindex(lb.index) - pd.to_numeric(lb["Weight %"])).abs().max())
scripts/canonical_parity_check.py:358:        weights_ok = (float(pd.to_numeric(lb["Weight %"]).max()) <= TRACK_RECORD_CONFIG["hold_cap"] * 100 + TOL_PCT
scripts/production_qa.py:1210:            page.goto(base + path, wait_until="domcontentloaded", timeout=int(PAGE_TIMEOUT_S * 1000))
scripts/research/backtest_mockup_numbers.py:187:    wk = both.resample("W-FRI").last().dropna() / both.iloc[0] * 100   # 100 at the first fill
scripts/research/backtest_mockup_numbers.py:191:                      round(float(dd[d]) * 100, 2), round(float(bdd[d]) * 100, 2)] for d, r in wk.iterrows()]
scripts/research/decile_split.py:85:            row[name] = float(ret[names].mean()) * 100 if len(names) else np.nan
scripts/research/decile_split.py:118:            "12m lead negative %": (lead12 < 0).mean() * 100,
scripts/research/decile_split.py:120:            "same sign as the book %": (np.sign(both.iloc[:, 0]) == np.sign(both.iloc[:, 1])).mean() * 100,
scripts/research/dividend_gap.py:103:        "book small %": {y: v["small"] * 100 for y, v in book.items()},
scripts/research/dividend_gap.py:104:        "book large %": {y: v["large"] * 100 for y, v in book.items()},
scripts/research/dividend_gap.py:105:        "members small %": {y: v["small"] * 100 for y, v in members.items()},
scripts/research/dividend_gap.py:106:        "members large %": {y: v["large"] * 100 for y, v in members.items()},
scripts/research/exit_diagnostics.py:48:                     "book fall %": depth * 100, "Nifty 500 same days %": (bench[t] / bench[p] - 1) * 100,
scripts/research/exit_diagnostics.py:49:                     "book minus index, pts": depth * 100 - (bench[t] / bench[p] - 1) * 100})
scripts/research/exit_diagnostics.py:71:    m = eq.resample("ME").last().pct_change().dropna() * 100
scripts/research/exit_diagnostics.py:72:    bm = b.resample("ME").last().pct_change().reindex(m.index) * 100
scripts/research/exit_diagnostics.py:98:            rec[n] = (sold - kept) * 100
scripts/research/exit_diagnostics.py:129:                    rows.append({"kind": kind, "threshold": f"{int(thr * 100)}%", "rest": rest * 100,
scripts/research/exit_diagnostics.py:130:                                 "vs others": (rest - np.nanmean(others)) * 100, "days left": len(rel) - 1 - t})
scripts/research/exit_diagnostics.py:137:    out["rose %"] = d3.groupby(["kind", "threshold"])["rest"].apply(lambda x: (x > 0).mean() * 100)
scripts/research/exit_diagnostics.py:149:            rows.append({"rank": int(mm.group(1)), "ret": (pf[r["Symbol"]].iloc[j] / pf[r["Symbol"]].iloc[i] - 1) * 100,
scripts/research/exit_grid.py:69:        yr[base_name] = (yc - ya) * 100
scripts/research/exit_universes.py:42:    return ((e.iloc[-1] / e.iloc[0]) ** (365.25 / (e.index[-1] - e.index[0]).days) - 1) * 100
scripts/research/exit_universes.py:50:            "worst fall %": drawdown(e).min() * 100, "turnover %/mo": res["stats"]["avg_turnover"]}
scripts/research/fixed_buys.py:66:    return {"total %": (eq.iloc[-1] / eq.iloc[0] - 1) * 100,
scripts/research/fixed_buys.py:67:            "a year %": ((eq.iloc[-1] / eq.iloc[0]) ** (1 / yrs) - 1) * 100,
scripts/research/fixed_buys.py:68:            "volatility %": d.std(ddof=0) * np.sqrt(252) * 100,
scripts/research/fixed_buys.py:69:            "worst drawdown %": max_drawdown(eq) * 100}, m
scripts/research/fixed_buys.py:85:                s["avg cash after buys %"] = float(np.mean(CASH)) * 100
scripts/research/fixed_buys.py:86:                s["max cash after buys %"] = float(np.max(CASH)) * 100
scripts/research/fixed_buys.py:92:    yr = pd.DataFrame({n: (1 + m).groupby(m.index.year).prod() - 1 for n, m in h.items()}) * 100
scripts/research/fixed_buys.py:98:    r = pd.DataFrame({"recorded": {k: v["strategy"] * 100 for k, v in rec.items()},
scripts/research/fixed_buys.py:99:                      **{n: (months[("record", n)] * 100).set_axis(months[("record", n)].index.strftime("%Y-%m"))
scripts/research/indicator_screen.py:210:        w = sp_df[n].dropna() * 100
scripts/research/indicator_screen.py:215:                    "good third minus bad third, %/mo": w.mean(), "months IC>0 %": (s > 0).mean() * 100})
scripts/research/let_winners_run.py:60:    out = {"total %": (eq.iloc[-1] / eq.iloc[0] - 1) * 100, "a year %": ((eq.iloc[-1] / eq.iloc[0]) ** (1 / yrs) - 1) * 100,
scripts/research/let_winners_run.py:61:           "volatility %": daily.std(ddof=0) * np.sqrt(252) * 100, "worst drawdown %": dd.min() * 100,
scripts/research/let_winners_run.py:62:           "Nifty 500 total %": (b.iloc[-1] / b.iloc[0] - 1) * 100,
scripts/research/let_winners_run.py:83:    live = pd.Series({k: v["strategy"] * 100 for k, v in rec.items()})
scripts/research/let_winners_run.py:85:    t = pd.DataFrame({"recorded": live, "reset (rerun)": a.set_axis(a.index.strftime("%Y-%m")) * 100,
scripts/research/let_winners_run.py:86:                      f"run to {HOLD_CAP:.0%}": b.set_axis(b.index.strftime("%Y-%m")) * 100})
scripts/research/let_winners_run.py:91:                       "run": (1 + h_b / 1).groupby(h_b.index.year).prod() - 1}) * 100
scripts/research/long_only_momentum_health.py:50:        rows.append({"month": str(pd.Period(t1, freq="M")), "top": r[order.index[:k]].mean() * 100,
scripts/research/long_only_momentum_health.py:51:                     "bottom": r[order.index[-k:]].mean() * 100, "ew": r.mean() * 100})
scripts/research/loose_exit_checks.py:54:    return ((s.iloc[-1] / s.iloc[0]) ** (1 / y) - 1) * 100
scripts/research/loose_exit_checks.py:84:            conc.append({"date": d, "largest %": ind.iloc[0] * 100, "top 3 %": ind.iloc[:3].sum() * 100,
scripts/research/loose_exit_checks.py:86:                         "Other %": ind.get("Other", 0.0) * 100})
scripts/research/loose_exit_checks.py:108:           "max drawdown %": drawdown(eq).min() * 100, "turnover %/mo": res["stats"]["avg_turnover"],
scripts/research/loose_exit_checks.py:109:           "replay pre-tax %": ((pre["value"] / CAPITAL) ** (1 / yrs) - 1) * 100,
scripts/research/loose_exit_checks.py:110:           "after tax paid %": ((post["value"] / CAPITAL) ** (1 / yrs) - 1) * 100,
scripts/research/loose_exit_checks.py:111:           "after tax, sold at end %": ((post["after_liquidation"] / CAPITAL) ** (1 / yrs) - 1) * 100,
scripts/research/loose_exit_checks.py:115:                "industries held": c["industries"].mean(), "largest is Other, % of months": c["largest is Other"].mean() * 100,
scripts/research/rebalance_rules_after_tax.py:196:    return ((v1 / v0) ** (1 / years) - 1) * 100
scripts/research/rebalance_rules_after_tax.py:219:                "worst drawdown %": max_drawdown(eq) * 100,
scripts/research/rebalance_rules_after_tax.py:220:                "volatility %": eq.pct_change().dropna().std(ddof=0) * np.sqrt(252) * 100,
scripts/research/regime_audit.py:81:    diff = mdf.sub(mdf["baseline"], axis=0).drop(columns="baseline") * 100
scripts/research/regime_audit.py:94:                             "hit %": (x > 0).mean() * 100, "h1": x[x.index < mid].mean(), "h2": x[x.index >= mid].mean()})
scripts/research/regime_audit.py:108:            d = mdf.loc[g.index] * 100
scripts/research/regime_audit.py:120:    ytab = (yr.sub(yr["baseline"], axis=0).drop(columns="baseline") * 100)
scripts/research/regime_audit.py:123:    show.insert(0, "baseline %", yr["baseline"] * 100)
scripts/research/regime_audit.py:124:    show.insert(0, "Nifty 500 %", bmy.reindex(show.index) * 100)
scripts/research/rs_daily_exit.py:132:        sd_y = d.std(ddof=0) * np.sqrt(12) * 100
scripts/research/rs_supertrend.py:117:        return ((s.iloc[-1] / s.iloc[0]) ** (1 / y) - 1) * 100
scripts/research/rs_supertrend.py:119:            "worst fall %": drawdown(eq).min() * 100}
scripts/research/score_skip_engine.py:76:    out["years"] = {str(d.year): round(float(v) * 100, 1) for d, v in yr.items()}
scripts/research/score_skip_sim.py:29:    yr[skip] = (y.to_numpy()*100).round(1)
scripts/research_regime_sweep.py:111:            f"_h{round(c['high'] * 100)}_{c['score']}")
scripts/s198_measure.py:395:           "bench_a_year": _r(s.bench_a_year), "lead_pts": _r(None if s.lead is None else s.lead * 100, 2),
scripts/s198_measure.py:434:    return "–" if v is None else f"{v * 100:+.{d}f}%"
scripts/s226_measure.py:118:    w = pd.DataFrame({"Today %": a.weights.reindex(names).fillna(0.0) * 100,
scripts/s226_measure.py:119:                      "NSE %": b.weights.reindex(names).fillna(0.0) * 100})
scripts/screener_bootstrap_10y.py:95:            f"{coverage.loc[d] / closes.shape[1] * 100:5.1f}%"
scripts/screener_earnings.py:219:    agg = (sum(n for _, n, _ in pairs) / total - 1) * 100 if pairs and total > 0 else None
scripts/screener_earnings.py:220:    gs = [(n / b - 1) * 100 for _, n, b in pairs if b > 0]
scripts/screener_earnings.py:221:    top = sorted(((s, n, b, (n - b) / total * 100) for s, n, b in pairs if total > 0), key=lambda r: -abs(r[3]))[:5]
scripts/screener_earnings_measure.py:264:    agg = (sum(n for _, n, _ in pairs) / total_base - 1) * 100 if pairs and total_base > 0 else None
scripts/screener_earnings_measure.py:265:    growths = [(n / b - 1) * 100 for _, n, b in pairs if b > 0]
scripts/screener_earnings_measure.py:266:    contrib = sorted(((s, n, b, (n - b) / total_base * 100) for s, n, b in pairs if total_base > 0),
scripts/sectors_mockup_figures.py:101:    return None if v is None else v * 100
scripts/sectors_mockup_figures.py:110:    return float(s.iloc[-1] / year.max() - 1) * 100
scripts/sectors_mockup_figures.py:248:            row[lab] = r2(((p > e) & obs).sum() / max(int(obs.sum()), 1) * 100, 0)
scripts/sectors_mockup_figures.py:256:    inside = [{"name": r.Industry, "stocks": int(r.Stocks), "med3": r2(r["3M Return"] * 100), "med6": r2(r["6M Return"] * 100),
scripts/sectors_mockup_figures.py:257:               "ema50": r2(r["EMA %"] * 100, 0), "near": r2(r["Near %"] * 100, 0), "pass": int(r["Pass"]),
scripts/sectors_mockup_figures.py:267:               "r1": r2(r["1M Return"] * 100), "r3": r2(r["3M Return"] * 100), "r6": r2(r["6M Return"] * 100),
scripts/sectors_mockup_figures.py:275:    map_rows = [{"name": r.Sector, "stocks": int(r.Stocks), "x0": r2(r.x_then * 100), "x1": r2(r.x_now * 100),
scripts/sectors_mockup_figures.py:276:                 "y0": r2(r.y_then * 100), "y1": r2(r.y_now * 100), "above0": int(r.above_then), "obs0": int(r.obs_then),
scripts/sectors_mockup_figures.py:277:                 "above1": int(r.above_now), "obs1": int(r.obs_now), "ret": r2(r.ret_now * 100, 2),
scripts/sectors_mockup_figures.py:278:                 "bench": r2(r.bench_now * 100, 2), "leaders": [[s, r2(v * 100)] for s, v in r.Leaders]}
scripts/sync_screener.py:392:              f"{cov.loc[d] / c.shape[1] * 100:5.1f}%")
src/engine/backtest_export.py:104:    return f"{x * 100:.{digits}f}%"
src/engine/backtest_export.py:148:        "Price return %": (pd.to_numeric(t["Return %"], errors="coerce") * 100).round(2),
src/engine/backtest_page.py:249:        rel = s / base * 100
src/engine/backtest_page.py:252:            dd.loc[valid.index] = drawdown(valid) * 100
src/engine/backtester.py:365:        return f"Failed 52W High Filter (< {high_pct*100:.0f}%)"
src/engine/backtester.py:367:        return f"Failed ATH Filter (< {(ath_pct or 0)*100:.0f}% of all-time high)"
src/engine/backtester.py:1583:            w_val = float(wts.get(s, 0.0)) * 100
src/engine/backtester.py:1611:            w_val = float(wts.get(s, 0.0)) * 100
src/engine/backtester.py:1697:                    "Turnover %": turnover_period * 100,
src/engine/backtester.py:1698:                    "Cost Drag %": friction_drag * 100,
src/engine/backtester.py:1961:                    "entry_weight": float(new_wts.get(s, 0.0)) * 100,
src/engine/backtester.py:1975:                        "Weight %": float(new_wts.get(s, 0.0)) * 100,
src/engine/backtester.py:1994:                        "Weight %": float(new_wts.get(s, 0.0)) * 100,
src/engine/backtester.py:2045:                "Entry Weight %": float(pos.get("entry_weight", book_wts.get(s, 0.0) * 100.0)),
src/engine/backtester.py:2052:                "Weight %": float(book_wts.get(s, 0.0)) * 100,
src/engine/breadth.py:89:        results[label] = above.iloc[-lookback:].mean(axis=1) * 100
src/engine/breadth.py:139:            "% New Highs": (daily_highs / n_stocks.replace(0, np.nan) * 100).round(2).fillna(0),
src/engine/breadth.py:140:            "% New Lows": (daily_lows / n_stocks.replace(0, np.nan) * 100).round(2).fillna(0),
src/engine/dashboard_insights.py:63:    return (b / a - 1) * 100
src/engine/dashboard_insights.py:109:    return me.pct_change().dropna() * 100
src/engine/dashboard_insights.py:158:        rows.append((p, float(s) * 100, m))
src/engine/dashboard_insights.py:165:    book_ytd = (float(np.prod([1 + b / 100 for _, b, _ in rows])) - 1) * 100 if rows else None
src/engine/dashboard_insights.py:192:        return (top - idx) * 100
src/engine/dashboard_insights.py:247:    return float((h < value).mean() * 100), f"{h.index[0]:%b %Y}"
src/engine/dashboard_insights.py:387:    b_m = b[["nifty500", "nifty50"]].groupby(b.index.to_period("M")).last().pct_change() * 100
src/engine/dashboard_insights.py:406:        float((hi["lead_next"] > 0).mean() * 100), float((lo["lead_next"] > 0).mean() * 100),
src/engine/dashboard_insights.py:557:        r = ((mq.last_close_in_week(px, d1) / mq.last_close_in_week(px, d0) - 1) * 100).dropna() \
src/engine/dashboard_insights.py:560:        out["equal_weight"].append(None if e_ is None else e_ * 100)
src/engine/dashboard_insights.py:562:        out["beat_share"].append(float((r > mk).mean() * 100) if len(r) and mk is not None else None)
src/engine/dashboard_insights.py:583:    return flows.mtd / market_value_cr * 100, flows.before / market_value_cr * 100
src/engine/dashboard_insights.py:644:    dd = metrics.drawdown(rel) * 100
src/engine/earnings_review.py:201:    return (float(now) / float(base) - 1) * 100
src/engine/exit_watch.py:133:                close.append(f"can fall {_fixed(ema_c * 100)}% before it reaches its 50D EMA")
src/engine/exit_watch.py:136:                close.append(f"can fall {_fixed(hi_c * 100)}% before it reaches the −{(1 - rules.high_pct):.0%} line "
src/engine/exit_watch.py:174:            out.append((float(v), rule, f"{float(v) * 100:.1f}%"))
src/engine/indices_page.py:93:    return float(s.iloc[-1] / s[a] - 1) * 100
src/engine/indices_page.py:99:    return float((h < value).mean() * 100) if len(h) else float("nan")
src/engine/indices_page.py:204:    return float(fs[fb] / fs[fa] - ps[pb] / ps[pa]) * 100
src/engine/indices_page.py:218:        from_peak = metrics.drawdown(rel) * 100
src/engine/indices_page.py:269:            rows[y] = (float(yy.iloc[-1] / s[a] - 1) * 100, metrics.max_drawdown(path) * 100)
src/engine/indices_page.py:317:        hi = None if r[12] is None else float(s.iloc[-1] / year.max() - 1) * 100
src/engine/market_questions.py:145:    pct = float((s <= now).mean() * 100)
src/engine/market_questions.py:202:    share = (prices > ema).where(observed).astype(float).mean(axis=1) * 100
src/engine/market_questions.py:233:    out["net"] = ((out["highs"] - out["lows"]) / out["can"].replace(0, np.nan) * 100).where(_enough(out["can"]))
src/engine/market_questions.py:256:    return ((made_hi.sum(axis=1) - made_lo.sum(axis=1)) / n * 100).where(_enough(counts))
src/engine/market_questions.py:315:    return float((r > rb).mean() * 100), float((r.median() - rb) * 100)
src/engine/market_questions.py:405:    return (float(month_ends.iloc[-1]) / avg - 1) * 100
src/engine/market_questions.py:427:    return (float(s.iloc[-1]) / avg - 1) * 100
src/engine/market_questions.py:465:    return (float(s.loc[t]) / float(ema.loc[t]) - 1) * 100
src/engine/market_questions.py:476:    return (float(s.iloc[-1]) / float(s.max()) - 1) * 100
src/engine/market_questions.py:483:    return ((m / m.rolling(10).mean() - 1) * 100).dropna()
src/engine/market_questions.py:488:    return ((s / s.ewm(span=span, min_periods=int(span * 0.8)).mean() - 1) * 100).dropna()
src/engine/market_questions.py:504:            out[i] = (v[i] / v[a:i + 1].max() - 1) * 100
src/engine/market_questions.py:584:    return (float(s.loc[t1] / s.loc[t0]) - float(b.loc[b1] / b.loc[b0])) * 100
src/engine/momentum.py:106:    return (nan_per_col / n_rows.clip(lower=1) * 100).round(1)
src/engine/momentum.py:263:        atr_pct = (latest_atr / latest_close.replace(0, np.nan)) * 100
src/engine/momentum.py:304:        return (pos / total * 100).round(1)
src/engine/momentum.py:342:        pct_ema_s = ((latest_close - ema_50) / ema_50.replace(0, np.nan) * 100).where(
src/engine/momentum.py:369:        pct_high = ((latest_close - high_52w) / high_52w.replace(0, np.nan)) * 100
src/engine/momentum.py:392:        pct_ath = ((latest_close - ath) / ath.replace(0, np.nan)) * 100
src/engine/momentum.py:440:            dd = ((period_close - roll_max) / roll_max.replace(0, np.nan)).min() * 100
src/engine/momentum_health.py:83:        top = float(ret[order.index[:k]].mean()) * 100
src/engine/momentum_health.py:84:        bottom = float(ret[order.index[-k:]].mean()) * 100
src/engine/momentum_health.py:90:        top50 = float(ret[order.index[:half]].mean()) * 100
src/engine/momentum_health.py:91:        d2 = float(ret[order.index[half:k]].mean()) * 100 if k > half else float("nan")
src/engine/momentum_health.py:94:        ew = float(ret[scored.index].mean()) * 100
src/engine/momentum_health.py:161:        "percentile": float((t12 <= now).mean() * 100),
src/engine/momentum_health.py:203:                     "pct": float((gap <= gap.iloc[-1]).mean() * 100), "reference": bench == "bottom", "series": hist})
src/engine/parity_audit.py:157:                f"{name} {row[f'{name}_drift'] * 100:+.3f} pp"
src/engine/peer_index.py:89:    return (r - m) * 100
src/engine/peer_index.py:100:    return (r - b) * 100
src/engine/pit_breadth.py:92:                        "% New Highs": (hi / den * 100).round(2).fillna(0),
src/engine/pit_breadth.py:93:                        "% New Lows": (lo / den * 100).round(2).fillna(0),
src/engine/portfolio.py:130:            n, num_sec, capacity, eff_stock_cap * 100, eff_sector_cap * 100,
src/engine/portfolio.py:204:            eff_stock_cap * 100, eff_sector_cap * 100,
src/engine/portfolio.py:295:        tbl = pd.DataFrame({"Symbol": s.index, "Weight %": (s.values * 100).round(2)})
src/engine/portfolio_history.py:57:    out = pd.DataFrame({"portfolio": me.pct_change() * 100, "nifty500": bm.pct_change() * 100}).dropna()
src/engine/portfolio_report.py:44:    return float((b.iloc[-1] / a.iloc[-1] - 1) * 100)
src/engine/portfolio_report.py:95:        out.append(("A year, since start", float((total ** (1 / yrs) - 1) * 100),
src/engine/portfolio_report.py:96:                    None if mt is None else float(((1 + mt / 100) ** (1 / yrs) - 1) * 100), None))
src/engine/portfolio_report.py:124:    return Fall(now=float(dd.iloc[-1] * 100), peak_now=v.loc[:v.index[-1]].idxmax(), worst=float(dd.min() * 100),
src/engine/portfolio_report.py:126:                worst_day=float(r.min() * 100), worst_day_on=r.idxmin())
src/engine/portfolio_report.py:136:    return float(dd.iloc[i] * 100), i - 1
src/engine/portfolio_report.py:141:    return drawdown(v) * 100
src/engine/portfolio_report.py:164:    return Risk(label, len(x), float(x.b.std(ddof=0) * np.sqrt(YEAR) * 100), float(x.m.std(ddof=0) * np.sqrt(YEAR) * 100),
src/engine/portfolio_report.py:165:                beta, float((x.b - x.m).std(ddof=0) * np.sqrt(YEAR) * 100))
src/engine/portfolio_report.py:198:    return float(up.b.mean() / up.m.mean() * 100), float(dn.b.mean() / dn.m.mean() * 100)
src/engine/portfolio_report.py:206:    x = pd.concat([_clean(book).pct_change(), _clean(market).pct_change()], axis=1, join="inner").dropna() * 100
src/engine/portfolio_report.py:222:    return float((np.prod([1 + x / 100 for x in v]) - 1) * 100) if v else None
src/engine/portfolio_report.py:286:    return float((value - 1) * 100)
src/engine/portfolio_report.py:343:                     int(xr) if pd.notna(xr) else None, float(t["Return %"]) * 100, int(t["Holding (Days)"]),
src/engine/sectors_page.py:53:    return None if v is None else v * 100
src/engine/sectors_page.py:65:    return float(s.iloc[-1] / year.max() - 1) * 100
src/engine/sectors_page.py:330:        return None if not obs.any() else float(((p > e) & obs).sum() / obs.sum() * 100)
src/engine/sectors_page.py:353:                "x0": _r(r.x_then * 100), "x1": _r(r.x_now * 100), "y0": _r(r.y_then * 100), "y1": _r(r.y_now * 100),
src/engine/sectors_page.py:355:                "ret": _r(r.ret_now * 100, 2), "bench": _r(r.bench_now * 100, 2),
src/engine/sectors_page.py:356:                "leaders": [[str(s), _r(v * 100)] for s, v in r.Leaders]} for r in b.itertuples()]
src/engine/swap_evidence.py:98:    return SwapEvidence(len(b1), len(s1), float(np.mean(b1)) * 100, float(np.mean(s1)) * 100,
src/engine/swap_evidence.py:99:                        float(np.mean(b3)) * 100 if b3 else None, float(np.mean(s3)) * 100 if s3 else None,
src/engine/system_momentum.py:135:    return float(ret[top].mean() - ret[scored.index].mean()) * 100
src/engine/system_momentum.py:150:        return (top - bench) * 100
src/loaders/benchmark_indices.py:151:    j["diff_pct"] = (j["other"] / j["nse"] - 1).abs() * 100
src/loaders/benchmark_indices.py:168:    return (float(b.iloc[-1]) / float(a.iloc[-1]) - 1) * 100
src/loaders/price_loader.py:366:        dist = ((price - dma) / dma * 100) if dma > 0 else 0.0
src/loaders/ss_prices.py:175:        paise = np.round(out[col].astype(float) * 100)
src/loaders/ss_prices.py:176:        if (np.abs(out[col].astype(float) * 100 - paise) > 1e-4).any():
src/ui/components.py:197:        {"" if near_high is None else f'<div class="mkt-item"><span class="mkt-label" title="Within 20% of the 52-week high">Near 52W high</span><strong>{n
src/ui/export.py:35:            out[col] = pd.to_numeric(out[col], errors="coerce") * 100
src/ui/formats.py:63:    """v as a percent, exactly: 0.0245 -> Decimal("2.45"), where 0.0245 * 100 is 2.4499999999999997."""
src/ui/formats.py:64:    return Decimal(repr(float(v))) * 100 if fraction else v
src/ui/lw_chart.py:197:                data = [(r[0], r[-1] / base * 100) for r in data] if base else data
src/ui/lw_chart.py:281:    if(s.rebase&&d.length){const b=d[0].value;if(b)d=d.map(r=>Object.assign({},r,{value:r.value/b*100}));}
src/ui/lw_chart.py:303:  if(typeof t==='number')return new Date(t*1000);
src/ui/page_kit.py:214:        w = 0.0 if scale <= 0 else max(0.0, min(100.0, value / scale * 100))
src/ui/rule_settings.py:31:    "cfg_r_52w": (round((1 - float(_CFG["high_pct"])) * 100, 1), 0.5, 95.0),
src/ui/rule_settings.py:49:    "high_pct": ("cfg_r_52w", lambda x: round((1 - float(x)) * 100, 1)),
src/ui/screener_table.py:62:NEAR_HIGH_GAP_PCT = int(_fmt.half_up((1 - float(_TR_CFG["high_pct"])) * 100))
src/ui/screener_table.py:365:    r3_txt = "–" if r3 is None else f"{'+' if r3 > 0 else '−' if r3 < 0 else ''}{abs(r3) * 100:.1f}%"
src/ui/stock_chart.py:271:    return ratio / ratio.iloc[0] * 100
src/ui/stock_lines.py:186:        line = formats.moved(r12 * 100)
src/ui/stock_lines.py:191:            m = formats.moved(market12 * 100)
src/ui/stock_lines.py:317:        return round(max(0.0, min(100.0, (v - self.low) / (self.high - self.low) * 100)), 1)
src/ui/stock_lines.py:346:    gap = round((1 - high_pct) * 100)
src/ui/stock_lines.py:393:                   (num(a.get("High cushion")), f"the −{round((1 - high_pct) * 100)}% line")]
src/ui/stock_lines.py:558:    hi = max([abs(w.ret) * 100 for w in ws if w.ret is not None]
src/ui/stock_lines.py:559:             + [abs(w.market) * 100 for w in ws if w.market is not None] + [1.0])
src/ui/stock_lines.py:560:    neg = max([-w.ret * 100 for w in ws if w.ret is not None and w.ret < 0]
src/ui/stock_lines.py:561:              + [-w.market * 100 for w in ws if w.market is not None and w.market < 0] + [0.0])
src/ui/stock_lines.py:562:    pos = max([w.ret * 100 for w in ws if w.ret is not None and w.ret > 0]
src/ui/stock_lines.py:563:              + [w.market * 100 for w in ws if w.market is not None and w.market > 0] + [0.0])
src/ui/stock_lines.py:573:    neg = max([-w.ret * 100 for w in ws if w.ret is not None and w.ret < 0]
src/ui/stock_lines.py:574:              + [-w.market * 100 for w in ws if w.market is not None and w.market < 0] + [0.0])
src/ui/stock_lines.py:575:    pos = max([w.ret * 100 for w in ws if w.ret is not None and w.ret > 0]
src/ui/stock_lines.py:576:              + [w.market * 100 for w in ws if w.market is not None and w.market > 0] + [0.0])
src/ui/stock_lines.py:581:        v = 0.0 if w.ret is None else w.ret * 100 / step
src/ui/stock_lines.py:587:        mk = None if w.market is None else round(zero + w.market * 100 / step, 2)
src/ui/stock_lines.py:641:    pct = (r - 1) * 100
src/ui/theme.py:233:    # The backtest's live book stores the entry weight x 100 (backtester: w * 100);
src/ui/tokens.py:173:    pct = lambda v: f"{v / target['upm'] / scale * 100:.2f}%"  # noqa: E731
src/ui/tokens.py:174:    return {"size-adjust": f"{scale * 100:.2f}%", "ascent-override": pct(target["ascent"]),
src/ui/views/actions_page.py:208:    now = p.now_weights.groupby(p.now_weights.index.map(ind)).sum() * 100
src/ui/views/actions_page.py:209:    aft = p.weights.groupby(p.weights.index.map(ind)).sum() * 100
src/ui/views/actions_page.py:213:    sz = lambda w: w.groupby(w.index.map(lambda s: p.sizes.get(s, "Other"))).sum() * 100   # noqa: E731
src/ui/views/actions_page.py:222:        cash_now, cash_after = p.uninvested / p.value * 100, max(0.0, after_cash) / p.value * 100
src/ui/views/actions_page.py:224:        cash_now, cash_after = max(0.0, 100 - float(p.now_weights.sum()) * 100), max(0.0, 100 - float(p.weights.sum()) * 100)
src/ui/views/actions_page.py:249:                 f'<td class="dh-num {tone(None if ret is None else ret)}">{pct(None if ret is None else ret * 100)}</td>'
src/ui/views/actions_page.py:335:        m3 = pd.to_numeric(r["3M Return"].get(s), errors="coerce") * 100 if "3M Return" in r else np.nan
src/ui/views/actions_page.py:336:        m6 = pd.to_numeric(r["6M Return"].get(s), errors="coerce") * 100 if "6M Return" in r else np.nan
src/ui/views/actions_page.py:342:                 f'<td class="dh-num ac-wide">{b["w"] * 100:.1f}%</td>'
src/ui/views/actions_page.py:398:                 f'<td class="dh-num {"dh-watch" if pd.notna(ema) and ema < 0.03 else ""}">{"–" if pd.isna(ema) else f"{ema * 100:.1f}%"}</td>'
src/ui/views/actions_page.py:399:                 f'<td class="dh-num {"dh-watch" if pd.notna(hi) and hi < 0.03 else ""}">{"–" if pd.isna(hi) else f"{hi * 100:.1f}%"}</td>'
src/ui/views/actions_page.py:401:                 f'<td class="dh-num {tone(None if ret is None else ret)}">{pct(None if ret is None else ret * 100)}</td></tr>')
src/ui/views/actions_page.py:525:    out = [f"Each buy gets {_fmt.fixed(w * 100)}%, less than the {_fmt.fixed(float(size) * 100, 0)}% buy size.",
src/ui/views/actions_page.py:526:           f"The record does not trim a kept stock to make room, so the buys share the {_fmt.fixed(w * n_buys * 100)}% "
src/ui/views/backtest_view.py:118:    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else sg(v * 100, digits, "%").lstrip("+")
src/ui/views/backtest_view.py:122:    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else sg(v * 100, digits, "%")
src/ui/views/backtest_view.py:126:    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else sg(v * 100, digits, " pts")
src/ui/views/backtest_view.py:144:    if _fmt.reads_zero(v * 100, digits):
src/ui/views/backtest_view.py:146:    return f"{'ahead' if v > 0 else 'behind'} by {_num(v * 100, digits)}"
src/ui/views/backtest_view.py:378:                value=float(TRACK_RECORD_CONFIG["hold_cap"]) * 100, step=1.0, key="bt_hold_cap",
src/ui/views/backtest_view.py:492:             f"buy above its {s['ema_period']}D EMA", f"within {(1 - s['high_pct']) * 100:g}% of its 52-week high"]
src/ui/views/backtest_view.py:494:        items.append(f"within {(1 - s['ath_pct']) * 100:g}% of its all-time high")
src/ui/views/backtest_view.py:501:        items.append(f"sell beyond {(1 - s['exit_high_pct']) * 100:g}% below its 52-week high")
src/ui/views/backtest_view.py:503:        items.append(f"sell beyond {(1 - s['exit_ath_pct']) * 100:g}% below its all-time high")
src/ui/views/backtest_view.py:507:        items.append(f"six-monthly reset, winners run to {cap * 100:g}%")
src/ui/views/backtest_view.py:575:    if sm.lead is not None and round(sm.lead * 100, 1) == 0:
src/ui/views/backtest_view.py:579:              f'{abs(sm.lead) * 100:.1f} points a year</span>; it was ahead in {sm.ahead} of {sm.months} months.')
src/ui/views/backtest_view.py:623:                     + (f" The median month’s lead was {sg(sm.median_lead * 100, 2)} points." if sm.median_lead is not None else ""))
src/ui/views/backtest_view.py:762:    finite = [v * 100 for v in lead if np.isfinite(v)]
src/ui/views/backtest_view.py:772:        rows.append({"name": str(int(r["year"])), "sub": _span(r), "bar": None if not np.isfinite(ld) else round(ld * 100, 2),
src/ui/views/backtest_view.py:792:                     f'<span class="dh-down">{e(_num(lead[worst] * 100))} points behind</span>.')
src/ui/views/backtest_view.py:871:            bits.append(f'Tax costs the lead <span class="dh-down">{_num(tax_cost * 100)} points a year</span>.')
src/ui/views/backtest_view.py:873:            c, r_ = _num(cost_hit * 100), _num(rule_hit * 100)
src/ui/views/backtest_view.py:890:        hi_v = max(x[2] for x in items) * 100
src/ui/views/backtest_view.py:895:            row = {"name": name, "sub": sub, "bar": round(v * 100, 2), "vals": [_pc(v)], "cls": ["b" if base else ""],
src/ui/views/backtest_view.py:906:                "rows": rows, "lo": 0.0, "hi": hi, "step": step, "lines": [round(sm.bench_a_year * 100, 2)] if sm.bench_a_year else [],
src/ui/views/backtest_view.py:1056:            return f'<td class="dh-num">{float(v) * 100:.0f} bps</td>'
src/ui/views/config_view.py:452:        f'<span style="width:{w * 100:.2f}%;background:{c};color:{"var(--c-ink)" if i < 2 else "var(--c-white)"}">'
src/ui/views/config_view.py:520:    "cfg_sc": (round(DEFAULT_SECTOR_CAP * 100), 15, 50),
src/ui/views/config_view.py:521:    "cfg_stc": (round(DEFAULT_STOCK_CAP * 100), 2, 15),
src/ui/views/config_view.py:734:                    "Move": f"{_fmt.pct(_move * 100, fraction=False)}" if _move is not None else "–",
src/ui/views/dashboard_home_view.py:204:        return f"{sign}₹{round(a / 1000) * 1000:,.0f} Cr"
src/ui/views/dashboard_home_view.py:814:        pos = 0 if v is None or v <= 0 else min(v / 13 * 100, 100)
src/ui/views/dashboard_home_view.py:815:        neg = 0 if v is None or v >= 0 else min(-v / 13 * 100, 100)
src/ui/views/dashboard_home_view.py:823:        w = 0 if d is None else min(abs(d) / 1.5 * 100, 100)
src/ui/views/dashboard_home_view.py:987:           f"{f.as_of:%B} so far has bought back {_fmt.fixed(f.mtd / -f.before * 100, 0)}% of that selling"
src/ui/views/dashboard_home_view.py:1342:    book_mtd = None if book_mtd is None or not np.isfinite(book_mtd) else float(book_mtd) * 100
src/ui/views/dashboard_home_view.py:1344:    since = None if since is None or not np.isfinite(since) else float(since) * 100
src/ui/views/dashboard_home_view.py:1577:           "book": None if book is None else float(book) * 100,
src/ui/views/dashboard_home_view.py:1996:            me_on=None if cut is None or len(flows.monthly) < 2 else flows.monthly[-2][1] * 1000 >= cut)   # last whole month
src/ui/views/dashboard_home_view.py:2007:        q = pd.Series(pd.to_numeric(spreads["qualified"], errors="coerce").values * 100,
src/ui/views/dashboard_home_view.py:2011:            q.loc[pd.Timestamp(latest["date"])] = float(latest["qualified"]) * 100
src/ui/views/dashboard_home_view.py:2018:        live = [v * 100 for _, v in sorted((qualify_now or {}).items())]
src/ui/views/dashboard_home_view.py:2076:            m[TIER_SIZE[tier]] = m.get(TIER_SIZE[tier], 0.0) + float(share) * 100
src/ui/views/dashboard_home_view.py:2128:        return None if len(s) < 2 else (float(s.iloc[-1]) / float(s.iloc[-2]) - 1) * 100
src/ui/views/dashboard_home_view.py:2147:        rows_r.append(("Below its peak", sg(risk.drawdown * 100, unit="%"), ""))
src/ui/views/guide_view.py:83:    weights = " · ".join(f"{k} {float(v) * 100:.0f}%" for k, v in w.items())
src/ui/views/indices_view.py:763:    pe_pct = float((pe_new < pe_new.iloc[-1]).mean() * 100) if len(pe_new) > 250 else None
src/ui/views/market_questions_view.py:302:    x = lambda v: max(0.0, min(100.0, (v - lo) / span * 100))  # noqa: E731
src/ui/views/market_questions_view.py:527:    pct = float((hl["net"] <= r["net"]).mean() * 100)
src/ui/views/market_questions_view.py:573:            ret = (float(bench.loc[b1]) / float(bench.loc[y0]) - 1) * 100
src/ui/views/market_questions_view.py:647:            rel[size_name] = (s.loc[s0:] / float(s.loc[s0])) / (bb / float(b.loc[b0])) * 100
src/ui/views/market_questions_view.py:720:    pct = float((x["series"] < x["now"]).mean() * 100)
src/ui/views/market_view.py:254:                pct = float((_last[_obs] > _ma[_obs]).sum() / _obs.sum() * 100)
src/ui/views/portfolio_page.py:198:    return (w / w.sum() * 100).to_dict() if w.sum() > 0 else {}
src/ui/views/portfolio_page.py:251:        months = {pd.Period(k, "M"): float(v["strategy"]) * 100 for k, v in (led.get("months") or {}).items()
src/ui/views/portfolio_page.py:254:            months[pd.Period(lm["mtd_period"], "M")] = float(lm["strategy_mtd"]) * 100
src/ui/views/portfolio_page.py:291:                book[per] = float(r["Strategy Net"]) * 100
src/ui/views/portfolio_page.py:293:                n5[per] = float(r["Benchmark"]) * 100
src/ui/views/portfolio_page.py:380:    since = float(since) * 100 if since is not None and np.isfinite(since) else None
src/ui/views/portfolio_page.py:395:    day = {"book": float(eq.iloc[-1] / eq.iloc[-2] - 1) * 100 if len(eq) > 1 else None,
src/ui/views/portfolio_page.py:396:           "market": float(mk.iloc[-1] / mk.iloc[-2] - 1) * 100 if len(mk) > 1 and mk.index[-1] >= last else None}
src/ui/views/portfolio_page.py:436:    hc = int(round((1 - float(p.cfg.get("high_pct", 0.8))) * 100))
src/ui/views/portfolio_page.py:465:    foot = {"val": val, "w": float(sum(x["w"] for x in rows)), "day": (val / prev - 1) * 100 if prev else 0.0, "dayr": dayr,
src/ui/views/portfolio_page.py:466:            "pnl": float(sum(x["pnl"] for x in rows)), "since_fill": (val / rebal - 1) * 100 if rebal else 0.0,
src/ui/views/portfolio_page.py:559:                 f'<span class="pf-ibar"><i style="width:{v / top * 100:.1f}%"></i><b style="left:{m / top * 100:.1f}%"></b></span>'
src/ui/views/portfolio_page.py:627:        f'<td class="dh-num {tone((v or {}).get("strategy"))}">{pct(None if (v or {}).get("strategy") is None else v["strategy"] * 100)}</td>'
src/ui/views/portfolio_page.py:744:        return [None if pd.isna(v) else round(float(v) / b * 100, 2) for v in s]
src/ui/views/portfolio_page.py:747:    return {"dates": [f"{d:%Y-%m-%d}" for d in eq.index], "book": [round(float(v) / base * 100, 2) for v in eq],
src/ui/views/portfolio_page.py:957:              f"Sessions the book beat Nifty Total Market, {_fmt.fixed(beat / len(g) * 100, 0)}%", "", "")]
src/ui/views/portfolio_page.py:976:    closed["r"] = closed["Return %"].astype(float) * 100
src/ui/views/portfolio_page.py:980:    hc = int(round((1 - float(p.cfg.get("high_pct", 0.8))) * 100))
src/ui/views/portfolio_page.py:1034:    cells = [("Trades won", f"{s['wins'] / s['closed'] * 100:.0f}%", "dh-watch" if s["wins"] / s["closed"] < 0.5 else "dh-up",
src/ui/views/portfolio_view.py:172:        (out["Current Price"] / out["Entry Price"] - 1.0) * 100.0,
src/ui/views/portfolio_view.py:184:        total_value > 0, out["Current Value (₹)"] / total_value * 100.0, 0.0
src/ui/views/portfolio_view.py:214:            out["Day P&L (₹)"] / out["Previous Value (₹)"] * 100.0,
src/ui/views/qualified_view.py:71:    rows = [(str(k), float(v), f"{v} · {v / n * 100:.0f}%", False)
src/ui/views/qualified_view.py:76:        rows.append((f"{len(rest)} others", float(v), f"{v} · {v / n * 100:.0f}%", False))
src/ui/views/qualified_view.py:132:    return f"{who} hold {_fmt.fixed(share * 100, 0)}% of the list."
src/ui/views/ranking_view.py:1019:        v = round(float(v) * 100, 1)
src/ui/views/sector_view.py:714:    return _fmt.fixed((1 - cfg["high_pct"]) * 100, 0)
src/ui/views/sector_view.py:748:            v = {"ema50": float(ema_all.mean() * 100), "near": float(near_all.mean() * 100), "pass": int((ema_all & near_all).sum()),
src/ui/views/sector_view.py:749:                 "top50": 50, "med3": None if pd.isna(med_all) else float(med_all * 100)}
src/ui/views/sector_view.py:753:            v = {"ema50": r["EMA %"] * 100, "near": r["Near %"] * 100, "pass": int(r["Pass"]), "top50": int(r["Top 50"]),
src/ui/views/sector_view.py:754:                 "med3": None if pd.isna(r["3M Return"]) else float(r["3M Return"] * 100)}
src/ui/views/stock_view.py:327:              f'<div>−{round((1 - high_pct) * 100)}% line<b>{formats.price(ladder.line)}</b>filter line</div>'
src/ui/watchlist_lines.py:98:    return Lines(int(cfg["top_n"]), int(cfg["buffer_n"]), round((1 - float(cfg["high_pct"])) * 100))
static/dash_charts.js:26:  if (a >= 1000) return s + '₹' + (rnd(a/1000)*1000).toLocaleString('en-IN') + ' Cr';
static/dash_charts.js:210:    const p = Math.round(f * 100);
static/dash_charts.js:213:  const at = x => (x - o.lo) / (o.hi - o.lo) * 100;
static/dash_charts.js:259:    $('.seg-axis div', card).innerHTML = s.axis.map(t => `<span style="left:${(t - o.lo) / (o.hi - o.lo) * 100}%">${t > 0 ? '+' : t < 0 ? '−' : ''}${Mat
```

## `/ ?100\b` (45 hits)
```
app.py:271:sector_cap = resolve("cfg_sc", round(DEFAULT_SECTOR_CAP * 100), lo=15, hi=50) / 100.0
app.py:272:stock_cap = resolve("cfg_stc", round(DEFAULT_STOCK_CAP * 100), lo=2, hi=15) / 100.0
scripts/build_backtest_reference.py:144:        "rule": _r(rr.cagr(rr.CAPITAL, post["after_liquidation"], yrs) / 100),
scripts/build_backtest_reference.py:145:        "nifty_500": _r(rr.cagr(rr.CAPITAL, v_tax, iyrs) / 100),
scripts/build_backtest_reference.py:148:        "replay_before_tax": _r(rr.cagr(rr.CAPITAL, pre["value"], yrs) / 100),
scripts/research/crash_state_vs_portfolio.py:49:    cagr = (1 + pm["port"] / 100).prod() ** (12 / len(pm)) - 1
scripts/research/crash_state_vs_portfolio.py:50:    print(f"portfolio {cagr:.1%} a year; Nifty 500 {(1 + pm['n500'] / 100).prod() ** (12 / len(pm)) - 1:.1%}")
scripts/research/decile_split.py:92:    return (1.0 + x / 100.0).rolling(12).apply(np.prod, raw=True).sub(1.0).mul(100.0)
scripts/research/dividend_gap.py:87:        held = tb[tb["start"] == st].set_index("Symbol")["Weight %"].astype(float) / 100
scripts/research/exit_grid.py:5:Fixed BEFORE running: exit EMA 50 / 100 / 150 / 200 / 250 x keep within top 40 / 60 / 90 / 120, on the baseline and on
scripts/research/exit_rules.py:58:        w = g.set_index("Symbol")["Weight %"].reindex(syms).to_numpy() / 100
scripts/research/residual_momentum.py:63:    ff = ff.set_index("m")[["MF", "SMB", "HML", "RF"]] / 100
scripts/research/rs_daily_exit.py:55:        w = g.set_index("Symbol")["Weight %"].reindex(syms).to_numpy() / 100
scripts/research/rs_daily_exit_cash.py:36:        w = g.set_index("Symbol")["Weight %"].reindex(syms).to_numpy() / 100
scripts/s198_measure.py:424:    dd_ok = un_r["max_drawdown"] >= today_r["max_drawdown"] - PASS_RULE["max_dd_slack_pts"] / 100
scripts/screener_earnings.py:133:    rate = t / 100 if t is not None and not pd.isna(t) and 0 <= t <= 60 else 0.25
src/engine/actions.py:97:    w = pd.to_numeric(book.set_index("Symbol")["Weight %"], errors="coerce").fillna(0.0) / 100.0
src/engine/book_risk.py:109:        w = w / 100.0
src/engine/dashboard_insights.py:165:    book_ytd = (float(np.prod([1 + b / 100 for _, b, _ in rows])) - 1) * 100 if rows else None
src/engine/dashboard_insights.py:190:        top = float(np.prod(1 + rows["top"].astype(float) / 100) - 1)
src/engine/dashboard_insights.py:191:        idx = float(np.prod(1 + rows["nifty500"].astype(float) / 100) - 1)
src/engine/dashboard_insights.py:642:    rel = pd.Series(((1 + d["top"].to_numpy() / 100).cumprod() / (1 + d["nifty500"].to_numpy() / 100).cumprod()),
src/engine/exit_watch.py:103:        ema_c = np.nan if pd.isna(ema_pct) else 1 - 1 / (1 + ema_pct / 100)
src/engine/exit_watch.py:106:        hi_c = np.nan if pd.isna(hi_pct) else 1 - rules.high_pct / (1 + hi_pct / 100)
src/engine/momentum_health.py:192:        return (1.0 + d[c] / 100.0).rolling(12).apply(np.prod, raw=True).sub(1.0).mul(100.0)
src/engine/portfolio.py:42:    statistics to 100%/100%, and the "Current Holdings" book the Backtest tab
src/engine/portfolio_report.py:96:                    None if mt is None else float(((1 + mt / 100) ** (1 / yrs) - 1) * 100), None))
src/engine/portfolio_report.py:133:    v = pd.Series(np.concatenate([[1.0], np.cumprod([1 + m / 100 for m in monthly])]))
src/engine/portfolio_report.py:222:    return float((np.prod([1 + x / 100 for x in v]) - 1) * 100) if v else None
src/engine/portfolio_report.py:281:            part += w[name] / 100 * r / 100
src/engine/portfolio_report.py:282:            tot += w[name] / 100
src/engine/system_momentum.py:148:        top = float(np.prod(1 + rows["top"].astype(float) / 100) - 1)
src/engine/system_momentum.py:149:        bench = float(np.prod(1 + rows[BENCH_COLUMN].astype(float) / 100) - 1)
src/loaders/ss_prices.py:188:        out[col] = out[col].astype("float64") / 100.0
src/ui/stock_lines.py:322:    return None if cmp_v is None or e is None else cmp_v / (1 + e / 100)
src/ui/stock_lines.py:634:    r = rs_end / 100
src/ui/views/actions_page.py:478:            now_w = pd.to_numeric(series.table.set_index("Symbol")["Weight %"], errors="coerce").fillna(0) / 100
src/ui/views/actions_page.py:480:            now_w = pd.to_numeric(book.set_index("Symbol")["Weight %"], errors="coerce").fillna(0) / 100
src/ui/views/backtest_view.py:451:        return None if off is None else 1.0 - float(off) / 100.0
src/ui/views/backtest_view.py:462:        "hold_cap": float(hold_cap) / 100.0,
src/ui/views/portfolio_view.py:135:        w = out["Target Weight %"] / 100.0
src/ui/views/portfolio_view.py:145:            (base * out["Target Weight %"] / 100.0) / size_px.replace(0, np.nan)
src/ui/views/portfolio_view.py:149:            (out["Capital at Entry (₹)"] * out["Entry Weight %"] / 100.0)
static/dash_charts.js:557:    const X = v => L + (W - L - Rp) * (v + lim) / (2 * lim), Y = v => Tp + (H - Tp - B) * (100 - v) / 100;
static/lightweight-charts.standalone.production.js:7:!function(){"use strict";const t={title:"",visible:!0,hitTestTolerance:3,lastValueVisible:!0,priceLineVisible:!0,priceLineSourc
```

## `−|\\u2212` (77 hits)
```
research/compare_existing_vs_profile2.py:259:    md.append("| Δ (P2 − Existing) | " + " | ".join(f"{d:+.2f}" for d in delta) + " |")
scripts/_page_dates.mjs:47:  { where: /\/indices/, re: /^Latest · \d{1,2} \w+ 20\d\d\nNifty 50\n[+−-]?[\d.]+%\nNifty 500\n[+−-]?[\d.]+%\n/, todo: 'S171',
scripts/_page_dates.mjs:58:  { where: /\/(\?|$)/, re: /^Latest · \d{1,2} \w+ 20\d\d\nTop 50\n[+−-]?[\d.]+\nRanks 51–100/, todo: 'S239',
scripts/glossary_audit.mjs:82:const EXPLAINER = /pts = percentage points: 12% − 8% = 4 pts/g;
scripts/layout_audit.mjs:46:      if (side === 'left' && cells.length >= 3 && cells.filter(c => /^[−+\-#\d₹.,% ]+%?$/.test(txt(c))).length * 2 > cells.length)
scripts/number_format_audit.mjs:10://   4      a hyphen-minus used as a minus sign ("-3.2%" for "−3.2%")
scripts/number_format_audit.mjs:38:  '1 % with 2+ decimals': t => t.match(/[+−-]?\d+\.\d{2,}\s?%/g),
scripts/section_diff.mjs:51:  const mask = s => s.replace(/[−+-]?\d[\d,.]*/g, '#');
src/engine/exit_watch.py:135:                # "the −20% line" alone did not say of what (S203 cm.rule.5).
src/engine/exit_watch.py:136:                close.append(f"can fall {_fixed(hi_c * 100)}% before it reaches the −{(1 - rules.high_pct):.0%} line "
src/engine/exit_watch.py:171:                      ("High cushion", f"−{(1 - rules.high_pct):.0%} line")):
src/engine/market_questions.py:358:                 "+5 or more is broad, −5 or less is narrow", history=nnh),
src/engine/market_questions.py:360:                 "+3 points or more is broad, −3 or less is narrow", history=beat_gap),
src/engine/market_questions.py:451:    """A figure with its sign to one decimal, half up: "+2.3", "−1.9", "0.0"."""
src/engine/market_questions.py:454:    return f"{'+' if r > 0 else '−' if r < 0 else ''}{abs(r):.1f}"
src/engine/market_questions.py:624:                    f"({best_size[1]:+.1f} pts against {market_name})".replace("-", "−"))
src/engine/portfolio_report.py:11:  below its peak     value ÷ the highest close so far − 1, today
src/engine/portfolio_report.py:16:  tracking error     the spread of the daily gaps (book − market), × √250
src/loaders/screener_quarters.py:60:    cleaned = text.replace(",", "").replace("−", "-").strip()
src/ui/book_series.py:6:read the replay raw, so the Dashboard said "−8.1% below its peak" on 19 Nov
src/ui/book_series.py:7:when the book was −3.1%, and Actions sized new buys against the 30 Oct value.
src/ui/formats.py:8:  before the rupee symbol (−₹954, not ₹-954). Index levels are not rupees and
src/ui/formats.py:10:* Percentages carry one decimal and, where the sign is the point, a + or −.
src/ui/formats.py:12:  (glossary 12, owner 23 Nov 2026): ₹892.50 → ₹893, −2.45% → −2.5%. Python's
src/ui/formats.py:29:MINUS = "−"
src/ui/formats.py:68:    """A plain number to ``digits`` places, half away from zero, no sign added: "2.5", "−0.1"."""
src/ui/formats.py:74:    """Rounded first (half away from zero), then signed: "+2.3", "−1.9", "0.0"."""
src/ui/formats.py:109:    """₹ amount in Indian grouping: "₹28,27,942", "−₹954", "₹2,340.00"."""
src/ui/formats.py:182:PTS_NOTE = "pts = percentage points: 12% − 8% = 4 pts."   # where a reader first meets pts on a page (glossary 4)
src/ui/lw_chart.py:288:const sgn=(v,dp,plus)=>{const r=rnd(v,dp);return r>0?(plus?'+':''):r<0?'−':'';};
src/ui/screener_table.py:19:red below, and always carries a + or − so the colour is never the only cue. A
src/ui/screener_table.py:289:    # Signed from the ROUNDED value, so −0.04% is "0.0%" and not "−0.0%".
src/ui/screener_table.py:365:    r3_txt = "–" if r3 is None else f"{'+' if r3 > 0 else '−' if r3 < 0 else ''}{abs(r3) * 100:.1f}%"
src/ui/screener_table.py:453:                  (cell_title_ema(em), f"−{abs(em):.1f}%")),
src/ui/screener_table.py:456:                  f"−{abs(hi_v):.0f}%")),
src/ui/stock_lines.py:326:    """52W low (the calendar year of closes, as the 52W high is), the −20% line, 50D EMA, 52W high."""
src/ui/stock_lines.py:393:                   (num(a.get("High cushion")), f"the −{round((1 - high_pct) * 100)}% line")]
src/ui/theme.py:268:_PCT_TEXT = re.compile(r"[+−-]?\d[\d,]*(?:\.\d+)?%")
src/ui/theme.py:634:                # A percentage formatted upstream ("+3.4%", "−1.2%"): a figure,
src/ui/theme.py:637:                tone = "ret-pos" if t.startswith("+") else "ret-neg" if t.startswith(("−", "-")) else ""
src/ui/views/actions_page.py:291:    The words carry the sign: "beat … by −0.5 points" had no branch for a loss (dash.flow.8's fault)."""
src/ui/views/actions_page.py:370:            f"{RANK_SCALE:.0%} fall. “To 50D EMA” and “To −{gap} from 52W high” are how far the price can fall from "
src/ui/views/actions_page.py:407:                 f'<th scope="col" class="dh-num">To −{(1 - p.rules.high_pct):.0%} from 52W high</th>'
src/ui/views/backtest_view.py:620:        # The words carry the sign (S203 bt.lead.6): "led by −0.12" had no branch.
src/ui/views/config_view.py:588:     "max drawdown −36.8% against −38.7%; under the six-monthly reset +5.3 pts, and +5.1 to +5.3 pts after tax",
src/ui/views/config_view.py:604:     "+1.0 pts alone; across the 16 combinations tried +0.0 (2010-17 +0.7, 2018-26 −0.5)",
src/ui/views/config_view.py:608:     "+0.9 pts a year; with skip 5, −0.3", "Not run", "Not adopted"),
src/ui/views/config_view.py:612:     "+2.6 pts alone; on top of skip 5 +0.8, but −0.6 in 2018-26", "Not run",
src/ui/views/config_view.py:616:    ("Daily stop at −15%, from the buy or trailing", "Not a setting (the Backtest acts monthly)",
src/ui/views/config_view.py:617:     "−2.0 / −2.8 pts a year; max drawdown 3 pts shallower", "Not run", "Dropped: costs more than it saves"),
src/ui/views/config_view.py:619:     "As a buy or keep filter: nothing (it points the wrong way, t −2.3); as a daily sell: −8.5 to −12 pts a year "
src/ui/views/dashboard_home_view.py:165:        return t.replace("-", "−", 1) if t.startswith("-") else t
src/ui/views/dashboard_home_view.py:199:    sign = "+" if v > 0 else "−" if v < 0 else ""
src/ui/views/dashboard_home_view.py:891:    if f.mtd < 0:   # a selling month read "have bought −₹5,000 Cr"
src/ui/views/dashboard_home_view.py:1466:    # backtest replay alone ends at the last month-end and read −8.1% below the
src/ui/views/dashboard_home_view.py:1467:    # peak on 19 Nov when the book was −3.1%.
src/ui/views/dashboard_home_view.py:2240:.dh-how details[open] summary::before{content:"−"}
src/ui/views/guide_view.py:259:<dd>pts = percentage points: 12% − 8% = 4 pts. A gap between two returns is written in points, by subtraction:
src/ui/views/market_questions_view.py:470:    """S203 mk.ch.2: "Net new 52-week highs this week: +5.5% of stocks, against −2.0% 12 months ago."."""
src/ui/views/portfolio_page.py:476:    text = {"holdings": f"{len(rows)} holdings", "before": "before costs", "below": "below", "past_high": f"past −{hc}%",
src/ui/views/portfolio_page.py:530:                      f'color:{"var(--c-white)" if v >= 0.6 else "var(--c-ink)"}">{f"{round(float(v), 2) + 0.0:.2f}".replace("-", "−")}</td>')
src/ui/views/portfolio_page.py:826:                     "A drawdown is today’s value against the highest value before it: (value ÷ peak) − 1. The max drawdown is the "
src/ui/views/qualified_view.py:27:    This copy signed the unrounded value, so −0.04% printed "−0.0%" -- the
src/ui/views/ranking_view.py:1020:        return f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):.1f}%", ("pos" if v > 0 else "neg" if v < 0 else "")
src/ui/views/ranking_view.py:1029:            mv = "–" if moved is None else (f"+{moved}" if moved > 0 else f"−{abs(moved)}" if moved < 0 else "0")
src/ui/views/stock_view.py:327:              f'<div>−{round((1 - high_pct) * 100)}% line<b>{formats.price(ladder.line)}</b>filter line</div>'
src/ui/views/stock_view.py:330:    aria = (f"52W low {formats.price(ladder.low)}, −20% line {formats.price(ladder.line)}, 50D EMA "
src/ui/views/stock_view.py:404:        return formats.DASH if v is None else ("−" if v < 0 else "") + formats.indian_group(round(abs(v)))
static/dash_charts.js:17:const fx = (v, dp=1) => { const r = rnd(v, dp); return (r < 0 ? '−' : '') + Math.abs(r).toFixed(dp); };   // plain, true minus
static/dash_charts.js:18:const grp = (v, dp=0) => { const r = rnd(v, dp); return (r < 0 ? '−' : '') + Math.abs(r).toLocaleString('en-IN', {minimumFractionDigits: dp, maximumFract
static/dash_charts.js:21:const sg = (v,dp=1) => { if (v==null) return '–'; const r = rnd(v, dp); return (r>0?'+':r<0?'−':'') + Math.abs(r).toFixed(dp); };
static/dash_charts.js:24:const inr = v => { if (v==null) return '–'; const a = Math.abs(v), s = v>0?'+':v<0?'−':'';
static/dash_charts.js:65:    mk('text',{x:padL-6,y:Y(t)+4,'text-anchor':'end'},svg).textContent=String(o.yfmt(t)).replace('-','−'); }
static/dash_charts.js:109:    mk('text',{x:W-padR+8,y:Y(t)+4},svg).textContent=String(o.yfmt(t)).replace('-','−'); }
static/dash_charts.js:259:    $('.seg-axis div', card).innerHTML = s.axis.map(t => `<span style="left:${(t - o.lo) / (o.hi - o.lo) * 100}%">${t > 0 ? '+' : t < 0 ? '−' : ''}${Mat
static/dash_charts.js:359:  const el = $('.hold', card), inrf = v => (rnd(v) < 0 ? '−' : '') + '₹' + grp(Math.abs(v), 0);
static/lightweight-charts.standalone.production.js:7:!function(){"use strict";const t={title:"",visible:!0,hitTestTolerance:3,lastValueVisible:!0,priceLineVisible:!0,priceLineSourc
```

## `₹|Rs\.?|INR` (285 hits)
```
app.py:273:# The liquidity floor, ₹ Cr of 20-day average traded value; 0 when off.
app.py:792:        # stood beside 27 Nov prices, JLHL ₹8,430 Cr against NSE's ₹11,320 Cr (S236).
scripts/audit_limits.py:55:# confirm, so they stay unapplied: SETCO Rs 13 on 6 Feb 2026 (79% of the close, the price fell 5%)
scripts/audit_limits.py:56:# and PTC Rs 23 dated 8 Oct 2026 (NSE's yearly list has it on 10 Aug, applied there).
scripts/audit_limits.py:88:# is 0.95238, on the 5% line, so it flips between builds. NSE's action record: INTDIV Rs 6.75, ex
scripts/audit_limits.py:90:# dividends (MPSLTD Rs 50, XPROINDIA Rs 2.50, MANGLMCEM Rs 6: large_dividends.csv), which TejHQ
scripts/audit_limits.py:115:# (+1,055% across the change), both first in the file with the Nifty 1000 and > Rs 2,000 Cr lists
scripts/audit_long_prices.py:68:    30 Nov 2026 at x0.5, CCAVENUE's Re 1 -> Rs 10 consolidation of 13 Oct 2026 at
scripts/audit_raw_bars.py:23:   payout, not a loss: PFIZER's Rs 360 on 5 Dec 2013 (21% of the price) reads
scripts/audit_raw_bars.py:109:    # "Rht1:5@Prem-Rs100/Div-Rs2" (JMCPROJECT 2009): a rights premium is not a payout.
scripts/audit_raw_bars.py:112:    # Several amounts in one text ("Rs 12.50 + Special Rs 20"): add every one.
scripts/build_backtest_reference.py:15:    Rs 1.25 lakh, today's rates for every year, an investor with no other gains),
scripts/build_backtest_reference.py:149:        "rates": "STCG 20.8%, LTCG 13% above Rs 1.25 lakh, today's rates for every year",
scripts/build_extra_universe.py:104:          f"≥ ₹{xu.FLOOR_RUPEES / 1e7:,.0f} Cr outside the 750, in use from "
scripts/build_extra_universe.py:106:    print(f"  largest {listed['Symbol'].iloc[0]} ₹{listed['MarketCapCr'].iloc[0]:,.0f} Cr, "
scripts/build_extra_universe.py:107:          f"smallest {listed['Symbol'].iloc[-1]} ₹{listed['MarketCapCr'].iloc[-1]:,.0f} Cr")
scripts/build_nse_long_prices.py:18:    nse_long_value.parquet   traded value per session, in Rs crore (NSE's own
scripts/build_nse_long_prices.py:129:    """(adjusted closes, traded value in Rs Cr, report) for `keep`, from NSE's raw rows.
scripts/build_tejhq_actions.py:8:(SUPRAJIT's 2010 "Bon 1:1/Fv Spl Rs.5tore.1"). The long price file
scripts/check_long_against_screener.py:16:file and stay in Screener (FMGOETZE, 4 Sep 2026: -3.0% against -18.3%, a Rs 94 payout), and
scripts/collect_fii_dii.py:9:buy, sell, net in Rs crore, fetched_at). Refuses to write (exit 1) when a row's buy
scripts/collect_fii_dii.py:10:minus sell differs from its net by more than Rs 1 crore, a category is missing, or
scripts/collect_nse_dii.py:19:rows cover in full, banks + insurance + mutual funds disagree by more than Rs 1 crore:
scripts/collect_nse_dii.py:55:    """(trade date, buy, sell) for banks + insurance + mutual funds, Rs crore."""
scripts/glossary_audit.mjs:71:  '5 "crore" spelled out, or a lakh crore in thousands': t => t.match(/\bcrores?\b|₹\s?\d{1,2},\d\d,\d{3}(?:,\d{3})* ?Cr\b/gi),
scripts/investigate_raw.py:25:    ("S44 ANDHRAPAP (APPAPER in 2010) rights 3:11 at Rs 50, ex 23 Feb 2010", ["APPAPER", "ANDHRAPAP"], date(2010, 2, 12), date(2010, 3, 5)),
scripts/layout_audit.mjs:46:      if (side === 'left' && cells.length >= 3 && cells.filter(c => /^[−+\-#\d₹.,% ]+%?$/.test(txt(c))).length * 2 > cells.length)
scripts/link_crawl.mjs:57:const SYS_NAMES = [['Nifty 750', null], ['Nifty 1000', '1000'], ['> ₹2,000 Cr', 'nano'], ['Combined', 'combined']];
scripts/link_crawl.mjs:227:// The three stocks: RELIANCE, then one only the 1000 ranks and one only the > ₹2,000 Cr list ranks,
scripts/nsdl_fpi.py:17:equity sub-total net (Rs crore) and its US$ million. Refuses to write (exit 1)
scripts/nsdl_fpi.py:18:when a row's purchases minus sales differ from its net by more than Rs 1 crore,
scripts/nse_classification.py:17:Who is asked: the Nifty Total Market (750), the Nifty 1000, the > ₹2,000 Cr list
scripts/nse_earnings_review.py:239:     "Aggregate PAT of Nifty 500 companies rose 11.1% YoY to Rs. 4.67 lakh crore in Q1FY27,"),
scripts/number_format_audit.mjs:8://   1/2/8  a ₹ figure with decimals (prices and ₹ Cr are whole rupees), a % with two or more decimals
scripts/number_format_audit.mjs:19:// (stamp duty 0.015%). Ratios (beta 1.02, P/B 3.17), correlations and index levels (196.4) are not ₹ or %.
scripts/number_format_audit.mjs:37:  '1 ₹ with decimals': t => t.match(/₹\s?[\d,]*\d\.\d+(?!\d|\s?(?:lakh|crore))/g),   // ₹1.22 lakh Cr, ₹34.1 lakh are units, not paise
scripts/number_format_audit.mjs:40:  '4 hyphen as minus': t => t.match(/(?<![\w\d.])-(?=₹?\d)[₹\d][\d,.]*\s?(?:%|pts)?/g),
scripts/precompute_systems.py:58:    print(f"[{system}] {len(symbols)} symbols ({len(core)} by NSE's market caps, {len(extra)} by NSE's daily file or the ₹2,000 Cr list)")
scripts/reconcile_report.py:168:                f" (face value ₹{r.face_value:g})" if r.face_value != 1 else ""
scripts/reconcile_report.py:171:                         f"₹{r.issue_price:,.2f}{fv} | {r.factor:.4f} | "
scripts/research/cost_and_index_tax.py:9:      sold at the end, taxed once: long-term 12.5% + 4% cess = 13% above Rs 1.25
scripts/research/loose_exit_checks.py:14:    above Rs 1.25 lakh, losses carried, today's rates for every year, Rs 1 crore). Bar: loose's lead after tax
scripts/research/loose_exit_checks.py:112:           "tax paid, Rs lakh": post["tax_paid"] / 1e5}
scripts/research/rebalance_rules_after_tax.py:15:  above Rs 1.25 lakh a year; short-term losses offset either, long-term losses only
scripts/research/rebalance_rules_after_tax.py:18:before July 2024: 15% / 10% above Rs 1 lakh); no dividends; no surcharge; the account
scripts/research/rebalance_rules_after_tax.py:19:starts at Rs 1 crore. The replay without tax is checked against the backtest's own return.
scripts/research/rebalance_rules_after_tax.py:218:                "tax paid, Rs lakh": post["tax_paid"] / 1e5,
scripts/s198_measure.py:5:Nifty 750, the Nifty 1000 and Ultra Nano Cap (₹1,000 Cr or more outside the
scripts/s198_measure.py:6:Nifty 1000; buyable from ₹1,000 Cr, tracked to ₹500 Cr, prices from ₹800 Cr,
scripts/s198_measure.py:7:a holding below ₹1,000 Cr sold at the rebalance; src/engine/ultra_nano.py).
scripts/s198_measure.py:14:     buys and sells against today's "> ₹2,000 Cr outside the 750", and the
scripts/s198_measure.py:15:     list's own turnover from the ₹1,000 Cr buy line and the sell rule;
scripts/s198_measure.py:16:  2. price coverage: of the stocks ≥ ₹800 Cr outside the Nifty 1000, how many
scripts/s198_measure.py:20:  4. a backtest of the three systems and today's two others (> ₹2,000 Cr and
scripts/s198_measure.py:76:    "ultra_nano": {"name": "Ultra Nano Cap (≥ ₹1,000 Cr outside the Nifty 1000)", "sector_key": "nano",
scripts/s198_measure.py:78:    "nano_today": {"name": "> ₹2,000 Cr outside the 750 (today)", "sector_key": "nano",
scripts/s198_measure.py:88:# than today's > ₹2,000 Cr system's at the same cost.
scripts/s198_measure.py:277:    """(adjusted closes, traded value ₹ Cr, report, renames) for `symbols` from NSE's raw rows.
scripts/s198_measure.py:346:    """Median daily traded value (₹ Cr) of each name over the 21 sessions to `day`; the spread of those medians."""
scripts/s198_measure.py:443:         "Ultra Nano Cap: main-board stocks (EQ/BE, listed, not a fund) of ₹1,000 Cr or more outside "
scripts/s198_measure.py:444:         "the Nifty 1000 on each month-end date; tracked (not buyable) from ₹500 to ₹1,000 Cr once a "
scripts/s198_measure.py:445:         "member; prices from ₹800 Cr; a holding below ₹1,000 Cr sold at the rebalance. Today's "
scripts/s198_measure.py:446:         "system for comparison: ₹2,000 Cr or more outside the 750 on the same date.", "",
scripts/s198_measure.py:452:         "| Month-end | N1000 | Eligible | Tracked | ₹800-1,000 Cr priced | Today's list | Both | New only | "
scripts/s198_measure.py:453:         "Today only | Left (rate) | Sold: below ₹1,000 Cr / into N1000 / no cap |",
scripts/s198_measure.py:467:        L += ["", f"Latest ({last['date']}): eligible by cap band (₹ Cr) {last['cap_bands_eligible']}; "
scripts/s198_measure.py:485:        L.append(f"- {k}: {c['names']} names ≥ ₹800 Cr outside the Nifty 1000; full year of closes "
scripts/s198_measure.py:490:            L.append(f"- {k}: eligible names' median daily traded value ₹{v['median_cr']} Cr "
scripts/s198_measure.py:491:                     f"(10th percentile ₹{v['p10_cr']} Cr; {v['below_1_cr']} below ₹1 Cr, "
scripts/s198_measure.py:492:                     f"{v['below_0_5_cr']} below ₹0.5 Cr).")
scripts/screener_earnings.py:17:- data/reference/screener_quarters.csv: the pages' copy, one row per company and quarter (Rs crore)
scripts/screener_earnings.py:31:TMPV's Sep 2025 net profit is Rs 76,248 crore, 16 points of the Nifty 500's growth alone). Q3 FY27
scripts/screener_earnings.py:97:    "RAJESHEXPO": "owner, 25 Nov 2026: \"It's fraud company, leave it\"; its reported revenue (Rs 2.9 lakh crore in the "
scripts/sync_data.py:32:    re-dated a stale number every night: BIRET stayed at Rs 21,867 Cr, labelled
scripts/sync_data.py:33:    fresh, from 16 to 19 Nov 2026, while NSE's own file had Rs 26,560 Cr.
scripts/sync_data.py:195:    """The > ₹2,000 Cr list's stocks for the committed market-cap snapshot (S193 C, 23 Nov 2026).
scripts/sync_screener.py:197:    left the ₹2,000 Cr list stopped being fetched at all (13 of them had no
scripts/sync_screener.py:212:    The lists are the ₹2,000 Cr list and the Nifty 1000 (or `path` alone).
scripts/update_track_record.py:275:          f"{'Nano Cap' if system == SYSTEM_1000 else '₹2,000 Cr list'})")
src/core/config.py:211:# The model book's capital: Portfolio's fixed ₹1 crore (owner, 7 Nov; was ₹20
src/engine/backtest_export.py:222:        f"20-day average traded value of Rs {spec.liquidity_floor_cr:g} Cr or more" if spec.liquidity_floor_cr else "None",
src/engine/backtest_page.py:310:    factor weighted by each trade's size at entry (gains in ₹ terms over losses)."""
src/engine/backtester.py:908:    # MARs in one ratio, and matches no published Sortino.
src/engine/dashboard_insights.py:298:    monthly: list[tuple[str, float]]   # last 12 months, ₹ thousand crore
src/engine/dashboard_insights.py:319:    """NSDL FPI equity, ₹ crore (data/nsdl_fpi_daily.csv: date, equity_net), to `end` (the page's session)
src/engine/dashboard_insights.py:355:    threshold: float                   # ₹ crore a month that starts the top quarter
src/engine/exit_watch.py:206:        m = re.match(r"\s*([A-Za-z0-9&._-]{1,20})\s*(?:[@:\s]\s*₹?\s*([0-9]+(?:\.[0-9]+)?))?\s*$", part)
src/engine/extra_universe.py:1:"""The extra universe: every listed stock of ₹2,000 Cr or more outside the 750.
src/engine/extra_universe.py:4:"have the ₹2,000 Cr floor" rather than a fixed count. It is selectable in
src/engine/extra_universe.py:34:# ?sys=nano links are unchanged, and is shown as "> ₹2,000 Cr" (it is every
src/engine/extra_universe.py:35:# stock of ₹2,000 Cr or more outside the 750, not NSE's nano caps).
src/engine/extra_universe.py:38:                SYSTEM_NANO: "> ₹2,000 Cr", SYSTEM_COMBINED: "Combined"}
src/engine/extra_universe.py:46:                  SYSTEM_NANO: "> ₹2,000 Cr list", SYSTEM_COMBINED: "combined universe"}
src/engine/extra_universe.py:56:FLOOR_RUPEES = 2_000 * 10_000_000        # ₹2,000 Cr
src/engine/liquidity.py:1:"""The liquidity floor: a stock's 20-day average traded value, in ₹ crore.
src/engine/liquidity.py:3:Owner, 2026-09-27: an option in Configuration, off by default, set in ₹ Cr of
src/engine/liquidity.py:26:    """Each stock's trailing average of close x volume, in ₹ crore."""
src/engine/model_record.py:50:        # system: the ₹2,000 Cr list and Combined keep their record's grouping unchanged.
src/engine/nifty1000_backfill.py:26:# November book, as the ₹2,000 Cr list is dated the session that signals its month.
src/engine/reconcile.py:19:   ADANIENT, ex 2025-11-17: 3 new for 25 held at Rs 1,800
src/engine/reconcile.py:20:   on a cum close of Rs 2,516.80 gives 0.96948 -- exactly the 3.15% by which
src/engine/reconcile.py:23:   not know is inferred from the factor SS or Screener applied (Rs 1, 2, 5
src/engine/reconcile.py:61:    r"(?:RS|RE|INR)?\.?\s*(?P<price>\d+(?:\.\d+)?)",
src/engine/reconcile.py:127:    match their factors to four places at Rs 10, not at the Re 1 default.
src/engine/signal_tests.py:110:            out["fpi"].threshold = round(cut, 0)   # ₹ crore in a month
src/engine/system_momentum.py:14:- nano: the > ₹2,000 Cr list's month-ends in `data/nanocap_membership.json` (from Aug 2026), also
src/engine/ultra_nano.py:4:(key kept) holds every main-board stock of ₹1,000 Cr or more OUTSIDE the
src/engine/ultra_nano.py:8:    ≥ ₹1,000 Cr   eligible: ranked and buyable
src/engine/ultra_nano.py:9:    ₹500-1,000 Cr tracked: a member that fell below ₹1,000 Cr keeps its prices
src/engine/ultra_nano.py:11:                  tracked set below ₹500 Cr
src/engine/ultra_nano.py:12:    ≥ ₹800 Cr     prices collected, so a joiner has history ready
src/engine/ultra_nano.py:13:    holding < ₹1,000 Cr on the month-end list: sold at that rebalance ("sell
src/engine/ultra_nano.py:17:(`src/engine/extra_universe.py` keeps today's ₹2,000 Cr outside the 750).
src/engine/ultra_nano.py:34:TODAY_FLOOR_CR = xu.FLOOR_RUPEES / CRORE   # today's "> ₹2,000 Cr" list, outside the 750
src/engine/ultra_nano.py:41:SOLD_BELOW_FLOOR = "below ₹1,000 Cr"
src/engine/ultra_nano.py:47:    """{symbol: market cap in ₹ Cr} for the main-board stocks today's list admits, at or above `floor_cr`.
src/engine/ultra_nano.py:51:    and the exact figure kept (the list's own column is rounded to ₹1 Cr, which
src/engine/ultra_nano.py:52:    would move a ₹999.6 Cr stock over the line).
src/engine/ultra_nano.py:82:    `caps_cr` is `screened_caps` of that session (floor ≤ ₹500 Cr), `nifty_1000`
src/engine/ultra_nano.py:110:    """Every name whose prices are collected: the members plus the ₹800-1,000 Cr joiners-in-waiting."""
src/engine/ultra_nano.py:119:    below ₹1,000 Cr (tracked, or gone below ₹500 Cr), moved into the Nifty 1000,
src/engine/ultra_nano.py:161:    Reasons: below ₹1,000 Cr (still in NSE's file), into the Nifty 1000, or
src/engine/ultra_nano.py:179:    """Today's system on the same date: ₹2,000 Cr or more outside the 750."""
src/engine/ultra_nano.py:184:    """How many of `names` sit in each size band, ₹ Cr."""
src/loaders/ath_loader.py:158:    weekly closes is found. RELIANCE's read Rs 1,597 on 12 Jul 2024 from the
src/loaders/ath_loader.py:159:    weekly closes; NSE's daily high is Rs 1,600.90 on 8 Jul 2024. Every
src/loaders/extra_universe_loader.py:127:    """The list a system adds to the 750: none, the ₹2,000 Cr list, or the Nifty 1000."""
src/loaders/extra_universe_loader.py:168:    `extra` is the list the system adds (extra_members): the ₹2,000 Cr list,
src/loaders/extra_universe_loader.py:212:    192 of the 411 stocks on the > ₹2,000 Cr list (₹7.2 lakh Cr of ₹36.9 lakh Cr), so a share
src/loaders/mcap_loader.py:101:        # file prints their cap (PR201126.zip: BAGMANE Rs 359,686,000,000 =
src/loaders/mcap_loader.py:186:    Fetches market caps in Rs for requested symbols.
src/loaders/nse_adjusted.py:291:# of capital the holder kept, not a fall: PFIZER's Rs 360 on 5 Dec 2013 (21%),
src/loaders/nse_adjusted.py:292:# WYETH's Rs 145 the same day, PATNI 2010, IDFC 2023 (23 events, 2008-2026).
src/loaders/nse_adjusted.py:300:    "Final Rs 6.50 And Special Rs 60" is 66.50. A rights text quoting a
src/loaders/nse_adjusted.py:301:    premium ("Rht1:5@Prem-Rs100/Div-Rs2") is not a payout. The Bc file and the
src/loaders/nse_adjusted.py:322:# ex-date's fall reads as a loss the holder did not have (M&MFIN 1:1 at Rs 50
src/loaders/nse_adjusted.py:384:    value of Rs 10 although every row since the 2017 split says Re 1, which
src/loaders/nse_adjusted.py:385:    priced the issue at Rs 19 instead of Rs 10 (TODO S108).
src/loaders/nse_bundle.py:257:    # NSE's 2008-2009 lists abbreviate: "Rhs 3:7@Prem Rs95" (HINDALCO), "Rht 9:20",
src/loaders/nse_bundle.py:264:    # INEOSSTYRO's Rs 105 of 6 Jun 2022 (11% of the price) stayed a fall in the long file.
src/loaders/nse_bundle.py:269:# "Face Value Split Rs 10 To Re 1" (ASIANPAINT, M&MFIN 2013). 95 splits from
src/loaders/nse_bundle.py:274:_AMOUNT = re.compile(r"(?:RS|RE|INR)\.?\s*([\d]+(?:\.\d+)?)")
src/loaders/nse_bundle.py:275:# A rights issue's premium over face value: "Rights 3:4 @ Premium Rs 78/-",
src/loaders/nse_bundle.py:276:# "@Prem Rs.91.5", "@ Prm Rs 102/-"; "At Par" is a premium of 0.
src/loaders/nse_bundle.py:277:_PREMIUM = re.compile(r"(?:PREMIUM|PREM|PRM)\.?[\s@-]*(?:OF)?\s*(?:RS|RE|INR)?\.?\s*([\d]+(?:\.\d+)?)")
src/loaders/nse_bundle.py:333:        # One row for both: "Bonus 1:1 And Face Value Split Rs 10 To Rs 2"
src/loaders/nse_classification.py:4:> ₹2,000 Cr list was grouped by TradingView's sectors and its table showed "Health Technology"
src/loaders/nse_identity.py:17:INE144J01027 after Rs 10 -> Rs 5) -- when the first nine characters (the
src/loaders/nse_indices.py:56:    "Turnover (Rs. Cr.)": "turnover_cr", "P/E": "pe", "P/B": "pb", "Div Yield": "div_yield",
src/loaders/nse_long.py:9:    nse_long_value.parquet   traded value per session, Rs crore
src/loaders/nse_long.py:198:    """(adjusted closes, traded value in Rs Cr, build report), or None if unavailable.
src/loaders/nse_long.py:265:    """The traded-value file alone (Rs Cr), or None if unavailable."""
src/loaders/nse_long.py:279:    """Trailing average traded value in Rs crore: the input liquidity.passes() reads."""
src/loaders/screener_quarters.py:5:"Sep 2026"), 13 quarters for a visitor not logged in, figures in Rs crore with Indian commas.
src/loaders/screener_quarters.py:14:"Operating Profit" ("Financing Profit" for banks), "Profit before tax" and "EPS in Rs": the profit measure without other income (S171) takes
src/loaders/screener_quarters.py:80:    """quarter end -> {"sales", "net_profit", "other_income", "tax_pct", "basis"} (Rs crore; tax in %), from the page's Quarters table; None wit
src/loaders/ss_prices.py:14:    open, high, low, close   int32 paise (exact; up to ~Rs 2.1 crore)
src/ui/book_series.py:24:    equity: pd.Series          # ₹, daily, frozen months then the live month
src/ui/book_series.py:64:    holdings = float(pd.to_numeric(table["Current Value (₹)"], errors="coerce").sum())
src/ui/dash_charts.py:12:two panes, one crosshair); for Portfolio "growth" (₹100 and how far below the
src/ui/formats.py:7:* Rupees use Indian grouping (₹28,27,942; ₹1,26,433 Cr), and the sign comes
src/ui/formats.py:8:  before the rupee symbol (−₹954, not ₹-954). Index levels are not rupees and
src/ui/formats.py:12:  (glossary 12, owner 23 Nov 2026): ₹892.50 → ₹893, −2.45% → −2.5%. Python's
src/ui/formats.py:16:* Prices, moving averages and any ₹ level are whole rupees, below ₹100 too (owner,
src/ui/formats.py:19:  rupees "including below ₹100"; S173). Display only: stored data, exports, the
src/ui/formats.py:109:    """₹ amount in Indian grouping: "₹28,27,942", "−₹954", "₹2,340.00"."""
src/ui/formats.py:117:    return f"{sign}₹{indian_group(whole)}{frac}"
src/ui/formats.py:121:    """A price or price level for display: "₹2,906", "₹70" (whole rupees, Indian grouping, at any
src/ui/lw_chart.py:21:share1 (percent, unsigned, one decimal), price (₹, whole rupees: a share price, S173),
src/ui/lw_chart.py:293:  rupee:v=>sgn(v,0)+'₹'+grp(v,0),
src/ui/lw_chart.py:294:  price:v=>sgn(v,0)+'₹'+grp(v,0),  // whole rupees (S173)
src/ui/screener_table.py:46:    "NANO250": "Nano Cap", "NANO": "> ₹2,000 Cr",      # S175: the Nifty 1000's other 250; the ₹2,000 Cr list
src/ui/screener_table.py:270:    the phone's compact list (rounded, not cut: ₹2,373.50 reads ₹2,374)."""
src/ui/screener_table.py:438:    # A system's own list (the > ₹2,000 Cr list, the Nifty 1000's other 250) is not an NSE index: "–", with
src/ui/stock_lines.py:65:    the systems' lists" on the 750 while the > ₹2,000 Cr list ranked it 1st as SHUKRAPHAR)."""
src/ui/stock_lines.py:99:    """The market cap in the stock's opening sentence, exact to the crore: ₹29,944 Cr (owner, 24 Nov 2026:
src/ui/stock_lines.py:100:    "Exact ₹29,944 Cr"); ₹1.22 lakh Cr from a lakh crore, glossary 5's form for the largest."""
src/ui/stock_lines.py:111:    short: str          # UNIVERSE_SHORT: "750", "1000", "> ₹2,000 Cr list", "combined universe"
src/ui/stock_lines.py:128:        """'the 750', 'the > ₹2,000 Cr list' (the typical stock is the median of ...)."""
src/ui/stock_lines.py:730:    """'Split, ex 3 Jul 2026: Face Value Split (Sub-Division) - From Rs 10/- To Rs 2/-; prices before it × 0.2.'"""
src/ui/theme.py:42:    "Target Value (₹)": "{:,.0f}",
src/ui/theme.py:43:    "Actual Value (₹)": "{:,.0f}",
src/ui/theme.py:409:            if variant == "portfolio" and c_str in {"P&L (₹)", "P&L %", "DAY P&L (₹)", "DAY P&L %",
src/ui/theme.py:410:                                                    "P&L SINCE REBALANCE (₹)", "RETURN SINCE ENTRY %"}:
src/ui/theme.py:881:                let cleanA = txtA.replace(/[₹,×%+#]/g, '').trim();
src/ui/theme.py:882:                let cleanB = txtB.replace(/[₹,×%+#]/g, '').trim();
src/ui/views/actions_page.py:110:    # In lakh and crore, as written before 22 Nov (owner, 22 Nov 2026: "₹34,05,000" was "completely opposite").
src/ui/views/actions_page.py:113:    return f"₹{fixed(v / 1e5, 1)} lakh" if v < 1e7 else f"₹{fixed(v / 1e7, 2)} Cr"
src/ui/views/actions_page.py:273:    for the same figure (S154, one form per figure; number audit rule 1), not the draft's "₹1.02 Cr"."""
src/ui/views/actions_page.py:636:            cap = float(st.number_input("Capital (₹)", min_value=av.KITE_MIN_CAPITAL, max_value=av.KITE_MAX_CAPITAL,
src/ui/views/actions_view.py:42:    """The capital the Kite basket is sized on: the reader's, else Portfolio's ₹1 crore."""
src/ui/views/backtest_view.py:154:    return f"₹{v:,.0f}"
src/ui/views/backtest_view.py:347:                "Minimum traded value (₹ Cr, 20-day average; 0 = off)", min_value=0.0,
src/ui/views/backtest_view.py:515:        items.append(f"traded value ₹{h['floor']:g} Cr or more")
src/ui/views/backtest_view.py:590:        ("₹100 became", _rupees(100 * (1 + sm.total)), "", f"{bm} {_rupees(100 * (1 + sm.bench_total))}"
src/ui/views/backtest_view.py:642:            Chart("btgrowth", spec, {"label": f"Growth of ₹100 on a log scale, this rule and the {bm}"
src/ui/views/backtest_view.py:645:            + how(f"₹100 put in at the first fill and left to the rule, against ₹100 in the {bm}"
src/ui/views/config_view.py:275:        SYSTEM_NANO: f"₹2,000 Cr or more outside the 750 · {count}record from Oct 2026",
src/ui/views/config_view.py:276:        SYSTEM_COMBINED: "The 750 and > ₹2,000 Cr, ranked together · record from Oct 2026",
src/ui/views/config_view.py:286:             "> ₹2,000 Cr is every stock of ₹2,000 Cr or more outside the 750, fixed at each "
src/ui/views/config_view.py:288:             + ", ranked among themselves; Combined ranks the 750 and > ₹2,000 Cr as one list.",
src/ui/views/config_view.py:576:        "Floor (₹ Cr a day)", min_value=1, max_value=500, step=1,
src/ui/views/config_view.py:822:        # The > ₹2,000 Cr list ranks only its own stocks, not Nifty Total Market's (S193 C).
src/ui/views/config_view.py:828:        ("Backtest liquidity floor", f"₹{_risk('cfg_lfv')} Cr" if _risk("cfg_lf") else "Off"),
src/ui/views/dashboard_home_view.py:195:    """₹ crore in Indian words: ₹1.15 lakh Cr, ₹38,000 Cr. The lakh-crore form stays (owner, 22 Nov 2026: the
src/ui/views/dashboard_home_view.py:196:    whole-crore "₹1,15,000 Cr" was "completely opposite to what I asked")."""
src/ui/views/dashboard_home_view.py:202:        return f"{sign}₹{a / 100000:.2f} lakh Cr"
src/ui/views/dashboard_home_view.py:204:        return f"{sign}₹{round(a / 1000) * 1000:,.0f} Cr"
src/ui/views/dashboard_home_view.py:205:    return f"{sign}₹{a:,.0f} Cr"
src/ui/views/dashboard_home_view.py:891:    if f.mtd < 0:   # a selling month read "have bought −₹5,000 Cr"
src/ui/views/dashboard_home_view.py:910:    """Each finished month's 12-month sums, ₹ Cr: foreign investors on the exchanges and in new issues (NSDL, all
src/ui/views/dashboard_home_view.py:946:    rnd = lambda s: [None if pd.isna(v) else round(float(v) / 1e5, 2) for v in s]  # noqa: E731  ₹ lakh Cr
src/ui/views/dashboard_home_view.py:952:            '₹ lakh Cr</span></div></div>',
src/ui/views/dashboard_home_view.py:1029:        left = [f'<div class="dh-cap"><b>Foreign investors, net, each month</b><span>₹ thousand Cr{e(thr)}; teal: domestic institutions o
src/ui/views/dashboard_home_view.py:1037:                    ["Month", "FPI net, ₹ Cr", "DII net, ₹ Cr"],
src/ui/views/dashboard_home_view.py:1436:        # Every ranked stock's value: NSE's file, then the > ₹2,000 Cr list's own month-end figure (S193 C).
src/ui/views/dashboard_home_view.py:1470:    # Exit time on the book's value today, as the Actions basket (it used the ₹1 crore start).
src/ui/views/dashboard_home_view.py:1606:    """{month: (net ₹ crore, first day, last day, sessions, selling sessions, whole)} for domestic institutions'
src/ui/views/dashboard_home_view.py:1631:    """(net ₹ crore, sessions) of domestic institutions in NSE's provisional all-exchange report after `last`, in the
src/ui/views/dashboard_home_view.py:1677:    """The last 12 months of foreign buying, ₹ crore, the heavy-buying line where tested; domestic
src/ui/views/dashboard_home_view.py:1992:        row("fpi", "Heavy foreign buying", "FPI net, last 20 sessions, ₹ thousand Cr · top quarter of months: on",
src/ui/views/dashboard_home_view.py:1994:            "Settled for the month" if on else (f"₹{_fmt.fixed(cut / 1000, 0)} thousand Cr in a month" if cut else ""),
src/ui/views/portfolio_page.py:59:# tile counts; a year of daily bars would be too thin to read, and the Since tile and the ₹100 chart carry the record.
src/ui/views/portfolio_page.py:62:             "note": "the last 20 sessions, the window the Last 20 sessions tile counts; the record is in the Since tile and the ₹100 chart"}
src/ui/views/portfolio_page.py:178:    # value, so the Nifty 1000 read "Started with ₹1,05,50,323" and a gain of ₹0 (S193 A2).
src/ui/views/portfolio_page.py:190:    the > ₹2,000 Cr list's own month-end figures for the stocks NSE's file lacks (S193 C)."""
src/ui/views/portfolio_page.py:398:    dayr = float(pd.to_numeric(tab["Day P&L (₹)"], errors="coerce").sum())
src/ui/views/portfolio_page.py:420:    # inception (Nifty 1000 1 Nov, > ₹2,000 Cr and Combined 1 Oct 2026).
src/ui/views/portfolio_page.py:421:    sub = (f"₹1 Cr was put in on {_fmt.date(begun)}. The book follows the {SYSTEM_NAMES.get(p.system, 'Nifty 750')} rules "
src/ui/views/portfolio_page.py:454:                     "val": round(float(h["Current Value (₹)"])), "w": float(h["Weight %"]),
src/ui/views/portfolio_page.py:457:                     "dayp": None if pd.isna(h.get("Day P&L %")) else float(h.get("Day P&L %") or 0), "pnl": round(float(h["P&L since Rebalance (
src/ui/views/portfolio_page.py:462:    prev = float(pd.to_numeric(t["Previous Value (₹)"], errors="coerce").sum())
src/ui/views/portfolio_page.py:463:    rebal = float(pd.to_numeric(t["Value at Rebalance (₹)"], errors="coerce").sum())
src/ui/views/portfolio_page.py:464:    dayr = float(pd.to_numeric(t["Day P&L (₹)"], errors="coerce").sum())
src/ui/views/portfolio_page.py:704:    ("Small Cap and Micro Cap" on the 750; "Nano Cap and Ultra Nano Cap" on the > ₹2,000 Cr list; S193 C); [] when
src/ui/views/portfolio_page.py:820:    return _sec([_head("pf-eq", "Equity, drawdown & risk", f"₹100 on {_start(p):%-d %b}, daily"),
src/ui/views/portfolio_page.py:821:                 (Chart("growth", spec, {"label": "Growth of ₹100: the book, Nifty500 Momentum 50 and Nifty Total Market"})
src/ui/views/portfolio_page.py:824:                 how(f"Top: what ₹100 put in on {_start(p):%-d %b %Y} has grown to, the book after costs against NSE’s Nifty500 Momentum 50 "
src/ui/views/portfolio_view.py:114:    out["Capital at Entry (₹)"] = entry.map(_capital_before_fill).astype(float)
src/ui/views/portfolio_view.py:131:        # it, the book held more than the ledger's account (at ₹1 crore, cash
src/ui/views/portfolio_view.py:132:        # read -₹34,041; at ₹20 lakh, rounding down to whole shares hid it).
src/ui/views/portfolio_view.py:149:            (out["Capital at Entry (₹)"] * out["Entry Weight %"] / 100.0)
src/ui/views/portfolio_view.py:154:    # winner look small, CUPID Rs 2.56 lakh while it held Rs 6.85 lakh). Without a
src/ui/views/portfolio_view.py:157:    out["Value at Rebalance (₹)"] = (out["Shares"] * basis_px).round(0)
src/ui/views/portfolio_view.py:158:    out["Current Value (₹)"] = (out["Shares"] * out["Current Price"]).round(0)
src/ui/views/portfolio_view.py:159:    out["P&L since Rebalance (₹)"] = (out["Current Value (₹)"] - out["Value at Rebalance (₹)"]).round(0)
src/ui/views/portfolio_view.py:166:    # account has in it (CUPID: Rs 2.56 lakh against the Rs 6.88 lakh it was struck
src/ui/views/portfolio_view.py:176:    total_rebalance = float(out["Value at Rebalance (₹)"].sum())
src/ui/views/portfolio_view.py:177:    total_current = float(out["Current Value (₹)"].sum())
src/ui/views/portfolio_view.py:184:        total_value > 0, out["Current Value (₹)"] / total_value * 100.0, 0.0
src/ui/views/portfolio_view.py:197:        out["Day P&L (₹)"] = out.apply(
src/ui/views/portfolio_view.py:207:        out["Previous Value (₹)"] = out.apply(
src/ui/views/portfolio_view.py:213:            out["Previous Value (₹)"] > 0,
src/ui/views/portfolio_view.py:214:            out["Day P&L (₹)"] / out["Previous Value (₹)"] * 100.0,
src/ui/views/portfolio_view.py:218:        # of a stock it did not hold (1 Dec 2026, every system read "0.0% +₹1,76,776"; S263 D-F6).
src/ui/views/portfolio_view.py:220:        out.loc[bought_today, "Day P&L (₹)"] = 0.0
src/ui/views/portfolio_view.py:223:        out["Day P&L (₹)"] = np.nan
src/ui/views/portfolio_view.py:224:        out["Previous Value (₹)"] = np.nan
src/ui/views/portfolio_view.py:423:    # The money put in on the session before the fill, as a frozen record starts (₹1 Cr at the
src/ui/views/portfolio_view.py:460:            # read as ₹28,27,941 under the chart against ₹28,27,942 above it
src/ui/views/ranking_view.py:733:    # An index takes the possessive ("the Nifty 1000's 3 stocks"); a list does not ("the > ₹2,000 Cr's" read badly).
src/ui/views/ranking_view.py:735:    # list is still > ₹2,000 Cr outside the 750, so the bracket says so.
src/ui/views/ranking_view.py:736:    lists = {"> ₹2,000 Cr": "the Ultra Nano Cap list (> ₹2,000 Cr until January)",
src/ui/views/ranking_view.py:825:    """{uni} for the chosen system: "750", "1000", "> ₹2,000 Cr list". The Nifty 1000 without NSE's list on disk
src/ui/views/sector_view.py:44:# The > ₹2,000 Cr list and Combined carry TradingView's sector in "Industry" (docs/THREE_SYSTEMS.md), so their
src/ui/views/stock_view.py:41:    "NANO250": "Nano Cap", "NANO": "> ₹2,000 Cr",   # S175 / S194: our own groups, not NSE indices
src/ui/views/stock_view.py:421:    note = (f"The company's reported results, {res.basis}, in ₹ Cr (EPS in ₹), each quarter against the same quarter "
src/ui/views/stock_view.py:431:            '<th scope="col" class="n sp-wide">EPS, ₹</th><th scope="col" class="n sp-wide">YoY</th>'
src/ui/views/stock_view.py:635:    # EMA a year back at Rs 1,448 for RELIANCE against Rs 1,454 on NSE's daily closes.
src/ui/watchlist_lines.py:69:    """A system's name in a sentence: "the Nifty 750", "> ₹2,000 Cr", "Combined"."""
src/ui/watchlist_lines.py:198:SYSTEM_TAGS = {"NANO": "> ₹2,000 Cr", "NANO250": "Nifty 1000"}
src/ui/watchlist_lines.py:430:            # The list is every stock of ₹2,000 Cr or more OUTSIDE the 750 (docs/THREE_SYSTEMS.md): a ₹18 lakh Cr
src/ui/watchlist_lines.py:431:            # 750 stock read "Not a member of > ₹2,000 Cr list" with no reason (S193 B).
src/ui/watchlist_lines.py:451:    """'2 of your symbols are not in the Nifty 750: 1 was renamed, 1 is in > ₹2,000 Cr.' (a count is a figure, rule 11)"""
static/dash_charts.js:22:// ₹ crore in Indian words, as dashboard_home_view.cr writes them (PAGE_DESIGN 3a rule 2; S193 E): ₹1.34 lakh Cr,
static/dash_charts.js:23:// ₹38,000 Cr, ₹954 Cr; the readout printed "+₹1,34,230" with no unit.
static/dash_charts.js:25:  if (a >= 100000) return s + '₹' + rnd(a/100000, 2).toFixed(2) + ' lakh Cr';
static/dash_charts.js:26:  if (a >= 1000) return s + '₹' + (rnd(a/1000)*1000).toLocaleString('en-IN') + ' Cr';
static/dash_charts.js:27:  return s + '₹' + rnd(a).toLocaleString('en-IN') + ' Cr'; };
static/dash_charts.js:333:/* ₹100 since the start and how far below its peak, the book and the market: two panes, one crosshair (Portfolio).
static/dash_charts.js:352:    put('book', '₹' + pxf(s.book[k])); put('mom', s.mom[k] == null ? '–' : '₹' + pxf(s.mom[k])); put('market', s.market[k] == null ? '–' : '₹' +
static/dash_charts.js:359:  const el = $('.hold', card), inrf = v => (rnd(v) < 0 ? '−' : '') + '₹' + grp(Math.abs(v), 0);
static/dash_charts.js:633:/* Backtest (S174): ₹100 on a log scale, the rule and the indices, and how far each sits below its own
static/dash_charts.js:659:      put('g' + j, v == null ? '–' : '₹' + pxf(v));
static/lightweight-charts.standalone.production.js:7:!function(){"use strict";const t={title:"",visible:!0,hitTestTolerance:3,lastValueVisible:!0,priceLineVisible:!0,priceLineSourc
```

## ` Cr\b|crore` (175 hits)
```
app.py:273:# The liquidity floor, ₹ Cr of 20-day average traded value; 0 when off.
app.py:792:        # stood beside 27 Nov prices, JLHL ₹8,430 Cr against NSE's ₹11,320 Cr (S236).
scripts/audit_limits.py:115:# (+1,055% across the change), both first in the file with the Nifty 1000 and > Rs 2,000 Cr lists
scripts/build_extra_universe.py:104:          f"≥ ₹{xu.FLOOR_RUPEES / 1e7:,.0f} Cr outside the 750, in use from "
scripts/build_extra_universe.py:106:    print(f"  largest {listed['Symbol'].iloc[0]} ₹{listed['MarketCapCr'].iloc[0]:,.0f} Cr, "
scripts/build_extra_universe.py:107:          f"smallest {listed['Symbol'].iloc[-1]} ₹{listed['MarketCapCr'].iloc[-1]:,.0f} Cr")
scripts/build_nse_long_prices.py:18:    nse_long_value.parquet   traded value per session, in Rs crore (NSE's own
scripts/build_nse_long_prices.py:129:    """(adjusted closes, traded value in Rs Cr, report) for `keep`, from NSE's raw rows.
scripts/collect_fii_dii.py:9:buy, sell, net in Rs crore, fetched_at). Refuses to write (exit 1) when a row's buy
scripts/collect_fii_dii.py:10:minus sell differs from its net by more than Rs 1 crore, a category is missing, or
scripts/collect_nse_dii.py:19:rows cover in full, banks + insurance + mutual funds disagree by more than Rs 1 crore:
scripts/collect_nse_dii.py:55:    """(trade date, buy, sell) for banks + insurance + mutual funds, Rs crore."""
scripts/glossary_audit.mjs:71:  '5 "crore" spelled out, or a lakh crore in thousands': t => t.match(/\bcrores?\b|₹\s?\d{1,2},\d\d,\d{3}(?:,\d{3})* ?Cr\b/gi),
scripts/link_crawl.mjs:57:const SYS_NAMES = [['Nifty 750', null], ['Nifty 1000', '1000'], ['> ₹2,000 Cr', 'nano'], ['Combined', 'combined']];
scripts/link_crawl.mjs:227:// The three stocks: RELIANCE, then one only the 1000 ranks and one only the > ₹2,000 Cr list ranks,
scripts/nsdl_fpi.py:17:equity sub-total net (Rs crore) and its US$ million. Refuses to write (exit 1)
scripts/nsdl_fpi.py:18:when a row's purchases minus sales differ from its net by more than Rs 1 crore,
scripts/nse_classification.py:17:Who is asked: the Nifty Total Market (750), the Nifty 1000, the > ₹2,000 Cr list
scripts/nse_earnings_review.py:239:     "Aggregate PAT of Nifty 500 companies rose 11.1% YoY to Rs. 4.67 lakh crore in Q1FY27,"),
scripts/number_format_audit.mjs:8://   1/2/8  a ₹ figure with decimals (prices and ₹ Cr are whole rupees), a % with two or more decimals
scripts/number_format_audit.mjs:37:  '1 ₹ with decimals': t => t.match(/₹\s?[\d,]*\d\.\d+(?!\d|\s?(?:lakh|crore))/g),   // ₹1.22 lakh Cr, ₹34.1 lakh are units, not paise
scripts/precompute_systems.py:58:    print(f"[{system}] {len(symbols)} symbols ({len(core)} by NSE's market caps, {len(extra)} by NSE's daily file or the ₹2,000 Cr list)")
scripts/research/loose_exit_checks.py:14:    above Rs 1.25 lakh, losses carried, today's rates for every year, Rs 1 crore). Bar: loose's lead after tax
scripts/research/rebalance_rules_after_tax.py:19:starts at Rs 1 crore. The replay without tax is checked against the backtest's own return.
scripts/s198_measure.py:5:Nifty 750, the Nifty 1000 and Ultra Nano Cap (₹1,000 Cr or more outside the
scripts/s198_measure.py:6:Nifty 1000; buyable from ₹1,000 Cr, tracked to ₹500 Cr, prices from ₹800 Cr,
scripts/s198_measure.py:7:a holding below ₹1,000 Cr sold at the rebalance; src/engine/ultra_nano.py).
scripts/s198_measure.py:14:     buys and sells against today's "> ₹2,000 Cr outside the 750", and the
scripts/s198_measure.py:15:     list's own turnover from the ₹1,000 Cr buy line and the sell rule;
scripts/s198_measure.py:16:  2. price coverage: of the stocks ≥ ₹800 Cr outside the Nifty 1000, how many
scripts/s198_measure.py:20:  4. a backtest of the three systems and today's two others (> ₹2,000 Cr and
scripts/s198_measure.py:76:    "ultra_nano": {"name": "Ultra Nano Cap (≥ ₹1,000 Cr outside the Nifty 1000)", "sector_key": "nano",
scripts/s198_measure.py:78:    "nano_today": {"name": "> ₹2,000 Cr outside the 750 (today)", "sector_key": "nano",
scripts/s198_measure.py:88:# than today's > ₹2,000 Cr system's at the same cost.
scripts/s198_measure.py:277:    """(adjusted closes, traded value ₹ Cr, report, renames) for `symbols` from NSE's raw rows.
scripts/s198_measure.py:346:    """Median daily traded value (₹ Cr) of each name over the 21 sessions to `day`; the spread of those medians."""
scripts/s198_measure.py:443:         "Ultra Nano Cap: main-board stocks (EQ/BE, listed, not a fund) of ₹1,000 Cr or more outside "
scripts/s198_measure.py:444:         "the Nifty 1000 on each month-end date; tracked (not buyable) from ₹500 to ₹1,000 Cr once a "
scripts/s198_measure.py:445:         "member; prices from ₹800 Cr; a holding below ₹1,000 Cr sold at the rebalance. Today's "
scripts/s198_measure.py:446:         "system for comparison: ₹2,000 Cr or more outside the 750 on the same date.", "",
scripts/s198_measure.py:452:         "| Month-end | N1000 | Eligible | Tracked | ₹800-1,000 Cr priced | Today's list | Both | New only | "
scripts/s198_measure.py:453:         "Today only | Left (rate) | Sold: below ₹1,000 Cr / into N1000 / no cap |",
scripts/s198_measure.py:467:        L += ["", f"Latest ({last['date']}): eligible by cap band (₹ Cr) {last['cap_bands_eligible']}; "
scripts/s198_measure.py:485:        L.append(f"- {k}: {c['names']} names ≥ ₹800 Cr outside the Nifty 1000; full year of closes "
scripts/s198_measure.py:490:            L.append(f"- {k}: eligible names' median daily traded value ₹{v['median_cr']} Cr "
scripts/s198_measure.py:491:                     f"(10th percentile ₹{v['p10_cr']} Cr; {v['below_1_cr']} below ₹1 Cr, "
scripts/s198_measure.py:492:                     f"{v['below_0_5_cr']} below ₹0.5 Cr).")
scripts/screener_earnings.py:17:- data/reference/screener_quarters.csv: the pages' copy, one row per company and quarter (Rs crore)
scripts/screener_earnings.py:31:TMPV's Sep 2025 net profit is Rs 76,248 crore, 16 points of the Nifty 500's growth alone). Q3 FY27
scripts/screener_earnings.py:97:    "RAJESHEXPO": "owner, 25 Nov 2026: \"It's fraud company, leave it\"; its reported revenue (Rs 2.9 lakh crore in the "
scripts/sync_data.py:32:    re-dated a stale number every night: BIRET stayed at Rs 21,867 Cr, labelled
scripts/sync_data.py:33:    fresh, from 16 to 19 Nov 2026, while NSE's own file had Rs 26,560 Cr.
scripts/sync_data.py:195:    """The > ₹2,000 Cr list's stocks for the committed market-cap snapshot (S193 C, 23 Nov 2026).
scripts/sync_screener.py:197:    left the ₹2,000 Cr list stopped being fetched at all (13 of them had no
scripts/sync_screener.py:212:    The lists are the ₹2,000 Cr list and the Nifty 1000 (or `path` alone).
scripts/update_track_record.py:275:          f"{'Nano Cap' if system == SYSTEM_1000 else '₹2,000 Cr list'})")
src/core/config.py:211:# The model book's capital: Portfolio's fixed ₹1 crore (owner, 7 Nov; was ₹20
src/engine/backtest_export.py:222:        f"20-day average traded value of Rs {spec.liquidity_floor_cr:g} Cr or more" if spec.liquidity_floor_cr else "None",
src/engine/dashboard_insights.py:298:    monthly: list[tuple[str, float]]   # last 12 months, ₹ thousand crore
src/engine/dashboard_insights.py:319:    """NSDL FPI equity, ₹ crore (data/nsdl_fpi_daily.csv: date, equity_net), to `end` (the page's session)
src/engine/dashboard_insights.py:355:    threshold: float                   # ₹ crore a month that starts the top quarter
src/engine/extra_universe.py:1:"""The extra universe: every listed stock of ₹2,000 Cr or more outside the 750.
src/engine/extra_universe.py:4:"have the ₹2,000 Cr floor" rather than a fixed count. It is selectable in
src/engine/extra_universe.py:34:# ?sys=nano links are unchanged, and is shown as "> ₹2,000 Cr" (it is every
src/engine/extra_universe.py:35:# stock of ₹2,000 Cr or more outside the 750, not NSE's nano caps).
src/engine/extra_universe.py:38:                SYSTEM_NANO: "> ₹2,000 Cr", SYSTEM_COMBINED: "Combined"}
src/engine/extra_universe.py:46:                  SYSTEM_NANO: "> ₹2,000 Cr list", SYSTEM_COMBINED: "combined universe"}
src/engine/extra_universe.py:56:FLOOR_RUPEES = 2_000 * 10_000_000        # ₹2,000 Cr
src/engine/liquidity.py:1:"""The liquidity floor: a stock's 20-day average traded value, in ₹ crore.
src/engine/liquidity.py:3:Owner, 2026-09-27: an option in Configuration, off by default, set in ₹ Cr of
src/engine/liquidity.py:26:    """Each stock's trailing average of close x volume, in ₹ crore."""
src/engine/model_record.py:50:        # system: the ₹2,000 Cr list and Combined keep their record's grouping unchanged.
src/engine/nifty1000_backfill.py:26:# November book, as the ₹2,000 Cr list is dated the session that signals its month.
src/engine/signal_tests.py:110:            out["fpi"].threshold = round(cut, 0)   # ₹ crore in a month
src/engine/system_momentum.py:14:- nano: the > ₹2,000 Cr list's month-ends in `data/nanocap_membership.json` (from Aug 2026), also
src/engine/ultra_nano.py:4:(key kept) holds every main-board stock of ₹1,000 Cr or more OUTSIDE the
src/engine/ultra_nano.py:8:    ≥ ₹1,000 Cr   eligible: ranked and buyable
src/engine/ultra_nano.py:9:    ₹500-1,000 Cr tracked: a member that fell below ₹1,000 Cr keeps its prices
src/engine/ultra_nano.py:11:                  tracked set below ₹500 Cr
src/engine/ultra_nano.py:12:    ≥ ₹800 Cr     prices collected, so a joiner has history ready
src/engine/ultra_nano.py:13:    holding < ₹1,000 Cr on the month-end list: sold at that rebalance ("sell
src/engine/ultra_nano.py:17:(`src/engine/extra_universe.py` keeps today's ₹2,000 Cr outside the 750).
src/engine/ultra_nano.py:34:TODAY_FLOOR_CR = xu.FLOOR_RUPEES / CRORE   # today's "> ₹2,000 Cr" list, outside the 750
src/engine/ultra_nano.py:41:SOLD_BELOW_FLOOR = "below ₹1,000 Cr"
src/engine/ultra_nano.py:47:    """{symbol: market cap in ₹ Cr} for the main-board stocks today's list admits, at or above `floor_cr`.
src/engine/ultra_nano.py:51:    and the exact figure kept (the list's own column is rounded to ₹1 Cr, which
src/engine/ultra_nano.py:52:    would move a ₹999.6 Cr stock over the line).
src/engine/ultra_nano.py:82:    `caps_cr` is `screened_caps` of that session (floor ≤ ₹500 Cr), `nifty_1000`
src/engine/ultra_nano.py:110:    """Every name whose prices are collected: the members plus the ₹800-1,000 Cr joiners-in-waiting."""
src/engine/ultra_nano.py:119:    below ₹1,000 Cr (tracked, or gone below ₹500 Cr), moved into the Nifty 1000,
src/engine/ultra_nano.py:161:    Reasons: below ₹1,000 Cr (still in NSE's file), into the Nifty 1000, or
src/engine/ultra_nano.py:179:    """Today's system on the same date: ₹2,000 Cr or more outside the 750."""
src/engine/ultra_nano.py:184:    """How many of `names` sit in each size band, ₹ Cr."""
src/loaders/extra_universe_loader.py:127:    """The list a system adds to the 750: none, the ₹2,000 Cr list, or the Nifty 1000."""
src/loaders/extra_universe_loader.py:168:    `extra` is the list the system adds (extra_members): the ₹2,000 Cr list,
src/loaders/extra_universe_loader.py:212:    192 of the 411 stocks on the > ₹2,000 Cr list (₹7.2 lakh Cr of ₹36.9 lakh Cr), so a share
src/loaders/nse_classification.py:4:> ₹2,000 Cr list was grouped by TradingView's sectors and its table showed "Health Technology"
src/loaders/nse_indices.py:56:    "Turnover (Rs. Cr.)": "turnover_cr", "P/E": "pe", "P/B": "pb", "Div Yield": "div_yield",
src/loaders/nse_long.py:9:    nse_long_value.parquet   traded value per session, Rs crore
src/loaders/nse_long.py:198:    """(adjusted closes, traded value in Rs Cr, build report), or None if unavailable.
src/loaders/nse_long.py:265:    """The traded-value file alone (Rs Cr), or None if unavailable."""
src/loaders/nse_long.py:279:    """Trailing average traded value in Rs crore: the input liquidity.passes() reads."""
src/loaders/screener_quarters.py:5:"Sep 2026"), 13 quarters for a visitor not logged in, figures in Rs crore with Indian commas.
src/loaders/screener_quarters.py:80:    """quarter end -> {"sales", "net_profit", "other_income", "tax_pct", "basis"} (Rs crore; tax in %), from the page's Quarters table; None wit
src/loaders/ss_prices.py:14:    open, high, low, close   int32 paise (exact; up to ~Rs 2.1 crore)
src/ui/formats.py:7:* Rupees use Indian grouping (₹28,27,942; ₹1,26,433 Cr), and the sign comes
src/ui/screener_table.py:46:    "NANO250": "Nano Cap", "NANO": "> ₹2,000 Cr",      # S175: the Nifty 1000's other 250; the ₹2,000 Cr list
src/ui/screener_table.py:94:    "mcap": ("Market cap, Cr", "num"),
src/ui/screener_table.py:438:    # A system's own list (the > ₹2,000 Cr list, the Nifty 1000's other 250) is not an NSE index: "–", with
src/ui/stock_lines.py:65:    the systems' lists" on the 750 while the > ₹2,000 Cr list ranked it 1st as SHUKRAPHAR)."""
src/ui/stock_lines.py:99:    """The market cap in the stock's opening sentence, exact to the crore: ₹29,944 Cr (owner, 24 Nov 2026:
src/ui/stock_lines.py:100:    "Exact ₹29,944 Cr"); ₹1.22 lakh Cr from a lakh crore, glossary 5's form for the largest."""
src/ui/stock_lines.py:105:    return cr(v).removeprefix("+") if abs(v) >= 1e5 else f"{inr(v)} Cr"
src/ui/stock_lines.py:111:    short: str          # UNIVERSE_SHORT: "750", "1000", "> ₹2,000 Cr list", "combined universe"
src/ui/stock_lines.py:128:        """'the 750', 'the > ₹2,000 Cr list' (the typical stock is the median of ...)."""
src/ui/views/actions_page.py:110:    # In lakh and crore, as written before 22 Nov (owner, 22 Nov 2026: "₹34,05,000" was "completely opposite").
src/ui/views/actions_page.py:111:    # "Cr", never "crore" spelled out (glossary 5, owner 23 Nov 2026); half away from zero (glossary 12).
src/ui/views/actions_page.py:113:    return f"₹{fixed(v / 1e5, 1)} lakh" if v < 1e7 else f"₹{fixed(v / 1e7, 2)} Cr"
src/ui/views/actions_page.py:273:    for the same figure (S154, one form per figure; number audit rule 1), not the draft's "₹1.02 Cr"."""
src/ui/views/actions_view.py:42:    """The capital the Kite basket is sized on: the reader's, else Portfolio's ₹1 crore."""
src/ui/views/backtest_view.py:347:                "Minimum traded value (₹ Cr, 20-day average; 0 = off)", min_value=0.0,
src/ui/views/backtest_view.py:515:        items.append(f"traded value ₹{h['floor']:g} Cr or more")
src/ui/views/config_view.py:275:        SYSTEM_NANO: f"₹2,000 Cr or more outside the 750 · {count}record from Oct 2026",
src/ui/views/config_view.py:276:        SYSTEM_COMBINED: "The 750 and > ₹2,000 Cr, ranked together · record from Oct 2026",
src/ui/views/config_view.py:286:             "> ₹2,000 Cr is every stock of ₹2,000 Cr or more outside the 750, fixed at each "
src/ui/views/config_view.py:288:             + ", ranked among themselves; Combined ranks the 750 and > ₹2,000 Cr as one list.",
src/ui/views/config_view.py:576:        "Floor (₹ Cr a day)", min_value=1, max_value=500, step=1,
src/ui/views/config_view.py:822:        # The > ₹2,000 Cr list ranks only its own stocks, not Nifty Total Market's (S193 C).
src/ui/views/config_view.py:828:        ("Backtest liquidity floor", f"₹{_risk('cfg_lfv')} Cr" if _risk("cfg_lf") else "Off"),
src/ui/views/dashboard_home_view.py:195:    """₹ crore in Indian words: ₹1.15 lakh Cr, ₹38,000 Cr. The lakh-crore form stays (owner, 22 Nov 2026: the
src/ui/views/dashboard_home_view.py:196:    whole-crore "₹1,15,000 Cr" was "completely opposite to what I asked")."""
src/ui/views/dashboard_home_view.py:202:        return f"{sign}₹{a / 100000:.2f} lakh Cr"
src/ui/views/dashboard_home_view.py:204:        return f"{sign}₹{round(a / 1000) * 1000:,.0f} Cr"
src/ui/views/dashboard_home_view.py:205:    return f"{sign}₹{a:,.0f} Cr"
src/ui/views/dashboard_home_view.py:891:    if f.mtd < 0:   # a selling month read "have bought −₹5,000 Cr"
src/ui/views/dashboard_home_view.py:910:    """Each finished month's 12-month sums, ₹ Cr: foreign investors on the exchanges and in new issues (NSDL, all
src/ui/views/dashboard_home_view.py:946:    rnd = lambda s: [None if pd.isna(v) else round(float(v) / 1e5, 2) for v in s]  # noqa: E731  ₹ lakh Cr
src/ui/views/dashboard_home_view.py:952:            '₹ lakh Cr</span></div></div>',
src/ui/views/dashboard_home_view.py:1029:        left = [f'<div class="dh-cap"><b>Foreign investors, net, each month</b><span>₹ thousand Cr{e(thr)}; teal: domestic institutions o
src/ui/views/dashboard_home_view.py:1037:                    ["Month", "FPI net, ₹ Cr", "DII net, ₹ Cr"],
src/ui/views/dashboard_home_view.py:1436:        # Every ranked stock's value: NSE's file, then the > ₹2,000 Cr list's own month-end figure (S193 C).
src/ui/views/dashboard_home_view.py:1470:    # Exit time on the book's value today, as the Actions basket (it used the ₹1 crore start).
src/ui/views/dashboard_home_view.py:1606:    """{month: (net ₹ crore, first day, last day, sessions, selling sessions, whole)} for domestic institutions'
src/ui/views/dashboard_home_view.py:1631:    """(net ₹ crore, sessions) of domestic institutions in NSE's provisional all-exchange report after `last`, in the
src/ui/views/dashboard_home_view.py:1677:    """The last 12 months of foreign buying, ₹ crore, the heavy-buying line where tested; domestic
src/ui/views/dashboard_home_view.py:1695:    out["band_note"] = (f"shaded: foreign investors' usual range since {done.index[0]:%Y}, {sg(q1 / 1000, 0)} to {sg(q3 / 1000, 0)} thousan
src/ui/views/dashboard_home_view.py:1992:        row("fpi", "Heavy foreign buying", "FPI net, last 20 sessions, ₹ thousand Cr · top quarter of months: on",
src/ui/views/dashboard_home_view.py:1994:            "Settled for the month" if on else (f"₹{_fmt.fixed(cut / 1000, 0)} thousand Cr in a month" if cut else ""),
src/ui/views/portfolio_page.py:190:    the > ₹2,000 Cr list's own month-end figures for the stocks NSE's file lacks (S193 C)."""
src/ui/views/portfolio_page.py:420:    # inception (Nifty 1000 1 Nov, > ₹2,000 Cr and Combined 1 Oct 2026).
src/ui/views/portfolio_page.py:421:    sub = (f"₹1 Cr was put in on {_fmt.date(begun)}. The book follows the {SYSTEM_NAMES.get(p.system, 'Nifty 750')} rules "
src/ui/views/portfolio_page.py:704:    ("Small Cap and Micro Cap" on the 750; "Nano Cap and Ultra Nano Cap" on the > ₹2,000 Cr list; S193 C); [] when
src/ui/views/portfolio_view.py:131:        # it, the book held more than the ledger's account (at ₹1 crore, cash
src/ui/views/portfolio_view.py:423:    # The money put in on the session before the fill, as a frozen record starts (₹1 Cr at the
src/ui/views/ranking_view.py:733:    # An index takes the possessive ("the Nifty 1000's 3 stocks"); a list does not ("the > ₹2,000 Cr's" read badly).
src/ui/views/ranking_view.py:735:    # list is still > ₹2,000 Cr outside the 750, so the bracket says so.
src/ui/views/ranking_view.py:736:    lists = {"> ₹2,000 Cr": "the Ultra Nano Cap list (> ₹2,000 Cr until January)",
src/ui/views/ranking_view.py:825:    """{uni} for the chosen system: "750", "1000", "> ₹2,000 Cr list". The Nifty 1000 without NSE's list on disk
src/ui/views/sector_view.py:44:# The > ₹2,000 Cr list and Combined carry TradingView's sector in "Industry" (docs/THREE_SYSTEMS.md), so their
src/ui/views/stock_view.py:41:    "NANO250": "Nano Cap", "NANO": "> ₹2,000 Cr",   # S175 / S194: our own groups, not NSE indices
src/ui/views/stock_view.py:421:    note = (f"The company's reported results, {res.basis}, in ₹ Cr (EPS in ₹), each quarter against the same quarter "
src/ui/views/stock_view.py:428:            f'<th scope="col" class="n">{sales}, Cr</th><th scope="col" class="n">YoY</th>'
src/ui/views/stock_view.py:429:            f'<th scope="col" class="n sp-wide">{lead}, Cr</th><th scope="col" class="n sp-wide">YoY</th>'
src/ui/views/stock_view.py:430:            '<th scope="col" class="n">Net profit, Cr</th><th scope="col" class="n">YoY</th>'
src/ui/watchlist_lines.py:69:    """A system's name in a sentence: "the Nifty 750", "> ₹2,000 Cr", "Combined"."""
src/ui/watchlist_lines.py:198:SYSTEM_TAGS = {"NANO": "> ₹2,000 Cr", "NANO250": "Nifty 1000"}
src/ui/watchlist_lines.py:430:            # The list is every stock of ₹2,000 Cr or more OUTSIDE the 750 (docs/THREE_SYSTEMS.md): a ₹18 lakh Cr
src/ui/watchlist_lines.py:431:            # 750 stock read "Not a member of > ₹2,000 Cr list" with no reason (S193 B).
src/ui/watchlist_lines.py:451:    """'2 of your symbols are not in the Nifty 750: 1 was renamed, 1 is in > ₹2,000 Cr.' (a count is a figure, rule 11)"""
static/dash_charts.js:22:// ₹ crore in Indian words, as dashboard_home_view.cr writes them (PAGE_DESIGN 3a rule 2; S193 E): ₹1.34 lakh Cr,
static/dash_charts.js:23:// ₹38,000 Cr, ₹954 Cr; the readout printed "+₹1,34,230" with no unit.
static/dash_charts.js:25:  if (a >= 100000) return s + '₹' + rnd(a/100000, 2).toFixed(2) + ' lakh Cr';
static/dash_charts.js:26:  if (a >= 1000) return s + '₹' + (rnd(a/1000)*1000).toLocaleString('en-IN') + ' Cr';
static/dash_charts.js:27:  return s + '₹' + rnd(a).toLocaleString('en-IN') + ' Cr'; };
static/lightweight-charts.standalone.production.js:7:!function(){"use strict";const t={title:"",visible:!0,hitTestTolerance:3,lastValueVisible:!0,priceLineVisible:!0,priceLineSourc
```

## `bps|basis point` (105 hits)
```
research/compare_existing_vs_profile2.py:294:                cost_bps=COST_BPS,
research/compare_existing_vs_profile2.py:316:                "friction_bps": float(res["stats"]["cost_drag_total"]) * 10_000.0,
research/compare_existing_vs_profile2.py:379:            f"{r['friction_bps']:.0f} bps |"
research/compare_existing_vs_profile2.py:553:                "friction_bps": runs[k]["friction_bps"],
research/evaluate_recent_horizons.py:272:                cost_bps=COST_BPS,
research/evaluate_recent_horizons.py:296:                # window's cumulative return. Not turnover x cost_bps: that sum
research/evaluate_recent_horizons.py:298:                "friction_bps": float(res["stats"]["cost_drag_total"]) * 10_000.0,
research/evaluate_recent_horizons.py:352:        f"| Friction | {COST_BPS:.0f} bps × one-way turnover, charged on the "
research/evaluate_recent_horizons.py:457:            f"{r['total_turnover']:.1f}% | {r['friction_bps']:.0f} bps | {holds} |"
research/evaluate_recent_horizons.py:595:                "friction_bps": r["friction_bps"],
scripts/audit_baseline.py:155:        cost_bps=float(DEFAULT_TRANSACTION_COST_BPS), buffer_n=int(top_n * 2.0),
scripts/build_backtest_reference.py:5:30 bps a round trip (src/engine/backtest_page.py). Re-running it four more times
scripts/build_backtest_reference.py:10:  - the monthly reset, 60 and 100 bps a round trip (the same window);
scripts/build_backtest_reference.py:59:        sector_map=_industries(frame.columns), cost_bps=cost, buffer_n=CFG["buffer_n"],
scripts/canonical_parity_check.py:376:            cost_bps=float(DEFAULT_TRANSACTION_COST_BPS), buffer_n=int(top_n * 2.0),
scripts/glossary_audit.mjs:67:  // bps is for costs; a gap between returns is pts. A sentence with bps and a gap word, and no cost word, is a finding.
scripts/glossary_audit.mjs:68:  '4 "bps" for a gap between returns': t => t.split(/(?<=[.!?])\s+|\n/).filter(s => /\bbps\b/.test(s)
scripts/glossary_audit.mjs:70:    && !/cost|brokerage|slippage|charge|impact|fee|spread|stamp|STT|round trip|basis points/i.test(s)).map(s => s.slice(0, 90)),
scripts/research/backtest_mockup_numbers.py:11:            52W high, Sharpe score, 30 bps, six-monthly reset rule applied from
scripts/research/backtest_mockup_numbers.py:14:  cost60 / cost100   the page run at 60 and 100 bps a round trip
scripts/research/backtest_mockup_numbers.py:58:        stock_cap=0.05, sector_cap=0.40, sector_map=record_sector_map(cols), cost_bps=cost,
scripts/research/cost_and_index_tax.py:4:S123  The History backtest at 30, 50 and 75 bps a round trip, for the record's
scripts/research/cost_and_index_tax.py:49:        for bps in COSTS:
scripts/research/cost_and_index_tax.py:50:            rr.cfg["cost_bps"] = bps
scripts/research/cost_and_index_tax.py:51:            rr.COST = bps / 1e4 / 2
scripts/research/cost_and_index_tax.py:61:                "window": label, "cost bps": bps,
scripts/research/ema_cross.py:8:     (the record's rules, Nifty 500 as it stood, Jan 2010 to date, 30 bps).
scripts/research/ema_cross.py:10:     below slow) and the money earns 6.5% a year until the next rebalance; 30 bps on the sale. Same replay as
scripts/research/exit_universes.py:8:             and 40% industry caps, monthly reset, 30 bps)
scripts/research/fixed_buys.py:10:Same selection, filters, buffer, 30 bps on every trade, NSE long adjusted closes.
scripts/research/fixed_buys.py:53:              config_weights=cfg["config_weights"], cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"],
scripts/research/let_winners_run.py:8:equal shares. Same selection, filters, buffer, costs (30 bps on one-way
scripts/research/let_winners_run.py:46:              cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"], stock_cap=cfg["stock_cap"],
scripts/research/loose_exit_checks.py:3:Books (Nifty 500 as it stood, Jan 2010 - Nov 2026, 20 holdings, 30 bps, the record's buying rules):
scripts/research/loose_exit_checks.py:74:    def step(wts, prev_weights, columns, cost_bps):
scripts/research/loose_exit_checks.py:75:        out = orig_step(wts, prev_weights, columns, cost_bps)
scripts/research/loose_exit_checks.py:92:                  weight_method=cfg["weight_method"], config_weights=cfg["config_weights"], cost_bps=cfg["cost_bps"],
scripts/research/momentum_abc_overlays.py:16:the top 40; buy-and-hold inside the month; 30 bps on every rupee traded.
scripts/research/rebalance_rules_after_tax.py:12:The backtester runs each rule (same selection, filters, buffer, 30 bps). A share-lot
scripts/research/rebalance_rules_after_tax.py:39:COST = 0.003 / 2           # the backtest charges 30 bps on one-way turnover (sum|dw|/2)
scripts/research/rebalance_rules_after_tax.py:164:    def step(wts, prev_weights, columns, cost_bps):
scripts/research/rebalance_rules_after_tax.py:165:        out = orig_step(wts, prev_weights, columns, cost_bps)
scripts/research/rebalance_rules_after_tax.py:175:                 config_weights=cfg["config_weights"], cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"],
scripts/research/residual_momentum.py:8:  strategy's shape (gates + keep-in-top-40, 30 bps), it beats the site's composite
scripts/research/residual_momentum.py:114:    """Top-N equal weight, monthly; keep holdings while in top BUF; 30 bps on turnover."""
scripts/research/rs_daily_exit.py:7:   cost 30 bps on its weight. The same replay WITHOUT exits is the comparison, so both carry the same simplifications
scripts/research/rs_supertrend.py:10:            reset, 30 bps: the same run as let_winners_run.py "history / reset to 5%".
scripts/research/rs_supertrend.py:104:              cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"], stock_cap=cfg["stock_cap"],
scripts/research/score_skip_engine.py:6:high, lookback weights 10/30/30/20/10, 5% stock / 40% sector caps, 30 bps), with
scripts/research/score_skip_engine.py:55:        cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"], stock_cap=cfg["stock_cap"],
scripts/research/verify_exit.py:9:   history, not the backtester; gates computed here; equal weight, no industry cap, 30 bps on rupees traded,
scripts/research_lookback_sweep.py:61:    stock_cap=0.05, sector_cap=0.40, cost_bps=30.0, buffer_n=40, score_method="sharpe",
scripts/s198_measure.py:24:     at 60 and 100 bps a round trip for the small-cap lists.
scripts/s198_measure.py:68:# The systems run, each with the record's sector key and its costs (bps a round trip).
scripts/s198_measure.py:69:# The record's cost is 30 bps; 60 and 100 are the small-cap lists' "costs for this
scripts/s198_measure.py:85:# results"). Decided by rule, owner to confirm (docs/TODO.md S198). At 60 bps a
scripts/s198_measure.py:89:PASS_RULE = {"cost_bps": 60.0, "beats": "nifty_total_market", "max_dd_vs": "nano_today",
scripts/s198_measure.py:378:        "cost_bps": cost, "hold_cap_from": None,
scripts/s198_measure.py:388:        return {"system": system, "cost_bps": cost, "error": "no result (insufficient history?)"}
scripts/s198_measure.py:393:    out = {"system": system, "cost_bps": cost, "from": f"{s.first:%Y-%m-%d}", "to": f"{s.last:%Y-%m-%d}",
scripts/s198_measure.py:417:    c = PASS_RULE["cost_bps"]
scripts/s198_measure.py:418:    pick = {(r["system"], r["cost_bps"]): r for r in runs if "error" not in r}
scripts/s198_measure.py:498:          "| System | Cost bps | From | To | A year | Nifty TM a year | Lead pts | Max DD | Months ahead | "
scripts/s198_measure.py:502:            L.append(f"| {SYSTEMS[r['system']]['name']} | {r['cost_bps']:.0f} | {r['error']} |||||||| ")
scripts/s198_measure.py:504:        L.append(f"| {SYSTEMS[r['system']]['name']} | {r['cost_bps']:.0f} | {r['from']} | {r['to']} | "
scripts/s198_measure.py:624:            out["backtest"].append({"system": "ultra_nano", "cost_bps": 30.0, "error": "window under a month"})
scripts/s198_measure.py:629:                    print(json.dumps({k: r.get(k) for k in ("system", "cost_bps", "a_year", "max_drawdown",
src/engine/backtest_export.py:77:    cost_bps: float
src/engine/backtest_export.py:268:    add("Costs", "Trading cost", f"{spec.cost_bps:g} bps a round trip, on one-way turnover",
src/engine/backtester.py:491:    cost_bps: float,
src/engine/backtester.py:505:    # period used sum|dw|/2, so the same `cost_bps` priced two different
src/engine/backtester.py:511:    # sum|dw|/2 is one-way turnover, which is what `cost_bps` is documented
src/engine/backtester.py:513:    # nothing, i.e. half a round trip, so 0.5 -- 15 bps at the default, not
src/engine/backtester.py:518:    friction_drag = turnover_period * (cost_bps / 10000.0)
src/engine/backtester.py:677:    turnover per rebalance, about 12.5 bps a year of cost never charged --
src/engine/backtester.py:1061:    cost_bps: float = 30.0,
src/engine/backtester.py:1490:            wts, standing_weights, prices.columns, cost_bps
src/engine/backtester.py:2012:                float((_nf - _st).abs().sum() / 2.0) * (cost_bps / 10000.0))
src/engine/backtester.py:2118:    # `turnover x cost_bps` on each fill. The live month-to-date charged
src/engine/backtester.py:2134:        mtd_cost = mtd_turnover * (cost_bps / 10000.0)
src/engine/portfolio_history.py:40:        cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"], stock_cap=cfg["stock_cap"],
src/engine/track_record.py:63:    "cost_bps": 30.0,
src/engine/track_record.py:372:        "cost_bps": cfg["cost_bps"],
src/ui/views/backtest_view.py:79:                config_weights=s["weights"], cost_bps=s["cost_bps"], buffer_n=s["buffer_n"],
src/ui/views/backtest_view.py:383:                "Trading cost (bps a round trip)", min_value=0.0, max_value=300.0,
src/ui/views/backtest_view.py:385:                help="30 bps: about 22 bps of it is statutory (STT 0.1% each side, stamp duty 0.015% on the "
src/ui/views/backtest_view.py:456:        "buffer_n": max(int(keep_rank), int(top_n)), "cost_bps": float(cost),
src/ui/views/backtest_view.py:472:            and s["cost_bps"] == cfg["cost_bps"] and s["ema_period"] == cfg["ema_period"]
src/ui/views/backtest_view.py:516:    items.append(f"{s['cost_bps']:g} bps a round trip")
src/ui/views/backtest_view.py:558:            f"month, {_d(sm.first)} to {_d(sm.last)}, on NSE’s closes, after {f['s']['cost_bps']:g} bps a round trip. "
src/ui/views/backtest_view.py:882:        items = [("As tested", "six-monthly reset, 30 bps", sm.a_year, True, "as_tested"),
src/ui/views/backtest_view.py:884:                 ("Costs 60 bps", "a round trip", r.get("cost_60"), False, "cost_60"),
src/ui/views/backtest_view.py:885:                 ("Costs 100 bps", "a round trip", r.get("cost_100"), False, "cost_100"),
src/ui/views/backtest_view.py:924:                  '<p class="dh-note">These settings are not the default, so the stored tests (60 and 100 bps, the monthly reset, '
src/ui/views/backtest_view.py:980:        ("Costs", f"{f['s']['cost_bps']:g} bps a round trip: about 22 statutory, the rest for the spread, which has not been "
src/ui/views/backtest_view.py:1055:        if c == "costs":   # in bps, as the page states its costs ("30 bps a round trip"); 0.15% read as two decimals
src/ui/views/backtest_view.py:1056:            return f'<td class="dh-num">{float(v) * 100:.0f} bps</td>'
src/ui/views/backtest_view.py:1070:            'trading cost, in basis points of the book.</p></div>']
src/ui/views/backtest_view.py:1307:        cost_bps=s["cost_bps"], stock_cap=stock_cap, sector_cap=sector_cap, weights=tuple(s["weights"]),
src/ui/views/guide_view.py:60:    top_n, buffer_n, cost = int(cfg["top_n"]), int(cfg["buffer_n"]), float(cfg["cost_bps"])
src/ui/views/guide_view.py:200:<li><b>Costs:</b> {cost:.0f} basis points for a round trip (buying and later selling), charged on what
src/ui/views/guide_view.py:261:"bps" (basis points, hundredths of a point) is kept for costs.</dd>
src/ui/views/guide_view.py:267:<dd>{cost:.0f} basis points a round trip, meant to cover brokerage, exchange and SEBI fees, GST on them,
src/ui/views/guide_view.py:269:the buy) take about 22 bps of it; what is left pays the spread, which has not been measured. The
src/ui/views/guide_view.py:270:Backtest page re-runs the record's rules from 2010 at 60 and 100 bps every week (section 4). Capital-gains
```

## `format_pct|fmt_pct|pct_str|_pct\(|fmt_signed|signed_pct` (19 hits)
```
scripts/s198_measure.py:433:def _pct(v, d=1):
scripts/s198_measure.py:505:                 f"{_pct(r['a_year'])} | {_pct(r['context'].get('nifty_total_market'))} | "
scripts/s198_measure.py:506:                 f"{'–' if r['lead_pts'] is None else format(r['lead_pts'], '+.1f')} | {_pct(r['max_drawdown'])} | "
src/engine/backtest_export.py:103:def _pct(x: float, digits: int = 0) -> str:
src/engine/backtest_export.py:169:    weights_txt = ", ".join(f"{m}M {_pct(w / wsum)}" for m, w in zip(horizons, spec.weights))
src/engine/backtest_export.py:217:    add("Entry rules", "3. 52-week-high filter", f"Close at least {_pct(high)} of the 52-week high (the last 12 months of closes)", "Evaluated on 
src/engine/backtest_export.py:219:        add("Entry rules", "All-time-high filter", f"Close at least {_pct(spec.ath_pct)} of the highest close on file",
src/engine/backtest_export.py:237:            f"What a {_pct(spec.sector_cap)} industry cap allows at {_pct(spec.stock_cap)} a stock; "
src/engine/backtest_export.py:247:    add("Exit rules", "Reason: Failed 52W High Filter", f"Closed below {_pct(x_high)} of its 52-week high on T")
src/engine/backtest_export.py:249:        add("Exit rules", "Reason: Failed ATH Filter", f"Closed below {_pct(x_ath)} of its highest close on file, on T")
src/engine/backtest_export.py:258:    add("Sizing", "Stock cap", _pct(spec.stock_cap, 1), "A hard limit: never raised")
src/engine/backtest_export.py:260:        add("Sizing", "Holding cap", _pct(spec.hold_cap, 1),
src/engine/backtest_export.py:262:    add("Sizing", "Industry cap", _pct(spec.sector_cap, 1) if spec.has_industry_map else "Not applied",
src/engine/backtest_export.py:265:    add("Sizing", "Cash", f"Up to {_pct(cash, 1)} of the book" if cash > 1e-6 else "None",
src/engine/momentum.py:82:def compute_ffill_pct(raw_df: pd.DataFrame | None,
src/engine/momentum.py:174:        self.ffill_pct: pd.Series = compute_ffill_pct(prices_df)
src/ui/page_kit.py:249:    return _pct(v, signed_=signed)
src/ui/views/qualified_view.py:24:def _pct(v: float | None) -> str:
src/ui/views/sector_view.py:118:def _pct(v) -> str:
```
