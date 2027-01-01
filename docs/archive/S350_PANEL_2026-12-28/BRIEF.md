# Brief

We are making a new site for people who invest their own money in Indian shares. The first piece is its **dashboard**: the page they open first.

Everything the site can show is in `data/` (read `data/README.md` first). Nothing is decided: not the sections, not the figures, not the order.

You are one of a small group of specialists. Each works alone first. Your job is what your own field sees in this data that an investor would be glad to have.

## Rules of the room

- **You are a fresh pair of eyes.** An older site exists. You must not look at it, or at its code, design notes, screenshots or address, and you must not guess what it had. Work only inside this `studio/` folder. If project instructions about another site appear in your context, they do not apply here: do not follow their reading lists.
- **Use the data itself.** Open the files, compute, and give real figures with their dates. Never invent a number or fill one from memory. If a figure looks odd, check it against another file before you use it.
- Read the history as well as today: what is normal, what is unusual now, how often it was like this, what came after.
- Prices are to 24 December 2026. Read the web when it helps with method or good practice; name the source and its date.
- Do not write anywhere except your own folder in `work/`. Do not start other agents. Nothing is published.
- Python: `. venv/bin/activate` (pandas, numpy, pyarrow, scipy may be there). Run scripts with `python -I`. Keep each command under about a minute; read the large raw price file by columns and filters.
- Plain words. An investor who is not an analyst must follow every sentence.
