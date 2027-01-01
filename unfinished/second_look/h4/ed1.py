def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('static/newlook/pages/stock/page.js',[
 # 1: one meaning for the distance to the line, the Screener's and the table's below it
 ("<span><b>${un(g.gap,0)}</b> above the line. The rule looks once a month, so it can fall much further before it is sold; there is no stop-loss.</span>",
  "<span>It can fall <b>${un(g.gap,0)}</b> before it reaches the line. The rule looks once a month, so it can fall much further before it is sold; there is no stop-loss.</span>"),
 # 2: the last close is called its highest where it is that, and not where we have a few closes of it or the picture shows a part of its years
 ("w0.stuck?'stuck':ih===N-1?ph?'highest':'its highest close':day(end.t).replace('\\u00a0',' ')",
  "w0.stuck?'stuck':ih===N-1?w0.few||AH&&AH[0]>end.c*1.0005?ph?'highest here':'the highest of these':ph?'highest':'its highest close':day(end.t).replace('\\u00a0',' ')"),
])
edit('src/newlook/lib/stock_words.py',[
 ('''    life = f.whole_life and not ever
''','''    life = f.whole_life and not ever
    came = bool(ever) and not doubt and f.whole_life and month(ever) != month(p["from"]) and pd.Timestamp(ever) < pd.Timestamp(p["from"])      # it was traded elsewhere before the day the line begins (EFC from 2008, on the NSE since August 2025)
    here = "since it came to the NSE" if came else "since it was listed"
'''),
 ('''    begin = f"; our prices begin in {month(ever)}" if ever and not doubt else ""
''','''    begin = (f", before it came to the NSE in {month(p['from'])}" if pd.Timestamp(top[1]) < pd.Timestamp(p["from"]) else f"; we know its closes since {month(ever)}") if came else f"; our prices begin in {month(ever)}" if ever and not doubt else ""
'''),
 ('''    unsure = " Its highest close ever''','''    if late:
        whole = f"Its {name}{late}, {price(top[0])}, was "
    now_ = "Today\\u2019s" if today else "Its last"
    unsure = " Its highest close ever'''),
 ('''f"The price was first this high in {month(p['first'])}." if old and not high else "")''','''f"{now_} price was first reached in {month(p['first'])}." if old and not high else "")'''),
 ('''        w["h3"] = f"{up_down(y[2])}." + (f" The market {moved(y[3])}." if y[3] is not None else "")
    else:
        since = "since it was listed" if f.whole_life else''','''        w["h3"] = f"{up_down(y[2])}." + (f" The market {moved(y[3])}." if y[3] is not None else "")
    elif w["few"]:                  # a handful of closes of a share with years behind it: neither a change nor a highest close of its own can be told from them (Globe International Carriers, 31% under its close of February)
        k, at = p["sessions"], f.traded_since
        w["k1"] = f"We have {number(k)} close{'s' if k != 1 else ''} of it"
        w["l1"] = f"They begin on {day(p['from'], True)}. How it did before, and in a year, we cannot say."
        w["h1a"] = f"We have only its last {number(k)} closes." if k != 1 else "We have only its last close."
        w["s1"] = (f"The highest of them, {price(p['hi'][0] if p['hi'] else top[0])}, is of {day(p['hi'][1] if p['hi'] else top[1])}. " if k != 1 else "") + (f"It has been on the NSE since {month(at)}, so it may have stood much higher before." if at is not None else "It may have stood much higher before.")
        w["h3"] = ""
    else:
        since = here if f.whole_life else'''),
 ('''    w["spanall"] = "Since listing" if f.whole_life else''','''    w["spanall"] = "All we have" if came else "Since listing" if f.whole_life else'''),
 ('''    if 20 <= fell < 30 and back and None not in back:''','''    if 20 <= fell < 30 and back and None not in back and kind != "gone":          # what is not listed any more has no year before it (Hindware)'''),
 ('''    less = abs(b) < abs(now)
    return f" <b>The {sg(now)} {'shrinks' if less else 'grows'} even''','''    less = abs(b) < abs(now)
    turns = round(abs(a)) > round(abs(now)) if less else round(abs(a)) < round(abs(now))          # first the one way, then the other (Concord Biotech)
    return f" <b>The {sg(now)} {'changes' if turns else 'shrinks' if less else 'grows'} even'''),
])
