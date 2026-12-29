# The theme: one file for the whole site

`src/theme.css` holds every colour, size and shared part; `src/theme.js` holds what every page's script needs. A page's own files hold only what that page alone needs. Change the look in the theme and all twelve pages change.

## How a new page starts
1. Copy `src/sample.body.html` and `src/sample.js` to `<page>.body.html` and `<page>.js`. Add `<page>.css` only when a part is truly the page's own.
2. Keep the parts you need, in the order of the zones: `z1`, `z2`, `z3`, `deep`, footer. Give each tab's part `tab-a`, `tab-b`, `tab-c`, `tab-d` in the order of the tabs: four at most, each one short word (44 px beside the free 140 px at 320 px).
3. The script ends by waking the parts, in this order: `const fold=folds();fold();render();header();` then the page's choices, then `slimBar();tabs();`. When the phone's width is crossed: `fold();render()`.
4. `node one_page.js <page>` writes `<page>.html`, one file without network. `node theme_check.js <page>` must say 0 faults.
5. Look at it at 320, 390, 768 and 1440 px, by day and by night, folds closed and open. Touch every chart.

## Colours: one meaning each
Contrast is given for words and marks on the zones z1 / z2 / z3 by day, then on the dark part by day, then on z1 / z2 / z3 / z4 by night. Words need 4.5, marks 3.
| Name | Its one meaning | Where; where not | Day | Night, and the dark part | Day on z1/z2/z3 | Dark part | Night on z1/z2/z3/z4 |
|---|---|---|---|---|---|---|---|
| `--z1` | the first ground: today's answer, header, footer | ground only | #FBFDFC | #0C1C1F | | | |
| `--z2` | the second ground: the page's own subject | ground only | #EDF5F3 | #0F2529 | | | |
| `--z3` | the third ground: what stands behind it | ground only | #DCEAE7 | #143035 | | | |
| `--z4` | the dark part: the long run, replays, limits | ground only, last before the footer | #052E35 | #03191D | | | |
| `--bg` | the ground one stands on now | rims and halos; never write z1 for it | follows the zone | follows | | | |
| `--ink` | words, axes that count, the thing being read | all words | #0C2529 | #EAF5F3 | 15.7/14.4/12.9 | 13.0 | 15.7/14.3/12.5/16.2 |
| `--ink2` | second words, and grey for what one compares with | notes, axis words, ranges; not a series of its own | #3F5A5B | #A9C6C6 | 7.3/6.7/6.0 | 8.0 | 9.6/8.8/7.7/10.0 |
| `--hair` | a thin line between things | lines only, never words | ink at 16% | ink at 20% | 1.4 | 1.8 | 1.8 |
| `--soft` | a quiet ground: under a choice, under the pointer | never the only sign of a state | ink at 7% | ink at 9% | 1.1 | 1.3 | 1.3 |
| `--yours` | **the list** | lines, bars, dots, keys; **not words by day**, not "good", not a warning | #C86A00 | #E08C0A | 3.7/3.4/3.1 | 5.5 | 6.6/6.0/5.3/6.8 |
| `--yours-t` | the list, said in words | a name beside its line | #8F4900 | #F0A02C | 6.6/6.1/5.4 | 6.7 | 8.1/7.4/6.5/8.4 |
| `--mkt` | **the market** (the Nifty 500, its shares, its groups of shares) | lines, bars, dots, keys; not "up", not a link | #00698F | #3FA3C8 | 6.0/5.5/5.0 | 5.0 | 6.1/5.5/4.8/6.3 |
| `--mkt-t` | the market, said in words | a name beside its line | #00587A | #6CC0E0 | 7.7/7.1/6.3 | 7.1 | 8.5/7.8/6.8/8.8 |
| `--mktp` | **a part of the market** (a sector, a size, an index) beside the whole | bars, dots, lines; where the Nifty 500 does not stand in the same picture, the parts take `--mkt`, as on the Dashboard (S365, 30 Dec) | #3F88A6 | #2F86A5 | 3.9/3.6/3.2 | 3.5 | 4.2/3.9/3.4/4.4 |
| `--mktl` | market shares outside what is counted | only beside `--mkt` dots, never alone | #6FAAC2 | #2C6C86 | 2.5/2.3/2.1 | 2.5 | 3.0/2.7/2.4/3.1 |
| `--fill` | **something is due** | the yellow head, the day of the list, a quarter strong in a warning; never small on a pale ground | #FFB320 | same | 1.8/1.6/1.4 | 8.1 | 9.8/8.9/7.8/10.1 |
| `--onfill` | words on yellow (`--onfill-hair` a line on it, `--fill-pale` #FFF4DC a box on it) | on yellow only | #0C2529 | same | 8.9 on yellow, 14.7 on pale | | |
| `--focus` | the ring round what the keys have reached | nowhere else | = ink | = ink | as ink | as ink | as ink |
| `--t1`..`--t4` | the phone's tabs, one step from the part they lie on | tabs; `t4` also the slim bar | #E6F0EE #DAE8E5 #C9DCD8 #0D3E47 | #132B2F #17343A #1C3F45 #0B2C32 | its words 5.2 or more | 6.4 | 6.3 or more |
| `--page-ink`, `-ink2`, `-hair`, `-yours`, `-mkt` | the pale page's own set | a pale piece inside the dark part | as above | as above | | | |
| `--edge`, `--rim` | the rim of an empty box; of a mark being read | dark part only | | ink2 at 60%; #052E35 | | 3.8 | 4.3 |

There is **no colour for up or down**: the sign (`+`, a real minus) and the side of the zero line say it. `--tint1`, `--tint2`, `--pale` are strengths of a fill, not colours. Every value stands once, at the top of theme.css.

## Type
| Name | px | Its job | | Name | Its job |
|---|---|---|---|---|---|
| `--f-min` | 14 | the smallest there is | | `--f-h3` 24 | a small heading (`h3`, `.h3`) |
| `--f-small` | 15 | second line under a name, table head | | `--f-fig` 28 | a figure in a row of facts |
| `--f-note` | 15.5 | notes, reading line, line under a picture | | `--f-h2` 29 to 44, phone 31 | the heading of a part (`.big2`) |
| `--f-plain` | 16 | a doubt; a warning on the phone | | `--f-big` 34 to 58, phone 34 | the page's largest picture (`.big`) |
| `--f-body` | 17 | every sentence | | `--f-hero` 38 to 54, tablet 35, phone 38 | the one figure the page is about |
| `--f-lead` | 19 | the one sentence under a heading | | `--f-h1` 46 to 90, phone 33 to 48 | the headline |
| `--f-h4` | 20 | a heading inside a picture's group | | `--pic-word/name/fig/big` 14/15/16/24 | words in a picture, px |

Letters: Anek. Weights: `--w-text` 400, `--w-quiet` 500, `--w-name` 600, `--w-strong` 650, `--w-h2` 660, `--w-big` 680, `--w-h1` 700, `--w-on` 750 (the tab one stands on). Names with an x (`--fx-`, `--picx-`, `--wx-`, `--rx-`) lie between two steps; only the Dashboard keeps them, and the check refuses the sizes elsewhere.

## Space, corners, widths, motion
Space: `--s1` 4, `--s2` 8, `--s3` 12, `--s4` 16, `--s5` 24, `--s6` 36, `--s7` 56, `--s8` 88 (phone: s5 20, s6 26, s7 36, s8 56). `--gut` is the page's side margin (phone 16). Corners: `--r-mark` 2 px, `--r-small` 4, `--r-box` 6.4, `--r-panel` 9.6, `--r-pill`. Widths, stated once at the top of theme.css: 360, 768, 1024, 1200 px. Motion: tabs' colour .25 s, slim bar .2 s, a changed picture .22 s, a mark that travels .28 s, a line drawn once 1.1 s; none when the reader asks for less.

## Shared parts (all of them stand in sample.html)
```html
<!-- zone and part: heading, one sentence of at most 25 words, the picture, the rest. Also .part.full (picture under the words), .low, .after-pic -->
<section id="two" class="zone z2 tab-b" tabindex="-1" aria-labelledby="h2"><div class="wrap"><div class="part">
  <h2 id="h2" class="big2">What the picture shows</h2><p class="say one">One sentence.</p>
  <figure id="c-one" class="viz pic"></figure>   <!-- several things in the picture's place: <div class="pic stack"> -->
  <details class="rest"><summary>What the fold holds</summary><div class="more"><p class="say">…</p></div></details>
</div></div></section>
<!-- fold for something looked up: its line carries the answer -->
<details class="look"><summary><b>The question</b> <span>The answer.</span></summary><div class="more"><h2 class="h3 deskhead">The question</h2><p class="say">…</p></div></details>
<!-- head of a page; .lit makes it yellow on a day when something is due. em: li the list, mk the market, date a date -->
<div class="lead-band"><div class="wrap"><p class="kick"><b>Page</b></p><h1>The <em class="li">list</em> is …</h1><p class="intro">…</p></div></div>
<!-- header: copy it whole from sample.body.html. .menu the site's pages, .seg the one choice the page follows, .stops the tabs, .asof the date of the prices -->
<div class="seg"><label><input type="radio" name="list" value="a" checked><span>First</span></label> … </div>
<nav class="stops" id="stops"><a href="#one" aria-current="true"><b>One</b></a><a href="#two"><b>Two</b></a></nav>
<!-- chips: a question put to one picture; .turns keeps the place of a sentence that changes -->
<fieldset class="chips"><legend class="vh">What to ask</legend><label><input type="radio" name="ask" checked><span>First</span></label> … </fieldset>
<!-- links, button, tick, end of a part -->
<p class="out"><a href="…">Where it leads <svg class="ic"><use href="#i-right"/></svg></a></p>   <button class="btn" type="button">Show all</button>
<label class="tick"><input type="checkbox" aria-label="I hold X"><span></span><em>I hold this share</em></label>
<aside class="stop"><div class="wrap"><p><b>That is today.</b></p><a class="on-link" href="#two">Next</a></div></aside>
<!-- words: a doubt, a note, a warning, since when, a made-up day, from here on real figures, how a result was made (k-live, k-after, k-replay) -->
<p class="sure"><b>How sure?</b> …</p>  <p class="fine">…</p>  <p class="from">Since …</p>  <span class="ex">Example</span>  <p class="real">…</p>
<div class="box"><svg class="ic"><use href="#i-care"/></svg><div><p><b>Most urgent first.</b> …</p></div></div>
<p class="replay-tag"><span class="tag"><svg class="ln"><use href="#k-replay"/></svg>Replay, not a real record</span> Of what</p>
<!-- keys and marks: a bar is the list, a diamond the market, a round dot one share, a thin line something to compare with -->
<i class="key yours"></i>The list  <i class="key mkt"></i>Nifty 500   <i class="li"></i> <i class="ix"></i> <i class="mom"></i>
<!-- table, facts -->
<table class="tbl num"><thead><tr><td></td><th scope="col">Head</th></tr></thead><tbody><tr><th scope="row">Name</th><td>+1.2%</td></tr></tbody></table>
<dl class="facts"><div><dt>Name<small>when</small></dt><dd>12.3%</dd></div></dl>
```
**A chart** (`frame`, in theme.js) gives the reading line, the slider for finger, pointer and arrow keys, the words under it and the Figures table:
```js
frame($('#c-one'),{n:R.length, read:'Read the chart day by day', label:'What it shows, in words',
  tip:i=>({h:day(R[i][0]), r:[['var(--yours)',sg(R[i][1]),'The list'],['var(--mkt)',sg(R[i][2]),'Nifty 500','thin']]}),  // date, then every line's value
  how:'the thicker line is the list.', table:{head:[…],rows:[…]},      // near:true and rest:{h,r:[]} for bars and dots
  draw(w,g){ … return{h,svg:s+'<g class="cur"></g>',x,top,bot,cur:i=>VL(x(i),top,bot)+tip(x(i),y(i),'var(--yours)')}}});
```
`trace(points,'yours' | 'mkt' | 'yours replay')` a line, `bar(x,y,w,h,'yours' | 'mkt' | 'mkt open')`, `T` words, `H` and `VL` lines, `ring` a ticked share. `change(render,'Now showing …')` redraws after a choice and holds what stands in the middle of the screen; `holds('#mine')` adds what may be held. Focus ring, print, less motion and the reader's own colours need nothing from a page. The footer (`.foot`, `.ages`, `.kinds`, `.legal`) is copied whole.

## Not in the theme yet
- Still the Dashboard's own (`page.css`, its scripts), and likely to be asked for: the strip with the list, the index and a range (`.strip`), today beside a usual day (`.ut`), room before a rule (`.lol`), a row that opens on the phone (`.row`), the four days (`.days`), names set beside dots (`place`, `settle` in list.js), the count of trading days late (base.js). When a second page needs one, move it into the theme; never copy it.
- No page has drawn these yet: a text field, a select, a long table with many columns, a chart of one share's price. They go into the theme first, then onto the page.

## Clashes with today's site (`src/ui/tokens.py`), and the rule for the new one
| Today | New | Rule |
|---|---|---|
| Blue `up` #1D5FA6 is a gain | blue is the market | no colour for a gain; the sign says it. No blue figure for "up" on any page |
| Rust `down` #A4441A is a loss | orange is the list, and lies close to rust | no colour for a loss, never rust or red |
| `caution` #B54708 for late data | orange is the list | late or wrong data: the warning box with its sign, or yellow |
| The book is ink, solid | the list is orange, solid | **decide**: is the model book "the list"? Proposed: yes, orange |
| Nifty Total Market grey and **dashed** | dashed is a replay, always | no dash for an index; grey (`--ink2`) thin and solid, named |
| Nifty 500 violet | blue | blue on every page |
| Momentum 50 olive | grey, one of a range | grey bar (`.mom`), named; never a colour of its own |
| 50-day teal, 200-day wine, Indian funds' flows warm grey | no such names | **decide** on the stock and Market pages: ink at two thicknesses, named at the line's end, before any new colour |
| Six greys for company sizes; ink, blue, grey, then dashes for many lines | none | sizes are named rows with twin bars, not six greys; past two lines, small pictures side by side |
| Smallest words 12 px, tables 13.5 | 14 | nothing under 14; a wide table drops columns on the phone, it does not shrink |
| Three families (sans, serif, mono) | one, Anek | figures in columns: `.num`, not a mono letter |
| Corners 4 px, three shadows | corners by name, no shadow | something that floats has an ink border |
| One white ground, by day only | four grounds, day and night | a page never writes white |

## Nearly the same: what I would merge once pixels may change
- **Two meanings.** Blue also draws studies of past prices that are not the market (the 50 strongest, the jumpiest shares, the top 20 that fade): a third, grey role. Orange also draws lost savings and finished months. The index is a blue diamond everywhere but on the page of dots, where it is ink.
- **Colours.** `t2` and `z3` differ by two steps (#DAE8E5, #DCEAE7): one. `mkt` passes 4.5 on every ground: `mkt-t` can go. The quiet ground is 9% in the dark part, 12% on the slim bar: 9. `--rim` keeps the day's ground by night: use `--z4`.
- **Sizes.** 14, 14.5, 15, 15.5, 16, 16.5, 17, 17.5, 18, 19, 20: keep 14, 15, 17, 19. 30.4, 32, 33.6, 35.2, 36, 37.6: one hero figure with one phone step. In pictures 14 to 20: keep 14, 16, 20.
- **Weights.** Thirteen: keep 400, 500, 600, 680. **Line heights.** Nineteen from 1 to 1.5: keep 1.05, 1.2, 1.35, 1.45. **Letter widths.** 80 to 92%: keep 86.
- **Lines.** The market is 1.75, 2, 2.25 and 2.5 thick, the list 2, 3, 3.5 and 4.5, a replay dashed 8 5, 7 5 and 4 3: one each. **Corners.** Twelve: keep 2, 4, 6, 10 and the pill.
- The words in pictures are px, the rest rem: a reader who enlarges only the text enlarges only the rest.
- Faults kept because no pixel may change: where the reader sets his own colours, the chosen part of `.seg` and the days that are due look like the others (only their weight differs).
