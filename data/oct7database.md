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
| Soldiers | Only those who fell on duty, or also soldiers who were murdered while on leave? Should accidents and friendly fire be included? **Always give the security squads (כיתת כוננות) as a separate number**, see [Role](#role-soldiers-and-civilians). |
| Police, Shin Bet | Only those who fell on duty, or also those who were murdered while off duty? Give both, like soldiers. |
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
- `kidnapped; killed`: reached Gaza alive and died there, in captivity. Not always killed by the captors, see
  [below](#how-many-hostages-were-murdered-in-captivity).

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

### How many hostages were murdered in captivity

There is no single agreed number. Reports give 41 or 44, and some say "died in captivity" while including people who
were kidnapped dead or dying. This section follows a
[thread by the database team](https://threadreaderapp.com/thread/1983300952108241008.html) (October 2025), checked against
`Status` and `סיבת המוות`.

**What the answer must contain, even a short one:**
- How many were murdered or died in captivity: 42 reached Gaza alive and died there. Of them 27 were murdered by the
  captors (in the case of Oded Lifshitz with a doubt, see below), 11 were killed by IDF shelling or shot by mistake by the IDF, 3 died of wounds, illness or lack of medical care,
  and in 1 case (Sahar Baruch) it is not known who shot him. Another 43 were killed before or during the kidnapping, and
  only their bodies reached Gaza.
- How many were killed by the IDF in captivity: 11, and possibly also Sahar Baruch. Do not say that the cause is unknown for
  the other 30: the table below tells what is known.
- Why another source has a different number: mostly because of people who were kidnapped dead or dying, and because of the
  5 people named below. Without the list of names of that source, say that this is the likely reason, not a certain one.
- About one of the 5 people below: as far as is known they were killed on October 7 and did not reach Gaza alive. Mention
  the earlier reports, and that no evidence was found for them.

Of the 251 kidnapped, 85 were killed by the attack or in captivity (Hana Katzir, who died after her release, is not one
of them):

- **43 did not reach Gaza alive** (`Status` starts with `killed; kidnapped`): killed before or during the kidnapping. **Do
  not count them as killed in captivity.** For 5 of them it was once reported that they may have reached Gaza mortally
  wounded and died the same day: Tamir Adar (538), Inbar Haiman (767), Eden Zacharia (968), Idan Shtivi (1329) and Chanan
  Yablonka (1335). The team found no evidence for it. This is one reason for higher numbers elsewhere.
- **42 reached Gaza alive and died there** (`Status` starts with `kidnapped; killed`):

| How they died | People | pids |
|---|---|---|
| Executed in two groups of six, before an IDF strike (Khan Yunis, 14 Feb 2024) or before the IDF arrived (Rafah, 29 Aug 2024) | 12 | 560, 595, 600, 608, 666, 1347; 74, 100, 726, 773, 1336, 1458 |
| Others murdered in captivity. For some, the date or the circumstances are not fully known | 15 | 19, 135, 183, 417, 482, 551, 552, 553, 564, 584, 591, 643, 1734, 1735, 2382 |
| Died of wounds, illness or lack of medical care | 3 | 29, 648, 775 |
| IDF shelling (`הפגזת צה"ל`), for some of them only probable or suspected | 8 | 122, 192, 193, 207, 556, 878, 1636, 1637 |
| Shot by mistake by the IDF after they escaped (`ירי בשוגג`) | 3 | 310, 1327, 1690 |
| Shot during a failed rescue attempt, possibly by mistake by the IDF (`ירי \ ירי בשוגג`) | 1 | 1452, Sahar Baruch |

- **"Murdered" has two meanings here.** Directly by the captors: 27, or 28 with Sahar Baruch. In the view of the database
  team all 42 were murdered, because Hamas held them as human shields. Do not say that all 42 were executed.
- `killed` in `Status` does not say who killed them, and `סיבת המוות` is filled only for the 12 people of the last three
  rows. Blank means not recorded: do not conclude from it that the captors killed them. Use the pids above.
- 3 of the 42 died on October 7 itself, after reaching Gaza: Ofir Tzarfati (29), who was brought badly wounded to Shifa
  hospital and was murdered or died of his wounds there, and two workers from Thailand (1734, 1735). A source that counts
  only those who were held for some time may leave them out.
- Oded Lifshitz (591) is counted as murdered, but **raise the doubt whenever he is reported**: he was kidnapped wounded, and
  it is not clear whether he died of his first wounds, perhaps because of medical neglect, or was deliberately shot again
  later.
- Noa Marciano (482) was wounded in a bombing and later murdered in Shifa hospital.
- Judy Weinstein Haggai (639) is counted with the 43, but this is not certain (see above).

## Role: soldiers and civilians

`Role` tells in what capacity a person died, not only whether they were a soldier.

| Group | How to select |
|---|---|
| Soldiers who fell on duty | `Role` is `חייל` |
| Soldiers who were not on duty | `Role` is `אזרח` and the memorial link (`הנצחה`) is on `idf.il` |
| Local security squad | `Role` is `כיתת כוננות`. They acted as soldiers and nearly all have an IDF page, but are residents of the community |
| Police who fell on duty | `Role` is `שוטר` |
| Police who were not on duty | `Role` is `אזרח` and the memorial link is on `police.gov.il` |
| Shin Bet who fell on duty | `Role` is `שב"כ` |
| Shin Bet who were not on duty | `Role` is `אזרח` and the memorial link is on `shabak.gov.il` |
| Medical, firefighters | `צוות רפואי`, `כבאי` |
| Civilians | `Role` is `אזרח` |

Soldiers on leave, at the Nova party or with their families for the Simchat Torah weekend, were **murdered**. Those on
duty **fell**. Keep this distinction in your wording. Do not use an IDF page alone to count soldiers on duty.

**Whenever you give a number of soldiers, also give the security squads (`כיתת כוננות`) separately**, for the same dates and
filters, even if the user did not ask about them. The IDF counts nearly all of them among its fallen, so a count of `חייל`
alone comes out lower than the IDF number. Do not silently add them to the soldiers, and do not leave them out. If there are
none in the range, say so.

Example: the IDF summary of 2026 (published 1 January 2027) gives 50 dead. By `Death date` in 2026 we have 48 `חייל` and 2
`כיתת כוננות`: Haim Kalomiti (pid 2949) and Benayahu Mellet (pid 2962). Answer "48 soldiers, and 2 members of security
squads, together 50, as the IDF counts", not "48". A yearly summary like this counts by `Death date`, not by the default
`Event date`.

**Police follow the same fell / murdered rule.** Everyone with a memorial page on the police site (`lezichram.police.gov.il`) is a police
victim. Those with `Role` = `שוטר` **fell** on duty, the others were **murdered** off duty: Kim Dukarker (pid 1569), 7 October
2023, and Elad Winkelstein (pid 2676), al-Funduq in the West Bank, January 2025. So on October 7, 58 police were killed: 57 fell
and 1 was murdered.

**So do the Shin Bet** (`shabak.gov.il`): 7 were killed, all on October 7. 5 with `Role` = `שב"כ` **fell** on duty, and 2 were
**murdered** off duty: Ido Edri (pid 737) at the Nova party, and Ilay Nahman (pid 1477) in the shelter at Gama junction.

Later cases of `אזרח` with an IDF page:
- Eitan Zacks (pid 2776), Beer Sheva, June 2025: a soldier on leave for the weekend, so the rule fits.
- Zeev Erlich (pid 2645), Lebanon, November 2024: **an exception, he was not a soldier**. He was a tour guide who entered
  Lebanon because of bad judgement by the army. Count him as a civilian.

**Children**: usually `Age` under 18. Most Israelis are recruited at 18, but some 18-year-olds were still in high school
or not yet recruited. When asked about children, give the under-18 number and mention the 18-year-olds with
`Role` = `אזרח`. Check for an IDF page: two of them (pid 323 and 2776) were soldiers on leave.

**A blank `Age` means unknown, not a child.** Never count these people as under 18, and never read a blank as 0 (0 is a real
age, of babies). In the main table 21 ages are blank:
- 16 workers from Thailand, all kidnapped and released. **They are adults**: the Thai citizens whose age is recorded are 23 to
  43 years old in both tables. For comparison, those from Nepal are 23 to 33, and from the Philippines 32 to 49.
- 5 workers from Gaza, killed at Sha'ar HaNegev junction. Adults too; none of their ages is recorded.

So of the dead, only these 5 have no age. When you give a number by age, say how many ages are missing.

In the additional table 30 ages are blank: 5 Thai workers (adults, as above) and 25 Israelis, **some of whom may be children** (for
example the Shani and Alziadna families). Do not assume an age for them.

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

**Two possible causes.** For some people the cause could not be established, but the evidence left only two options. It is
written with `או` or `\`: `כטב"מ או רקטה` (1), `ירי או רימון` (2), `פצמ"ר או נ.ט.` (2), `ירי \ ירי בשוגג` (3). Do not count them
as certain: give the number without them, and mention the doubt, for example "121, and 1 more by a rocket or a drone".

### Accidents and friendly fire

Soldiers counted as fallen include those killed in accidents, by friendly fire, and in captivity. When a user asks how many
soldiers fell, or fell in battle, **tell them this and give the numbers below**.

| Soldiers (`Role` = `חייל`), whole war, 26 Dec 2026 | |
|---|---|
| All dead | 902 |
| Accidents: `סיבת המוות` contains `תאונה` | 60, of them 40 in the Gaza Strip |
| Friendly fire: contains `בשוגג` or `צה"ל` | 43, of them 3 killed in captivity by IDF shelling, and 1 more in doubt |
| Cause not recorded | 250 |

- **The numbers are a minimum.** The cause is not recorded for every soldier. It is missing for 244 of the 258 soldiers of
  7-9 October 2023, but for only 6 of the 644 after that.
- `תאונה` covers different things: operational accidents, explosions of faulty munitions, and road accidents, also inside
  Israel. **Some of the car accidents may be unrelated to the fighting.** The table does not mark which, so do not guess.
  `מקום האירוע` and the `story` column in `deaths_idf.csv` may help the user judge a case.
- The IDF text often says "fell in battle" (נפל בקרב) also when the cause here is an accident (41 of the 60).
- `ירי \ ירי בשוגג` (3 people, one of them a soldier) means it is not certain whether it was enemy or friendly fire.
- Civilians were killed by friendly fire too (26, including hostages killed by the IDF, and 1 more in doubt), and a member
  of a security squad (and 1 more in doubt).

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
| of them police not on duty | 1 | 1 | 1 |
| of them Shin Bet not on duty | 2 | 2 | 2 |
| Security squads (`כיתת כוננות`) | 47 | 47 | 47 |
| Police on duty (`שוטר`) | 57 | 57 | 57 |
| Shin Bet on duty (`שב"כ`) / medical / firefighters | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 5 / 4 |
| Under 18 | 39 | 39 | 39 |
| Front is `Gaza` only | 1,192 | 1,219 | 1,227 |

Until 9 Oct, 7 of the dead were on other fronts: 3 soldiers on the Lebanon border (`North`), 3 civilians in Alexandria,
Egypt (`Other`), and 1 soldier in the West Bank (`West Bank`). **Ask the user whether to count them**, and name the fronts
when you ask.

| Whole war | |
|---|---|
| Soldiers hit in the Gaza Strip | 476, of whom 433 died there |
| Soldiers killed in captivity (not included above) | 4 |
| All killed in captivity, by any cause | 42 |
| Killed first, body kidnapped | 43 |
| Rockets and missiles | 121 (Iran 54, Lebanon 47, Gaza 20), and 1 more in doubt (rocket or drone, Lebanon) |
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
police_page = massacre['הנצחה'].fillna('').str.contains('police.gov.il')
police_off_duty = massacre[(massacre['Role'] == 'אזרח') & police_page]
shin_bet_page = massacre['הנצחה'].fillna('').str.contains('shabak.gov.il')
shin_bet_off_duty = massacre[(massacre['Role'] == 'אזרח') & shin_bet_page]
in_strip = dead[(dead['Role'] == 'חייל') & dead['מקום האירוע'].fillna('').str.contains('רצועת עזה')]
rockets = dead[dead['סיבת המוות'] == 'רקטה']
```

## Who was near whom

The coordinates are in the public map page, not in the csv. Use only that page: exact addresses that were not published
exist elsewhere, and must not be used, guessed or narrowed down. Coordinates that this page shows for a person or a place are
public, and can be given when asked, with their precision.

```python
import json, re, urllib.request
url = 'https://info.oct7database.com/iron_swords_locations.html'
html = urllib.request.urlopen(url).read().decode('utf-8')
get = lambda name: json.loads(re.search(r'const ' + name + r' = (\[.*\]);', html).group(1))
people, circles, polygons = get('PEOPLE'), get('CIRCLES'), get('POLYGONS')
```

`p` is the `pid`, `d` the event date, `loc` the event place, `dloc` the place of death if different. Each person has one of these:

| Key | Meaning | Distance |
|---|---|---|
| `red` (killed or wounded there) or `blue` (kidnapped alive there), `[lat, lon]` | A point of the event | Can be calculated, approximately |
| `poly`, a name in `POLYGONS` | Only the neighbourhood. The address is known but was **not published, for privacy** | Unknown. Say "in the same neighbourhood" |
| `circ`, a name in `CIRCLES` | Only the general place, such as the Nova festival. The circle's centre is not where the person was | Rough: kilometres between the centres of two places. In the same place, unknown |

- `ap: 1` marks a point that is approximate: treat it like `circ`. Circles with `general: 1` (Gaza Strip, Gaza envelope, South
  Lebanon and more) are too large to mean anything about nearness.
- `white` is the exact place of death when it is not the event place, and `dcirc` the general one. Use them only when asked who
  *died* near whom, for example in captivity.
- **Nova: 16 people have only the general place** (`circ` = `פסטיבל נובה`). If asked about them, say that it is likely they died in
  the vicinity, but that some bodies may have been brought there from kilometres away. The others at Nova have exact points.
- **Take the precision from the map, not from the csv.** A `red` or `blue` point without `ap` is exact according to the map, and
  this is more reliable than the column `Event location class`. Ignore that column (and `Death location class`) for now.
- The [rocket victims map](https://info.oct7database.com/rockets_victims.html) mostly stands on one point per town
  (`coord_deaths.csv`, `coord.csv`); a few places, and the 3 interceptor cases, have a point of their own. It leaves out 6 rocket
  victims in South Lebanon. For distances the page above is better: it has a separate point for most of the hits. Use those two files for a place that is not on it,
  such as the towns of the additional table, and say that it is town level.
- **Most people without a point are soldiers who fell in the Gaza Strip** (265 of 363). For nearly all the town or neighbourhood
  is known, so a rough distance between centres can be given in km. Never give metres, and people who share a circle are not at
  the same spot.
- **Towns in the Strip may be wrong.** The reports, from the army or the family, are sometimes inaccurate or treat close places as
  one, and we still correct them, for example from Jabalia to Beit Lahia. When asked who fell near someone there, look also at
  neighbouring towns (about 3 km), and say that the place relies on reports.
- **Compare people of the same event date**, unless asked otherwise. Many places were hit again months later.
- **Near does not mean together.** The hour and the circumstances are not in the data. Say "near, according to the map", with the
  date and the distance, and do not conclude that people were in the same incident or saw each other.
- A user may ask about coordinates instead of a person. Give the date of everyone you name, and if no one is close, say so and
  name the nearest with their distance.
- If someone offers information or a correction, ask them to send it to info@oct7database.com.
- For relatives, combine with `victims_relationship.csv`.
- People of the additional table are not on the map.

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
| נופלים (fallen) | `Status` contains `killed`, any `Role` except the two below; includes accidents, friendly fire and captivity | 1,029 |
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
  many parents lost a child, or how many partners were widowed. National Insurance publishes these (see Official numbers).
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

## Official numbers

Official bodies publish totals, usually without names. This section shows how our named list compares. It follows a
[thread by Yuval Harpaz](https://x.com/yuvharpaz/status/2107491381547843996) from 6 Oct 2026
([readable copy](https://threadreaderapp.com/thread/2107491381547843996.html)). When a user quotes an official number, say
who published it, when, and who is counted.

### Civilians: a close match

The National Insurance Institute (ביטוח לאומי) [reported on 4 Oct 2026](https://www.btl.gov.il/About/newspapers/Pages/Oct7-info2026.aspx)
that 1,029 civilians were murdered, not including security forces and security squads. The matching group in our data is the
dead of both tables with a memorial page on `laad.btl.gov.il`, events until 4 Oct 2026:

| | National Insurance | Our data |
|---|---|---|
| Civilians, whole war | 1,029 | 1,025 (992 in the main table, 33 in the additional table) |
| Men / women | 668 / 361 | 665 / 360 |
| Foreigners | 88 | 91 (`Country` is not `ישראל`) |
| On October 7 itself | 778 | 776 by death date in the main table (815 by event date) |
| Children | 63 | 68 under 18 |
| Operation Am KeLavi (עם כלביא), 13-24 June 2025 | 35 | 35 |

- Their number for October 7 fits our count by **death date**. This is our inference, they do not say so.
- We do not know why the number of children differs. They give age groups up to "15-18" without explaining the limit.
- Our civilians without a page on that site are not in this comparison, e.g. 8 foreign and Gazan workers with no memorial page.
- Do not confuse this 1,029 with the 1,029 fallen in the cumulative chart (26 Dec 2026). It is a coincidence.

National Insurance also publishes numbers that **our data cannot give**. Quote them with the source: 1,216 orphans, 345 of
them under 18; 300 widowed (231 women, 69 men); 1,204 bereaved parents, 156 of them left with no other children.

### Security forces: an unexplained gap of about 268

| | |
|---|---|
| Ministry of Defense, as quoted in the media | 1,318 (no direct source found) |
| [IDF memorial site](https://www.idf.il/%D7%A0%D7%95%D7%A4%D7%9C%D7%99%D7%9D/%D7%97%D7%9C%D7%9C%D7%99-%D7%94%D7%9E%D7%9C%D7%97%D7%9E%D7%94/) | 970 |
| [Police memorial site](https://lezichram.police.gov.il/main/searchResults;isIron=true) | 71 |
| Shin Bet, and firefighters with an Izkor page | 7 + 2 |
| Gap | 268 |

All as of 6 Oct 2026, from the thread. In our data at that date: 970 with an IDF page, 70 police, 7 Shin Bet, 2 Izkor.

The IDF site shows its current total at the top of the page, but it blocks automated requests. If you cannot open it, use
`deaths_idf.csv`, which is copied from it, and give the user the link.

**Our number matches the IDF site exactly**: on 26 Dec 2026 the site shows 973, and we have 973 people with an IDF
page, the same people as in `deaths_idf.csv`. They are 901 `חייל`, 49 `כיתת כוננות` and 23 `אזרח` (soldiers on leave, and
Zeev Erlich). So the gap is between the ministry and the IDF site, not between the IDF site and us.

The likely explanation is that the Ministry of Defense also counts soldiers who died during the war in circumstances
unrelated to it, and who are not listed as fallen of this war. **This is an impression, not a confirmed fact.**

The IDF site counts war dead "whose names were cleared for publication" (חללי המלחמה ששמותיהם הותרו לפרסום), so names that
were not cleared, if there are any, would be missing there and here. This is also unconfirmed.

The ministry's definition was not published where we looked: its
[page from that day](https://mod.gov.il/%D7%9B%D7%AA%D7%91%D7%95%D7%AA-%D7%95%D7%9E%D7%91%D7%96%D7%A7%D7%99%D7%9D/%D7%97%D7%93%D7%A9%D7%95%D7%AA-%D7%9E%D7%A9%D7%A8%D7%93-%D7%94%D7%91%D7%99%D7%98%D7%97%D7%95%D7%9F/%D7%A9%D7%9C%D7%95%D7%A9-%D7%A9%D7%A0%D7%99%D7%9D-%D7%9C%D7%9E%D7%9C%D7%97%D7%9E%D7%AA-%D7%94%D7%AA%D7%A7%D7%95%D7%9E%D7%94)
is about the wounded and has no number of dead. Do not attribute the gap to suicides or to any other specific cause.

### The total

The media total of 2,347 ([Kan](https://www.kan.org.il/content/kan-news/defense/1105599/)) is 1,029 + 1,318, as quoted in the
thread (the article itself could not be opened for checking, and no source was found for 1,318). Our total at the time was
2,090, including indirect deaths. Nearly all of the difference is the security forces gap above. If a user asks why our
total is lower, explain this, and do not present 2,347 as the number killed in the war without this note.

If another official number differs from yours, first check the date range, event date or death date, the soldier/civilian
definition, and whether the additional table is counted.

## Credibility

The database is built and maintained by civilian volunteers, and is not an official source. It is cross-checked against
official memorial sites, the media, and reports from families and eyewitnesses. Most rows link to a memorial page
(`הנצחה`: IDF, National Insurance, police) and a National Library of Israel record (`הספריה הלאומית`), so individual
entries can be checked. Corrections: info@oct7database.com.

The [project site](https://www.oct7database.com/team) lists who used or cited it, including:
- [Amnesty International report](https://www.amnesty.org/en/documents/mde15/0282/2025/en/)
- [UK 7 October Parliamentary Commission report](https://www.7octparliamentarycommission.co.uk) (Roberts)
- [Yesodot 7](https://www.idf.il/media/x0cj2de2/yesodot_7_165x235_final_010925-compressed.pdf), the IDF history journal
- The Civil Commission's [Kinocide report](https://www.civilc.org/cco7-1-1) (contribution on family relations between victims)
- Kan's [7.10.360 virtual museum](https://www.kan.org.il/content-pages/about360) (used as a starting point)

This list is taken from the project site. The cited passages have not been checked yet.
