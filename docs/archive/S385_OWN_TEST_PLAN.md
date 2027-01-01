# A test of one's own on the Backtest page: the plan (S385)

The user, 31 December 2026: "Your own test on Backtest: choose any setting or list, press Apply, wait, see your result, save it
under a name. Is must, add it in plan." It comes with the new Backtest page, not later.

## Where it stands

| Part | Today's page | New page as drawn | To do |
|---|---|---|---|
| Choose a setting or a list | One form, about 20 settings | The settings are drawn; the full list is approved (S343: 42 requests, 8 rule sets) | Draw it as a thing that works, not a picture of settings |
| Apply | Yes, nothing runs before | Not drawn | Draw |
| Wait | A turning wheel; 12 to 33 seconds measured on 27 December | Not drawn | Draw; make it faster |
| Result | Yes | The approved results are drawn for the live rules only | Draw a changed run beside the live rules |
| Save under a name | **No** | Not drawn | New: draw and build |

## What is drawn (each on phone and computer, by day and by night)

1. **Choosing.** The rule, its number, on or off, and what our own test of it found.
2. **Changed, not run.** "1 change, not run yet", Apply, Undo.
3. **Waiting.** The old figures stay, marked "These are still your last results", with the seconds it usually takes. One test runs at
   a time on the site, so a second reader sees that one is ahead.
4. **Result.** The changed rules beside the live rules, over the same months: return, worst fall, after tax, and how many changes the
   reader has tried. A mix we have not tested says so.
5. **Saved.** A name, the list of saved tests, open one again, two side by side, delete one's own.
6. **When it cannot work.** Two limits that exclude each other; a list that starts later than the chosen date; too few shares passing,
   so that most of the result is cash; prices not loaded; a run that breaks off.

## Saving: decided (user, 31 December, 06:42 IST: "yes, save names in the browser with a link")

**The rules sit in the page's address and the name is kept in the reader's own browser.** The link opens the same test on another
device; nothing is stored with us. The site has no login, so names kept with us would be seen by everyone.

- Built on what the Watchlist and the own shares already use (`src/ui/browser_store.py`), not a second way of keeping.
- **An iPhone can empty it.** Safari removes what a site has stored after seven days of use of the browser without a touch on that
  site ([WebKit](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/)). So the page says it in one line, as the
  new Watchlist does, and "Copy all my tests" gives one link that brings every name and its rules back, also on another device.
- The rules in a link can be read by whoever gets it. They hold settings only: no shares owned, no amounts of the reader's own
  portfolio. The starting amount of the test is a setting and is in the link.

A saved test keeps its rules and the date of its prices. Opened later it runs again on the newest prices, and says when its figures
differ from those at saving.

## Steps

| Step | When | Done when |
|---|---|---|
| 1. Draw the six states | From 31 December, after the limit resets and the Backtest page's last repair | Every setting of the approved list can be reached; no chart moves when touched |
| 2. The checks every page had (S371), by a statistician, an investor and a designer | With the drawing | No wrong figure; three readers can run and save a test without help |
| 3. The user sees it | By 8 January | The user's yes |
| 4. Build, with S343, after the freeze read of 5 January | With the new Backtest page | Every setting runs; ten runs give the same figures as the engine run by hand; a saved test opens on a phone and a computer; after the browser is emptied, the one link brings all names back |
| 5. Speed | Before the pages go live | A changed setting from 2010 in 12 seconds or less on the live site, from 1999 in 20 or less (27 December: 17.7 and 33); measured, not guessed |

## Weak points

- **Trying many settings finds lucky ones.** We tested 165 single changes and none beat the live rules by more than luck. The page
  counts the reader's own tries and says so beside every result.
- **The times in step 5 are targets.** Our own trial went from 27.3 to 10.5 seconds on a test machine; the live site is slower.
- **"Any setting" is the approved list,** not every idea: a rule that is not on it needs its own request.

**31 December 2026, about 09:40 IST:** drawn and shown to the user; "yes, show Best mix's past result with the warning". Drawing and checks: [notes](S353_PAGES/parts_s385/notes.md).
