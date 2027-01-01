# Part 2: the code itself, read by someone who did not write it

The site is the "NSE Momentum Terminal": Streamlit app, twelve new pages in `src/newlook/` (Python: figures/ one file a page, lib/ shared) and `static/newlook/` (pages/<page>/page.js|css|html, theme.js, frame.js). The figures are made into JSON, put on a file address, and the page's script draws them in a frame. The switch NEW_LOOK is on in the test server, off on the live site. The site is public, has no accounts, and the repository is public. It opens to everyone this weekend, so the question is: **what goes wrong for a reader, or can be made to go wrong by a stranger?**

`S=/tmp/claude-0/s/023438141657/scratchpad`

| What | Where |
|---|---|
| The code to read, frozen | `$S/wcode` (read only for you; its CLAUDE.md tells the rules of the repo, its docs/ you do not need) |
| Python with everything, and tests | `export PATH=$S/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1`; `python -m pytest <file> -q -p no:cacheprovider` in `$S/wcode` |
| Start the site from a copy | `bash $S/audit2/serve_copy.sh $S/wcode <your port>` in the background (the first drawing of a page takes half a minute) |
| Look at a page | `cd $S/audit2 && node look.js http://127.0.0.1:<port> <address> [w=390] [out=NAME text=1] [js=FILE]` (js: your own Playwright steps with page, frame, log) |
| Your folder | the one named in your task |

## Rules
1. Change nothing in `$S/wcode` or anywhere else but your folder. No git push, no post, no request to any outside host with a made-up load; your tests run against your own server on this machine only. Start no other helper (if a skill tells you to start helpers, do that reading yourself instead).
2. A find needs **proof by running it**: the address you typed and what came back, or a few lines of Python that show the wrong value or the exception, or a file made short, old, empty or absent and the page that broke. Without proof it goes under "Not sure".
3. Weight **1**: a wrong figure, a page that breaks or stays empty, something a stranger can do to another reader or to the server, something secret that gets out. Weight **2**: a real fault that no reader meets today. Leave style, naming and "could be nicer" out.
4. Before you write a find of weight 1, try once to prove yourself wrong.
5. Write each find into `findings.md` in your folder at once: `| No. | File and line | What happens | How to make it happen | What should happen | Weight | Smallest mend |`. Then `## Not sure`, `## Reached` (what you read or tried, and what not).
6. Never write an e-mail address, a key or the name of a website that sells or shows prices into your files. If you find a real secret, name only file and line in your last message, never its text.
7. Use short scripts for what repeats; open pictures only when needed. Be done in about 50 minutes.

Last message: number of finds by weight, the three that matter most in one line each, what was not reached.
