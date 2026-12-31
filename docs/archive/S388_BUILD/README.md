# S388: can a drawn page run in the real site's software? Tried on 31 December 2026, 09:20 IST

**Yes, unchanged.** The final Dashboard (its own HTML, CSS and script, as drawn) in a two-page Streamlit 1.68 app on this machine, as one `st.components.v2` component with `isolate_styles=False`: no error, the same height to the pixel as the drawing (15,228 px at 1280; 16,553 at 390), the tabs light at the same places at 1280, the same type sizes. `trial_app.py.txt`, `trial_compare.js`.

Two things of Streamlit's had to be answered, both in a few lines of CSS that go into the theme's "in Streamlit" part:

1. Streamlit scrolls an inner box, not the window; the pages' tabs, links and "what stands where" read the window. `.stApp, .stAppViewContainer, .stMain {position: static; overflow: visible; height: auto}` and `html, body, #root {height: auto; overflow: visible}` give the window back.
2. Streamlit gives `p, ol, ul, dl` a margin below and a size. The theme sets them back: `margin: 0; padding: 0; font-size: inherit`.

At 390 the last two stops of the scroll stood 270 px further down than in the drawing at the same share of the page (10,423 against 10,151): not looked into; to be settled with the first page.

**Not tried:** moving from page to page without a new load, a rerun while a reader scrolls, the reader's saved shares, night, Safari, a phone, Streamlit's cloud with its banner, the speed with data made by the site's own functions, a page that asks the server for something (Backtest). The figures were the drawing's.
