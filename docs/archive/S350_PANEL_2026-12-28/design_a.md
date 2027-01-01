# Designer A: a page that tells you when you can stop

**The idea.** The page is built from the reader's time, not from the data: ten seconds, one minute, five minutes. Each part opens with its answer as a headline, ends with a line that says "you can stop here", and says what one more minute would buy. The background deepens as you read on, until the pale page itself hangs into the dark in the shape of the worst fall: the warning is the most memorable picture on the page.

**What each reader leaves with**
- *Ten seconds:* nothing to do until Wednesday; my list is level with the market; last week was ordinary.
- *One minute:* no share meets a selling rule, Sigma is closest; the list is mostly small companies; the next dates.
- *Five minutes:* most shares are far below their highs, this kind of list can lose a third, and only three months of its record really happened.

## Sections, the question each answers, and the facts used

| Part | Question | Facts |
|---|---|---|
| Headline, two figures, one picture | Must I act? How is my list? What happened? Past on the left, next four days on the right | must_i_act, list_live_vs_index, other_two_portfolios, bad_weeks_are_normal, selling_check |
| Room before the sell line | Is a share of mine in trouble? | selling_check, december_holdings, since_1_december, hard_to_trade, must_i_act |
| One thing to know (changes with the list) | What is odd about my list? | list_is_small_companies, list_is_expensive / two_lists_one_bet / stuck_shares |
| Dates ahead | What is coming? | data_calendar |
| 494 dots | Why do my shares feel worse than the index? | index_hides_the_middle_share, data_main_index |
| Largest / a week's fall / price and profit | Who rose? Is this normal? Is it dear? | giants_carried_the_rise, bad_weeks_are_normal, profits_caught_up |
| Expect deep falls | How bad can it get? | expect_a_deep_fall |
| Three months really happened | Can I trust the record? | list_2026_rebuilt_and_live, three_months_say_little, patience_table |
| Hold longer / a fall is no bargain / a good time? | What should I expect of myself? | how_long_to_hold, beaten_down_shares, bad_weeks_are_normal |

"I follow" switches the whole first two parts between the three lists and is remembered on the device. Each list shows its own start date; they are never side by side.

**Live, worked out, replay** have one drawing rule everywhere: solid, hatched, dashed, each with its word. Key at the foot.

## Left off, and why
- *Leaders have changed, sectors:* true, but the statistician finds no use in it for tomorrow. A sector page.
- *Who bought:* a headline that says nothing about next month.
- *Breadth, highs and lows:* the dots say it better, once.
- *Valuation table:* 22 against 28 is enough; small companies may not be called dear or cheap.
- *Top of the ranking:* invites buying between lists.
- *Whole-year +54.7%:* never printed. *Three-year "ahead" odds:* swing with small rule changes.
- *A calmer month's range, halved shares, how many shares, odds of one share:* good reading, not a first page.
- Any red or green. Direction is a sign, a word and a position; nothing on the page asks for a reaction.

## On other days (rules for whoever builds it)

| Day | Headline | What moves |
|---|---|---|
| Dull | "Nothing to do until [day]." | Second figure says "a quiet week" when the move is inside the middle half of all weeks |
| List evening | "New list: 4 out, 4 in." (0: "New list: no changes.") | Day cells become the names in and out, with the reason; the table opens on the changes |
| Buying day | "Buy and sell at today's close." | Same, with stuck and thin marks beside each name |
| After a week worse than 3% | same headline | "Is now a good time?" moves up under the two figures |
| Prices late | "Friday's prices are not in yet." | Older figures stay, dated; no figure is guessed |
| One figure missing | same | Its sentence is dropped, or the cell says "not available"; never zero. Already works: "in the same days your list fell" shows only for the list that has the figure |

Words follow rules: within 2 points of the index is "level with"; beyond that, "ahead of" or "behind". The part-two headline counts holdings that meet a rule, or names the one with least room.

## Type, colour, spacing
- **Type:** Anek Latin (Ek Type, Open Font Licence), one variable file with weight and width; headlines narrower and heavy, figures 92% width, text 17 px. Scale: 14, 15, 17, 19, 24, 44, 58, 108 px (phone headline 51).
- **Colour carries one meaning each:** marigold is yours (your list, your dates), peacock blue is the market, ink is text and marks. Leaf green once, for profit. Checked for colour-blind separation (18.9 light, 20.9 dark; target 8) and 3:1 contrast. Text is at least 6:1.
- **Four grounds:** #FBFDFC, #EDF5F3, #DCEAE7, #052E35. The dark theme uses the deep part's own colours throughout.
- **Space:** 4, 8, 12, 16, 24, 36, 56, 88 px. No cards; rules and space divide.

## Movement
The three stops fill as each part is read (thumb bar on the phone, top bar on wide screens). The first chart draws once. Changing list or order cross-fades. All of it is off under reduced motion. Every time chart reads by hover, tap or arrow keys; each has its figures as a table.

## Checked
`src/check.js`: 3,295 comparisons with `approved_facts.json` across the three lists (sentences, all 60 holdings rows, every chart table), no failures; what is left over is dates, axis marks and rule numbers. `src/interact.js`: no console errors, no network, no sideways scroll at 320, 360, 390, 768, 1024, 1200, 1440, 1920. axe-core: no violations, both themes. Not tested: a real screen reader, Safari, Firefox, a real reader.

Critique changed: the colour key looked like a minus sign before "-1.9%"; "next" was said twice on the phone; pale bars under 3:1; labels hidden by the hanging shape; a duplicate headline in part two.

## Least sure of
1. **"Nothing to do" above a stuck share.** It is true by the rule, but a holder of the smaller list may read it as "all is well". The warning is in the first screen; the owner should judge the words.
2. **"Sigma is closest"** ranks by room on price alone. Shyam Metalics is nearer the limit by place (57 of 90).
3. The fall chart draws weekly closes (lowest 34%) while its label gives the daily low (36%). The note under it says so.
4. "Once a week is plenty" is my judgement, not a tested fact.

## Sources (search summaries, read 28 December 2026)
Nielsen Norman Group, "How long do users stay on web pages": the first ten seconds decide. Betterment, "Does your investing app tilt the scales toward trust?": more engagement leads to more trading. FinChannel, August 2026: a large daily change at the top gets an app opened more. Hence no day's change at the top. Modern Web Guidance guides used: scrollspy ("the visual state must be mirrored with `aria-current`"), slider, motion, same-document-transitions, dynamic-sort.
