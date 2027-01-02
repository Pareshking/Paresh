# Figures of two past days, to look at pictures with (S423). Not to be merged.

The figures of Dashboard, Actions and Portfolio as the site would have made them on the evenings of 23 March and 8 April 2026, with the new
pages' code of 1 January 2027. `render.js` draws a page from them in Chromium, without a network and without the site's own letters (its letters are
a little wider).

From the folder of the repository, with the page files of the branch to be looked at in `static/newlook`:

    EL='#c-moves' node files/render.js actions files/2026-03-23/actions.json tm 390 - /tmp/out

The arguments: page, figures, list (`tm`, `n1000`, `small`), width, `-`, where to write. It writes the words to `<out>.txt` and, when `EL` names a
part of the page, its picture to `<out>-el.png`; `SHOT=1` writes the whole page. `ST` is the folder of the page files, when it is another one.
