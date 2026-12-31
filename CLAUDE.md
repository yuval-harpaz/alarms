# alarms

## "publish" means this whole sequence

When the user says "publish" (or "push and publish") after editing
`data/oct7database.csv`, run all of these in order, from the repo root, in
the project's conda env. Stop and report if a step fails.

```
python code/war23_db_tests.py              # 1. database tests, must pass
git add data/oct7database.csv && git commit -m "..." && git push
                                           # 2. Wix reads GitHub, so push first
python code/war23_db_tests.py a            # 3. website vs GitHub, before:
                                           #    expect failures only for the
                                           #    pids just edited
python code/war23_db2website.py dry        # 4. what would be sent to Wix
python code/war23_db2website.py            # 5. send it to the Wix site
python code/iron_swords_publish.py         # 6. coordinates from the sheet to
                                           #    the site, rebuild the maps, push
                                           #    the public maps (misc repo),
                                           #    upload the private maps
python code/war23_db_tests.py a            # 7. after: must pass 11/11
```

- If the push is rejected, `git pull --rebase` and push again.
- Before step 5, check the dry run: it may also carry edits other people
  pushed. Look for fields that would be deleted (a value on the website,
  none in the csv) and for records added or removed; ask before sending
  those.
- `iron_swords_publish.py --dry-run` shows what it would upload without
  sending anything.
- Map coordinates come from the Google Sheet, not from the csv. If a
  location change should move a pid's map point, the sheet has to be
  updated first.

## Editing locations in data/oct7database.csv

- Each row has four location fields: מקום האירוע, מקום המוות, Event
  location, Death location. Change the Hebrew and English together, and both
  event and death unless only one of them should change.
- Reuse the exact wording other rows already have for the same place (grep
  the file), e.g. `רצועת עזה; בית לאהיא` / `Gaza Strip; Beit Lahia`.
- Keep the NLI id (הספריה הלאומית) quoted: the tests check for it.
- `data/oct_7_9.csv` is compared with the event location (with the death
  location for kidnapped people) by the tests; update it too if it has the
  pid and the compared field changed.
