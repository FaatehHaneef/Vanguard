# Explanations for human rating

Rate every item in `items.json` **alone**, without discussing items with the other rater
until both of you have pushed your ratings. Do not open `key.json`.

For each item, read the run's facts first, then the explanation. Give each criterion a
score of 1 (no), 2 (partly) or 3 (yes):

- **correct**: Every statement matches the run's facts: no invented steps, numbers or causes
- **complete**: It covers the outcome and the important events, such as refusals and leaks
- **clear**: A site owner with no technical background would understand it

Copy `ratings-template.csv` to `data/human-eval/ratings/<your name>.csv` and fill in the
three score columns for every row. Use the notes column for anything an explanation gets
wrong.
