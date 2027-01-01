# Designer C: count in beads

## The idea
Everything on the page is counted in beads: 20 shares, 494 shares, 62 months, 76 weeks in 100. Your 20 beads sit on one line, and when you ask another question (how did they do, near a sale, easy to sell, how big, expensive) the same beads travel to their new places, so the list becomes something you know by sight. The first screen is one calm field of pistachio with one sentence on it; on the two days a month when you must act, the whole field turns marigold.

## Sections, in order
| Section | Question it answers | Facts |
|---|---|---|
| Today (first screen) | Must I act? How do I stand? What happened? | must_i_act, selling_check, since_1_december, list_live_vs_index, other_two_portfolios, data_main_index, bad_weeks_are_normal, stuck_shares |
| Your 20 shares | Which ones, and is any in trouble? Five questions, one picture, one list | december_holdings, selling_check, hard_to_trade, list_is_small_companies, list_is_expensive |
| The record so far | Is it working, and how much of it is real? | list_live_vs_index, three_months_say_little, list_2026_rebuilt_and_live, expect_a_deep_fall |
| The market | Why do my shares not feel like the index? | index_hides_the_middle_share, giants_carried_the_rise, profits_caught_up, leadership_changed |
| Is now a good time? | The most asked question, answered "This page cannot tell you" | bad_weeks_are_normal |
| Dates ahead | What is next? | must_i_act, data_calendar |
| Worth knowing before you act | Five costly beliefs; one opens each evening | halved_shares, beaten_down_shares, how_many_shares, how_long_to_hold, ranking_turns_over |
| How old is each figure? | Can I trust the date? | all |

**Live, worked out, replayed.** Live is a solid line with a "Live" tag. The other two sit in a dashed box with their own tag; the list's line there is dashed or its area hatched. January to September is one tap away, never on the live chart. Each warning stands under its figure as "How sure?".

## Left off, and why
- who_bought, data_breadth, data_highs_lows, data_valuations, data_sectors, sector_index_is_not_the_sector, data_top_of_ranking: true, but they move no decision here. They suit a market page.
- strongest_shares_history, patience_table: replays that flatter; the page should not sell the rule.
- record_by_month, middle_share_2026, middle_company_profit, next_month_range, a_usual_year, odds_of_one_share, winners_fall_too: another fact already says it.
- two_lists_one_bet: belongs where a reader chooses a list. Next to add.

## Other days (try them: add to the address)
- **Dull day:** as delivered. Beads and one market sentence change.
- **List evening** `?on=2026-12-30`, **buying day** `?on=2026-12-31`: the first screen turns marigold, the headline changes, and the names that leave and join take the place of the second line. Those names are not in our files, so nothing is invented.
- **Figure missing** `?missing=1`: "Not available today" in its place, no comparison made, that bead left out. If the list date is missing the page says so and does not say "nothing to do".
- **Old prices:** the date at the top becomes "Prices 6 days old".
- **A share stuck at its lower limit** `?list=smaller_companies`: a warning above the figures.
- The choice of list and colours is kept on the device. Dark colours: button at the foot, or `?theme=dark`.
- Written by hand for today and needing a second wording before launch: the four market headings (for example, for a day the index is far from its record), "Weeks this bad are ordinary", the list's selling reasons and the stuck-share text.

## Parts and scales
- **Type:** Anek Latin (Ek Type, Mumbai; SIL Open Font Licence), one family. Headings and large figures at 90 to 92% width, text at 100%. Phone to computer: headline 40 to 76, figures 36 to 54, section 34 to 52, part 24, lead 20, text 18, small 16 px. Nothing is under 16.
- **Colour:** pistachio field `#e1ebc9`, page `#fdfefb`, ink `#14213d`, blue `#1f4aa8` (your list, up), red `#b83420` (down, always a ring), slate `#5c6679` (the index), marigold `#f6b93b` (act, or warning, always with words), navy `#14265a` (the honest block). Blue and red pass the colour-blind check (worst case 22; 8 needed).
- **Spacing:** 4, 8, 12, 16, 24, 32, 48, 72 px; 64 between sections on the phone, 104 on the computer.
- **Parts:** bead line, bead block, line chart, bars, share row, "How sure?" note, live and not-live tags, figures table.
- **Movement:** beads settle once and travel on a new question (0.75 s). Off under reduced motion.

## Checks
- Figures: `src/check_figures.py` reads every number shown (3 lists, 5 questions, all opened) and looks for it in the facts its own section uses: 6,743 numbers, 0 not found. It proves a number belongs to its section, not that the sentence round it is right; I read those against the facts by eye. Worked out by me from the approved tables: 14 of 20 ahead of the index; bead counts 208 and 101; and for the other two lists the thin-trading counts, middle price to profit and small-company weight.
- Browser: 320 to 1920 px, six states each: no errors, no outside requests, no sideways scroll. axe-core 4.14.1: 0 violations in six states. Keyboard: beads and charts read with arrow keys. Tap targets 44 px or more. No screen reader or real phone was used.
- Own critique fixed: labels that collided on the smaller list; question buttons that jumped when tapped (now 17 px at most, on one question); first screen cut by 100 px so the beads show; three charts folded away or paired.

## Practice used
- Rows of 100 counted marks help readers of any skill with numbers: Galesic and others, 2009 (icon arrays). Scattered marks look riskier, so mine are in order: Judgment and Decision Making, March 2022. Both from search summaries.
- Older readers: larger text, strong contrast, large targets: Nielsen Norman Group, "Usability for Seniors" (tests to 2019), search summary; Smashing Magazine, February 2024.
- Modern Web Guidance (October 2026): opened items do not close each other ("Avoid exclusive accordions"); motion only where the reader has not asked for less; focus is kept clear of the bottom bar.

## Least sure of
1. The pistachio field. It is unusual for money pages; I think it is what people will remember.
2. "Near a sale?" shows room to fall in price, but a share can also be sold for its place in the ranking; the marigold bead carries that, and some readers may miss it.
3. facts.md now says being under the 50-day average sells nothing; `must_i_act` still calls that unclear. I followed `selling_check` (0 of 20). Please confirm.
4. The phone page is long (about 11,000 px). The first screen and the bottom bar are meant to make the rest optional.
