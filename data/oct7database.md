# Guide for agents: the Oct 7 casualty database

How to read `data/oct7database.csv` and answer questions such as "how many soldiers died on October 7?".
For other datasets in this repository see [data.md](data.md).

## Before you answer

Most questions have more than one correct answer. **Ask the user what they mean**, then state the definition you used
together with the number.

| If the user asks about | Ask |
|---|---|
| "October 7" | Only that date (not recommended), or the whole massacre? It did not end at midnight. We recommend 7-9 Oct 2023. The IDF often counts until 11 Oct. |
| Other fronts | Should casualties on other fronts on the same dates be counted? Name them: Lebanon, Egypt and the West Bank. |
| The total number of victims | No question needed, but always say that some cases are missing (see Missing cases). |
| Soldiers | Only those who fell on duty, or also soldiers who were murdered while on leave? |
| Civilians | Should members of local security squads (כיתת כוננות) be included? For victims per kibbutz, usually yes. |
| Children | Under 18 only, or also 18-year-olds not yet recruited? |
| The Gaza Strip | Hit there, or died there? Include those killed in captivity? |
| Rockets | Only direct rocket hits, or also interceptors, mortars, and deaths during sirens? |

**Default: count by `Event date`, not `Death date`.** A person wounded on October 7 who died a year later is a victim
of October 7.

**Dates may be partial.** The format is `YYYY-MM-DD`, but when the exact date is unknown the day is missing (`2024-02`), and
sometimes the month too (`2023`). In the main table this now happens only in `Death date`, for people killed in captivity (pids
183, 556, 2382), but it can appear in other rows.
- Parsing such a column with one fixed format fails, and comparing as text is wrong: `2023` sorts before `2023-10-07`.
- Do not present a filled-in date as a fact. Say "in February 2024, exact day unknown".
- For a time axis, follow the cumulative chart: year only becomes 31 December, month only becomes the 15th.
- Other files have partial dates too (`deaths_idf.csv`, `oct_7_9.csv`), and `oct_7_9.csv` puts the day first, sometimes
  without a leading zero: `07.10.2023`, `7.10.2023`.

## Files

- `oct7database.csv`: the main table. One row per person killed or kidnapped since 7 Oct 2023. `pid` is the unique id.
  **It includes hostages who survived**, so the number of rows is not the number of dead.
- `oct7database_additional.csv`: a separate list, with no overlap in `pid`. People who died in other circumstances (e.g.
  heart failure or an accident during a siren), people held hostage in place (see Status), and people who were kidnapped
  but released, rescued or escaped already on October 7. Do not add it to the totals unless asked, and say so when you do.

`deaths_idf.csv`, `deaths_haaretz+.csv`, `ynetlist.csv` and `kidnapped.csv` are source lists that overlap. Never sum them.

## Status

Values are separated by `; ` and **the order is the order of events**.

| Term | Meaning |
|---|---|
| `killed` | Killed, or died later of the wounds |
| `kidnapped` | Taken to Gaza, alive or dead, depending on the order |
| `returned` | Hamas returned the body |
| `retrieved` | The IDF found the body and brought it back |
| `released` | Released alive |
| `rescued` | Rescued alive |
| `died` | Died after release |

- `killed; kidnapped`: the victim was dead first and the body was kidnapped. This includes people who were mortally
  wounded and kidnapped while dying.
- `kidnapped; killed`: survived the kidnapping and was killed later, in captivity.

In the additional table only:
- `hostage`: held in place, usually at home, and not carried from place to place as the `kidnapped` were. Hostages were
  released by their captors (`hostage; released`) or sometimes rescued by the army (`hostage; rescued`). Do not count
  them as kidnapped.
- `escaped`: got away from the kidnappers.
- `hostage; left for dead` (pid 2715): survived. Not exactly released and not exactly rescued, so do not count this case
  as either.
- `hostage; rescued; died` (pid 2463): died of illness after being held. Some survivors had medical conditions that got
  worse from the stress. We cannot confirm that the death was a result of the attack, but there is a memorial page on the
  National Insurance site (laad.btl.gov.il), which means the state recognized the victim, and so do we.

**The dead** in the main table are all rows where `Status` contains `killed` or `died`.

Special cases:
- Judy Weinstein Haggai (pid 639), `killed; kidnapped; retrieved`: not certain. She was wounded but managed to make a
  phone call, and was later kidnapped. It is not clear whether she died of the first wound or was killed in captivity.
- Hana Katzir (pid 585), `kidnapped; released; died`: died in December 2024, after her release, because of the
  conditions in captivity (no medicines). Mention her separately when it matters.

## Role: soldiers and civilians

`Role` tells in what capacity a person died, not only whether they were a soldier.

| Group | How to select |
|---|---|
| Soldiers who fell on duty | `Role` is `חייל` |
| Soldiers who were not on duty | `Role` is `אזרח` and the memorial link (`הנצחה`) is on `idf.il` |
| Local security squad | `Role` is `כיתת כוננות`. They acted as soldiers and nearly all have an IDF page, but are residents of the community |
| Police, Shin Bet, medical, firefighters | `שוטר`, `שב"כ`, `צוות רפואי`, `כבאי` |
| Civilians | `Role` is `אזרח` |

Soldiers on leave, at the Nova party or with their families for the Simchat Torah weekend, were **murdered**. Those on
duty **fell**. Keep this distinction in your wording. Do not use an IDF page alone to count soldiers on duty.

Later cases of `אזרח` with an IDF page:
- Eitan Zacks (pid 2776), Beer Sheva, June 2025: a soldier on leave for the weekend, so the rule fits.
- Zeev Erlich (pid 2645), Lebanon, November 2024: **an exception, he was not a soldier**. He was a tour guide who entered
  Lebanon because of bad judgement by the army. Count him as a civilian.

**Children**: usually `Age` under 18. Most Israelis are recruited at 18, but some 18-year-olds were still in high school
or not yet recruited. When asked about children, give the under-18 number and mention the 18-year-olds with
`Role` = `אזרח`. Check for an IDF page: two of them (pid 323 and 2776) were soldiers on leave. `Age` is blank for a few people.

## Place

- `front` is the arena, not the place. `front` = `Gaza` includes the October 7 attack inside Israel.
- `מקום האירוע` is where the person was hit or kidnapped, `מקום המוות` is where they died, often a hospital in Israel.
- **Hit in the Gaza Strip**: `מקום האירוע` contains `רצועת עזה`.
- **Killed in captivity**: `Status` starts with `kidnapped; killed`. Their event was in Israel, so the filter above
  misses them. Report them separately. Their place of death may be written without `רצועת עזה` (e.g. `ג'באליה`).

## Cause of death

`סיבת המוות` is **blank for nearly everyone killed on October 7**. Blank means not recorded, so counts by cause are a
minimum for that day.

For rockets, follow the [rocket victims map](https://yuval-harpaz.github.io/alarms/rockets_victims.html)
(`docs/rockets_victims.html`):

| Category | How to select |
|---|---|
| Rockets and missiles | `סיבת המוות` is exactly `רקטה`; use `front` for the origin (`North` is Lebanon) |
| Interceptor | exactly `מיירט` |
| During a siren (fall, heart failure etc.) | in `oct7database_additional.csv`, contains `אזעקה` |

Not on the map: mortars (`פצמ"ר`), drones (`כטב"מ`), anti-tank fire (`נ.ט.`), and combined values such as
`כטב"מ או רקטה`.

## Missing cases

Some suicides related to the war are not in the data. Most were not recognized by the state as war victims, and for
privacy reasons we cannot name, list or count them. When a user asks for the total number of victims, tell them that such
cases are missing here, and do not estimate how many.

Never suggest that a specific person died by suicide unless the table says so explicitly. A blank or unpublished cause of
death (`לא פורסם`) only means that the cause was not recorded or not published.

## Reference numbers

Calculated on **26 Dec 2026**. The database is updated often: recalculate, and use these only to check your filters.

Whole table: 2,218 people, of whom 2,053 died. 251 were kidnapped, including bodies.

By event date, starting 7 Oct 2023, all fronts:

| | 7 Oct only | until 9 Oct (recommended) | until 11 Oct |
|---|---|---|---|
| All dead | 1,193 | 1,226 | 1,235 |
| Soldiers on duty (`חייל`) | 237 | 258 | 264 |
| Civilians (`אזרח`) | 838 | 850 | 853 |
| of them soldiers not on duty | 21 | 21 | 21 |
| Security squads (`כיתת כוננות`) | 47 | 47 | 47 |
| Police (`שוטר`) | 57 | 57 | 57 |
| Shin Bet / medical / firefighters | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 5 / 4 |
| Under 18 | 39 | 39 | 39 |
| Front is `Gaza` only | 1,192 | 1,219 | 1,227 |

Until 9 Oct, 7 of the dead were on other fronts: 3 soldiers on the Lebanon border (`North`), 3 civilians in Alexandria,
Egypt (`Other`), and 1 soldier in the West Bank (`West Bank`). **Ask the user whether to count them**, and name the fronts
when you ask.

| Whole war | |
|---|---|
| Soldiers hit in the Gaza Strip | 476, of whom 433 died there |
| Soldiers killed in captivity (not included above) | 4 |
| All killed in captivity | 42 |
| Killed first, body kidnapped | 43 |
| Rockets and missiles | 121 (Iran 54, Lebanon 47, Gaza 20) |
| Interceptors | 3 |
| During sirens (additional table) | 31 |
| Under 18 | 65 |

```python
import pandas as pd
db = pd.read_csv('data/oct7database.csv', dtype=str)
dead = db[db['Status'].str.contains('killed|died')]
massacre = dead[dead['Event date'] <= '2023-10-09']
massacre = massacre[massacre['front'] == 'Gaza']  # only if the user does not want other fronts
on_duty = massacre[massacre['Role'] == 'חייל']
idf_page = massacre['הנצחה'].fillna('').str.contains('idf.il')
off_duty = massacre[(massacre['Role'] == 'אזרח') & idf_page]
in_strip = dead[(dead['Role'] == 'חייל') & dead['מקום האירוע'].fillna('').str.contains('רצועת עזה')]
rockets = dead[dead['סיבת המוות'] == 'רקטה']
```

## Charts, maps and tables

All public materials are listed in <https://info.oct7database.com/materials.html> (Hebrew). When one of them answers the
question, **give the user the link** along with your answer. They load the current data, so their numbers may be newer than
yours. If you cannot open interactive pages, calculate from the csv files instead.

| The user wants | Page on `https://info.oct7database.com/` | Data in this folder |
|---|---|---|
| Deaths over time, fallen / murdered | [cumulative_deaths.html](https://info.oct7database.com/cumulative_deaths.html) | both database tables |
| Search and filter people | [table.html](https://info.oct7database.com/table.html), [English](https://info.oct7database.com/table_en.html) | `oct7database.csv` |
| Map of the whole war, with filters and heat map | [iron_swords_locations.html](https://info.oct7database.com/iron_swords_locations.html), [English](https://info.oct7database.com/iron_swords_locations_en.html), [guide](https://info.oct7database.com/map_info.html) | `oct7database.csv` |
| Map of the dead of 7-9 Oct | [oct_7_9.html](https://info.oct7database.com/oct_7_9.html) | `oct_7_9.csv` |
| Exact locations on October 7 | [war map, filtered](https://info.oct7database.com/iron_swords_locations.html?to=2023-10-09&front=Gaza&level=marks&category=status&center=31.38845,34.46857&zoom=15) | `oct7database.csv` |
| Rocket victims | [rockets_victims.html](https://info.oct7database.com/rockets_victims.html) | both database tables |
| Families with several victims | [Google Sheet](https://docs.google.com/spreadsheets/d/1oYSdCWA8cVlfFfCQZTSuM5a92JhnOlP578xeNL9L0a0/edit?usp=sharing) | `victims_relationship.csv` (cells hold the `pid` of relatives) |
| Hostages, with release dates | [Google Sheet](https://docs.google.com/spreadsheets/d/1wo93qBTViE2qzB649IHDWSltwN6O256l2pqzyP955GA/edit?usp=sharing) | `kidnapped.csv` (`release_date` is not in the main table) |
| Soldiers as listed by the IDF, with rank and unit | [Google Sheet](https://docs.google.com/spreadsheets/d/1eSNTW7z4hTnYvrUqqsu6Zn8pWfojsmBQkP382JTHxsY/edit?usp=sharing) | `deaths_idf.csv` (includes security squads and soldiers murdered on leave) |
| Dogs killed or missing | [dogs.html](https://info.oct7database.com/dogs.html) | `dogs.csv` |
| Alarms | [dashboard](https://info.oct7database.com/alarms_dashboard.html), [heat map by time](https://info.oct7database.com/heatmap_by_time.html), [distribution by hour](https://info.oct7database.com/alarms_distribution.html), [by year](https://info.oct7database.com/alarms_by_year.html), [browser](https://info.oct7database.com/alarm_view.html) | `alarms.csv` |

Join tables by `pid`. In some files it is written as a decimal (`2975.0`), so convert it first.

### Deaths since October 7: the cumulative chart

[הרוגים מהשבעה באוקטובר](https://info.oct7database.com/cumulative_deaths.html) is the first place to send a user who asks
how many people died in the war, or how the number grew. **It counts differently from the rest of this guide**:

- By `Death date`, not `Event date`. People wounded or kidnapped on October 7 who died later appear on the later date.
- It includes the dead of the additional table, so its total is higher.
- All fronts are included.

| Group in the chart | Rule | 26 Dec 2026 |
|---|---|---|
| נופלים (fallen) | `Status` contains `killed`, any `Role` except the two below | 1,029 |
| נרצחים (murdered) | `Status` contains `killed`, `Role` is `אזרח` or `צוות רפואי`; includes soldiers murdered on leave | 1,023 |
| נפגעים נוספים (additional) | `Status` contains `died` but not `killed`: heart failure, accidents, other indirect causes | 43 |
| Total | | 2,095 |

The total of 2,095 is the 2,053 dead of the main table plus 42 from the additional table. The 43 include Hana Katzir, who
is in the main table. When you quote the chart, say that it includes indirect deaths, and that some cases are missing (see
Missing cases).

Do not read the chart at 7 or 9 October as the number of victims of the massacre: until 9 Oct it shows 1,177, while by
event date the number is 1,226.

### Family relations

Use `victims_relationship.csv` for questions such as "how many parents were killed with their children?". It has one row per
person who has at least one relative in the main table, **killed or kidnapped, including survivors of captivity**. So
being in this file does not mean that the person, or the relative, died. Check the `Status` of both.

Relation cells hold the `pid`s of relatives, separated by `;` (`partners` is written as a decimal, `95.0`).

| Column | The pids in the cell are this person's |
|---|---|
| `partners` | partner. Not only married couples: it includes young couples, two of them aged 17 |
| `siblings` | brothers and sisters |
| `parents to` | **children** |
| `children of` | **parents** |
| `grdparents` | **grandchildren** (this person is the grandparent) |
| `grdchildren` | **grandparents** (this person is the grandchild) |
| `other` | other relatives: aunts, cousins, in-laws etc. The type is not given, and some links are missing |
| `group` | family number. People with the same number belong to one extended family |

The columns are easy to read backwards: `parents to` means "is a parent to".

**Ask the user:**
- Killed only, or also kidnapped?
- "Children" of any age, or under 18? Most of the children in these pairs are adults.
- What is "together"? The same date, the same community, or the same place? The table does not say that relatives were
  together at the moment of death. Compare `Event date` and `מקום האירוע`, and say which one you used.
- Count people, pairs or families? A mother killed with three children is 1 parent, 3 children, 3 pairs and 1 family.

Both relatives died, by event date, all fronts (26 Dec 2026):

| | 7-9 Oct 2023 | Whole war |
|---|---|---|
| Couples where both died | 92 | 99 |
| Parents who died and also lost a child | 52 (29 fathers, 23 mothers) | 63 (31 fathers, 32 mothers) |
| Children (any age) who died and also lost a parent | 49 | 60 |
| of them under 18 | 22 | 24 |
| of them both parents died | 21 | 22 |
| Couples who both died with at least one child | 13 | 14 |
| People who died and also lost a sibling | 66 | 71 |
| Grandparents / grandchildren who both died | 11 / 17 | 12 / 20 |
| Families with 2 or more dead | 147 | 172 |
| Families with 3 or more dead | 36 | 44 |

For 7-9 October, 90 of the 92 couples were in the same community, and 86 have exactly the same place in the table.
In one case in the whole-war column the deaths were not together: Mor Shakuri (pid 1459) was killed on October 7, and her
father Roni (pid 2502) in September 2024.

Limits:
- **Relatives who were not killed or kidnapped are not listed.** The data cannot tell how many children were orphaned, how
  many parents lost a child, or how many partners were widowed.
- The additional table is not covered, and recent victims may not have been added yet.

```python
import pandas as pd
db = pd.read_csv('data/oct7database.csv', dtype=str).set_index('pid')
rel = pd.read_csv('data/victims_relationship.csv', dtype=str).set_index('pid')
is_dead = db['Status'].str.contains('killed|died')

def pairs(column, until='9999'):
    """(person, relative) pairs where both died, by event date."""
    out = []
    for pid, cell in rel[column].dropna().items():
        for other in (str(int(float(x))) for x in cell.split(';')):
            if is_dead[pid] and is_dead[other] and max(db.at[pid, 'Event date'], db.at[other, 'Event date']) <= until:
                out.append((pid, other))
    return out

parent_child = pairs('parents to', '2023-10-09')
parents = {p for p, c in parent_child}
children = {c for p, c in parent_child}
minors = {c for c in children if float(db.at[c, 'Age']) < 18}
couples = {frozenset(x) for x in pairs('partners', '2023-10-09')}  # each couple appears twice
```

### Links to a filtered view

- Table: `table.html?pid=34`, or any column: `table.html?front=Gaza&Status=killed,died`. Commas mean "or", `&` means "and".
- War map: `iron_swords_locations.html?to=2023-10-09&front=Gaza`. Parameters: `front`, `role`, `status`, `from`, `to`,
  `date=dd` (filter by death date), `level` (`fronts`, `places`, `marks`, `heat`), `category` (`status`, `roles`), `pid`.
  The full list is in the [map guide](https://info.oct7database.com/map_info.html).

The number shown in a filtered view includes surviving hostages unless they are filtered out by status.

### Making your own chart or table

- Load the csv from this folder, or from
  `https://raw.githubusercontent.com/yuval-harpaz/alarms/master/data/oct7database.csv`.
- Write on the chart: the source (oct7database.com), the date of the data, event date or death date, the date range, the
  fronts, and whether the additional table is included.
- Keep fallen and murdered as separate groups. The cumulative chart uses green (`#6b8e23`) for fallen, red (`#c0392b`) for
  murdered and yellow (`#e0a02c`) for additional.
- For charts by cause of death, show "not recorded" as its own category. Do not drop it.
- These are real people. Keep the design restrained, and do not publish personal details beyond what is in the tables.

To reproduce the cumulative chart:

```python
import pandas as pd
rows = pd.concat([pd.read_csv('data/oct7database.csv', dtype=str),
                  pd.read_csv('data/oct7database_additional.csv', dtype=str)])
rows = rows[rows['Status'].str.contains('killed|died')]
rows['group'] = 'fallen'
rows.loc[rows['Role'].isin(['אזרח', 'צוות רפואי']), 'group'] = 'murdered'
rows.loc[~rows['Status'].str.contains('killed'), 'group'] = 'additional'
date = rows['Death date'].fillna(rows['Event date'])
date = date.str.replace(r'^(\d{4})$', r'\1-12-31', regex=True)     # only the year is known
date = date.str.replace(r'^(\d{4}-\d{2})$', r'\1-15', regex=True)  # only the month is known
rows['date'] = pd.to_datetime(date)
cumulative = rows.groupby(['date', 'group']).size().unstack(fill_value=0).cumsum()
```

### Alarms

`alarms.csv` holds alarms since June 2019, roughly newest first (sort by `time`). `origin` is where the fire came from; `FA` is a false alarm and
should be left out of counts of attacks. `threat` 0 is rockets and missiles, 5 is hostile aircraft, 3 is earthquakes, 2 is
infiltration. One event usually has many rows, so say whether you count alerts (rows) or events (unique
`id`). `id` 0 is not one event: it is shared by alarms from many different days.

## Credibility

The database is built and maintained by civilian volunteers, and is not an official source. It is cross-checked against
official memorial sites, the media, and reports from families and eyewitnesses. Most rows link to a memorial page
(`הנצחה`: IDF, National Insurance, police) and a National Library of Israel record (`הספריה הלאומית`), so individual
entries can be checked. Corrections: info@oct7database.com.

The [project site](https://www.oct7database.com/team) lists who used or cited it, including:
- [Amnesty International report](https://www.amnesty.org/en/documents/mde15/0282/2025/en/)
- [UK 7 October Parliamentary Commission report](https://www.7octparliamentarycommission.co.uk) (Roberts)
- Yesodot 7, the IDF history journal
- The Civil Commission's Kinocide report (contribution on family relations between victims)
- Kan's 7.10.360 virtual museum (used as a starting point)

This list is taken from the project site. The cited passages have not been checked yet.

A comparison with official numbers is planned and not included yet. If your number differs from an official one, first
check the date range, the soldier/civilian definition, and whether the additional table is counted.
