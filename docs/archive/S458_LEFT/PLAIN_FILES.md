# Market as plain files, without Streamlit: the trial built and read (S394, 2 January 2027)

Built on the branch only. Nothing was put on a host; no account, address or key was made. The plan: [plain_files_trial.md](../S388_BUILD/plain_files_trial.md).

## Advice

**The weak point first: one page alone gains a reader little.** From plain Market every link to another page leads to the live site, and there Streamlit's own start (7.6 seconds on a
first visit, read on 31 December) is waited for after all: one press later. It is saved only when all the pages a reader goes to from there are plain files too. And the seconds below are of
a test machine, not of India on a phone.

1. **Yes to the reading in India**, after the opening has stood for some days: the user drags the folder (15 files, 0.5 MB) onto Cloudflare and opens the address on his phone. No key, no cost, about 15 minutes.
2. **No to putting Market alone there for readers.**
3. If his phone confirms it: decide on the ten pages of the nightly job together. Three of them (Market, Guide, Dashboard) work today with the same script, no line of theirs changed.

## What was read

Seconds, the middle one of five readings; lowest and highest in brackets. Cloud machine with 4 processors, shared with other work, the pre-installed Chromium, all servers on the same machine, Streamlit warm and with
the same figures of the night. **Not India, not a phone: a phone-sized window.** "Slow" is a line of 1.6 Mbit/s with 150 ms delay and a processor four times slower. "Plain" is the packed form a real host sends.

| Market | | Streamlit: first words | whole | Plain: first words | whole |
|---|---|---|---|---|---|
| Computer, fast | first visit | 1.4 | 2.0 (1.8 to 3.1) | 0.1 | 0.6 (0.6 to 1.0) |
| | second | 0.8 | 1.6 (1.0 to 3.4) | 0.2 | 0.8 (0.5 to 1.4) |
| Phone size, fast | first visit | 1.6 | 2.2 (2.1 to 3.3) | 0.2 | 0.6 (0.5 to 1.1) |
| | second | 1.1 | 1.8 (1.1 to 3.7) | 0.2 | 0.7 (0.7 to 1.0) |
| Computer, slow | first visit | 18.9 | 22.1 (21.4 to 33.5) | 2.1 | 6.3 (4.6 to 14.6) |
| | second | 3.2 | 7.6 (5.9 to 15.3) | 1.0 | 5.0 (3.0 to 10.8) |
| **Phone size, slow** | **first visit** | **18.9** | **21.7** (21.3 to 25.0) | **1.7** | **4.9** (4.7 to 8.3) |
| | second | 2.8 | 7.0 (6.1 to 11.0) | 0.7 | 3.9 (3.8 to 5.0) |

| Sent to the browser | First visit | Second visit |
|---|---|---|
| Streamlit | 3.2 MB in 83 files, and 92 KB of figures | 4 KB in 5 files, and the 92 KB again |
| Plain, packed | 260 KB in 11 files, figures and all | nothing but one question ("is it still the same?") |
| Plain, by `python -m http.server`, not packed | 484 KB in 11 files: whole in 6.9 s on the slow phone size | nothing |

**Guide**, slow, phone size: first visit 19.2 seconds through Streamlit, 2.9 plain; second 4.0 and 1.8.

- The gain is Streamlit's own 3.2 MB. On the live site it is more, 4.5 MB in about 180 files, and the one looked at on 2 January came unpacked, so the live gain should not be smaller; that is a conclusion, not a reading.
- What is left (about 3 of the 4.9 seconds) is the page drawing its own pictures. It is the same in both forms, and plain files do not shorten it.
- Both servers here speak an older form of HTTP than real hosts. With its 83 files Streamlit loses more by it; but 16 of its slow seconds are the 3.2 MB at that speed.

**The same page?** Market, Guide and Dashboard, both sizes: every piece of text (Market: 1,521 and 1,587), every name for those who listen, every link, every line drawn and every point of the picture are equal.

**What a reader does** was tried on phone size (`tools/plain_check.js`, all as it should be): the tabs, a touch on a chart, a choice and the page loaded again, the links to the live site, from Market to Guide and Back.
Market has no switch for the lists; it was tried on the Dashboard: its three lists, and that the chosen one goes along to the live site. The fourth (Nifty 500, S446) came after
this trial; the live site understands the word this script hands it (read in the code, not tried in a browser).

**When figures do not come:**

| What fails | What stands on the page |
|---|---|
| The night brings none, or older ones, or a damaged file | The last good day with its date, "three trading days late" beside it |
| The newest file does not reach the reader | The day before, and "Prices could not be read just now. These are the last good figures, of 31 December." |
| Both fail | "The figures of Market could not be read just now, so none are shown." |

## What it costs

- **A second address, and nothing a browser keeps goes from one to the other:** the list chosen on other pages, the reader's own shares, his watchlist, his marks. Market and Guide use none of them. For the other pages this is the largest cost.
- **Two places to look after.** A fault of a page in a reader's browser is told to our log today; from plain files nobody hears of it.
- **The figures lie at an address of their own**, as they travel to every reader today, but easier for a program to copy. Market: index levels by day since 2009, counts of shares, foreign money. Guide: the names
  of all shares, prices and ranks of some. Looked through: no key, no path, no e-mail, no name of a price site. The code is public already.
- **Stays on Streamlit:** a reader's own test on Backtest, the owner's buttons on Data, today's earlier pages. The stock page (1,467 shares) was not looked at. Actions, Portfolio, Watchlist and Screener need no server
  for a reader's own lists, but those lists would begin empty at a new address.

## Putting it on a real host

The user has an account at Cloudflare (our files on R2, the clock). Its free plan, pages of Cloudflare as read on 2 January 2027:

| Limit | Free plan | Source, last changed |
|---|---|---|
| Requests for plain files | "free and unlimited" | [pricing](https://developers.cloudflare.com/pages/functions/pricing/), 3 December |
| Files, size of one | 20,000; 25 MiB (by hand: 1,000 files) | [limits](https://developers.cloudflare.com/pages/platform/limits/), 28 November; [by hand](https://developers.cloudflare.com/pages/get-started/direct-upload/), 30 November |
| Builds | 500 a month; whether uploads count is not said | limits, as above |
| Moved addresses, rules for what is kept | 2,100; 100 | [moved](https://developers.cloudflare.com/pages/configuration/redirects/), 28 November; [rules](https://developers.cloudflare.com/pages/configuration/headers/), 22 December |
| Older versions | the newest 100, and all of 30 days | [back](https://developers.cloudflare.com/pages/configuration/rollbacks/), 30 December |

**A. The reading in India (the user, once).** We make the folder that day (`python scripts/plain_pages.py --out DIR`) and send it.
1. Cloudflare, Workers & Pages, Create application, Get started, "Drag and drop your files".
2. A name: it becomes the address, `name.pages.dev`, and anybody who has it can open it. The page asks search engines to leave it out.
3. Drop the folder in, Deploy site.
4. On the phone, on mobile data, a private window each time: five times Market there and five times on the live site, the seconds until the last picture stands.
5. Afterwards: the project's settings, Delete. Nothing else of ours points to it.

**B. Every night, only after a yes.**
1. The user makes a key at Cloudflare that may do one thing (Account, Cloudflare Pages, Edit) and puts it into GitHub's secrets ([Cloudflare's guide](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/), 21 December). Not into a chat.
2. The job `night` gets three steps after its own: fetch what the address shows now (`list.json` and its figures: the last good day), run the script on the night's file, upload the folder when `list.json` has changed.
   Still to write: the script reads a file on disk, not yet the one on R2 (about ten lines).
3. A night that fails uploads nothing, so the last good day stays.
4. The live site's menu leads to the new address: one line for each page. Until then no reader notices anything.

**The way back:** that one line, and the live page serves again; it is never taken away. A bad upload: "Rollback to this deployment" in the project.

**Another way, without a key:** GitHub's own pages, uploaded by the job with the rights it has. Limits: 1 GB, and 100 GB a month as a soft one ([GitHub](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)).
It lets a browser keep a file for ten minutes only and has no moved addresses. I recommend Cloudflare; GitHub if the user wants no more keys.

## Not checked

- India, a real phone, a real host. Firefox and Safari. Many readers at once.
- Whether Cloudflare passes a question on when it moves an address (`stock?stock=ITC`); its pages do not say. The Guide's search box needs it; Market does not.
- Whether `pages.dev` opens with every Indian provider. No report of a general block was found; reading A shows it for one provider.
- The other seven pages of the night with this script.
- Cloudflare now builds its other form (Workers) further than Pages, others write; its own pages name no end for Pages.

## What is in the branch

`scripts/plain_pages.py` (writes the folder), `scripts/plain_pages.js` (does in the browser what Streamlit's server does for the frame), `tests/test_s394_plain_pages.py`. No page, no job and no line of the app was changed; one line
of `tests/test_s388_newlook_frame.py` names the script among those that may use the new pages' code.
The tools of this reading: `tools/plain_serve.py` (a host on one's own machine), `tools/plain_speed.js`, `tools/plain_same.js`, `tools/plain_check.js`.
