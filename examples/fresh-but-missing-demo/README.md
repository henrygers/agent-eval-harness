# Three rows arrived. One shop is missing.

Can a report be fresh and contain the expected number of rows, yet still omit a required record? This small offline exercise lets you try four invented reporting scenarios and see why checking the expected identities and status of each record matters.

## Try it

Download the example folder and open `index.html` in a browser. No signup, package installation or network connection is required.

1. Start with **Three rows, one missing shop**. The file is fresh and three rows arrived, but Shop A appears twice and Shop B is absent. Predict the outcome, then choose **Check expected shops**.
2. Try **Fresh file, three problems**. The report contains an error, a missing shop and a shop unavailable during its scheduled reporting period.
3. Try **One shop is scheduled closed**. The fictional schedule excludes B, so A and C are enough and the total is 30.
4. Try **All shops reported**. All three required rows are valid and the total is 45.

The exercise withholds totals when freshness, required identity, uniqueness or status checks fail. The expected shop list and schedule are deliberately supplied as trusted inputs. Real reporting systems need to establish those inputs and their own data-quality rules.

## Reproduce the checks

With Node.js installed, run `node test-demo.cjs` in the example directory. The test runs the embedded calculation, four displayed scenarios, ten edge/control scenarios and the event handlers through a minimal DOM adapter.

Across the four fictional scenarios, checking only freshness wrongly accepts two faulty batches. Adding the row count wrongly accepts one. The expected-shop check accepts both valid controls and withholds both faulty batches. These are fixture results for this small exercise.

The rendered page was also checked in Chromium at 1280, 375 and 320 CSS pixels. All four scenarios exposed the expected outcomes through keyboard interaction with the reveal button. The test observed no horizontal page/table overflow or external requests.

All shops, quantities and schedules are invented. Original AI-assisted demonstration prepared for Henry Gers. This is an educational exercise, with no asserted performance against live systems or customer records.
