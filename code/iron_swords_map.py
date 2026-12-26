"""Build the iron_swords_locations map, public and private.

    python code/iron_swords_map.py            # writes to $WEBSITE
    python code/iron_swords_map.py --verbose  # every note, not only the summary
    python code/iron_swords_map.py --cache x.json   # reuse a saved download
    python code/iron_swords_map.py --help

The columns come from data/oct7database.csv on github and the coordinates from
the google sheet -- see iron_swords_data.py, which also stops a build whose csv
was never pushed.

Four files, from one template:

    iron_swords_locations.html            public,  Hebrew
    iron_swords_locations_en.html         public,  English
    iron_swords_locations_private.html    private, Hebrew   (gitignored)
    iron_swords_locations_private_en.html private, English  (gitignored)

The private pair carries every exact coordinate we hold and no polygons. The
public pair replaces the coordinates of anyone inside an area whose addresses
were never published with that area's ring -- except the people listed in
data/coord_exact.tsv, whose own place is already public (see
iron_swords_exact.py). Both pairs are one self-contained
file: the private coordinates are never written to a geojson beside the html,
because a file next to a page is not protected by a login on that page.

Marker colours follow war_victims_map_plan.md. The first part of Status decides
the colour of the point, and the rest decides whether there is a second one:

    Status begins with kidnapped -> blue, the person was taken alive
    anything else                -> red, killed where the event happened
    killed before kidnapped      -> red only; the place the body was retrieved
                                    from is not a death location
    a death coordinate elsewhere -> an additional white marker

Blue therefore means taken alive, not survived. What became of a hostage is
told by the white marker and by the survivor note, not by the colour of the
point they were taken from.

Which kidnapped the blue mark stands for is a choice on the page, offered in
a menu under the killed/taken colouring: everyone the csv records as
kidnapped, the people taken alive (the rule above, and the default), or the
people who survived captivity. Whoever the choice leaves out is drawn as a
red event mark instead. The white death marks stay as they are. That
regrouping happens on the page over the same records; the build only supplies
its labels.

An unknown Status stops the build only when those rules cannot decide it. A
new combination that the rules do handle is reported and built, so the daily
job does not fail on a wording the csv has just started using.
"""
import csv
import io
import json
import os
import subprocess
import sys
from collections import Counter
from contextlib import nullcontext, redirect_stdout

from shapely.geometry import shape

from iron_swords_data import load_people
from iron_swords_exact import load_exact
from iron_swords_places import (load_circles, place_people, report,
                                report_general, resolve)
from normalize_semicolons import normalize
from polygons import load_polygons, area_for

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, 'code', 'iron_swords_template.html')
# Where the built pages go. No default: the one that used to sit here named
# the checkout it happens to be, and a build that silently writes somewhere
# else is worse than one that says it has nowhere to write.
WEBSITE = os.environ.get('WEBSITE')
if not WEBSITE:
    raise SystemExit('WEBSITE is not set: it is the directory the built pages '
                     'are written into')
BASENAME = 'iron_swords_locations'

# Used only if a build somehow draws nothing; the opening centre is computed
# per build from the marks inside REGION.
CENTER_FALLBACK = [32.236036, 35.137024]

# What the map is about. Marks outside it -- the UAE, Egypt -- are drawn and
# clickable, but get no say in where the map opens or how a filtered url frames
# itself: a midrange takes the extremes literally, so one point in the Gulf
# would put the centre in Saudi Arabia. Passed to the page, so the framing there
# uses the same box rather than a second copy of these numbers.
REGION = {'south': 29.0, 'north': 34.5, 'west': 33.0, 'east': 36.6}

# The eight values the plan tabulated. Anything else is reported.
KNOWN_STATUS = {
    'killed',
    'kidnapped; released',
    'kidnapped; killed; retrieved',
    'killed; kidnapped; retrieved',
    'killed; kidnapped; returned',
    'kidnapped; killed; returned',
    'kidnapped; rescued',
    'kidnapped; released; died',
}

# The buttons at the top of the filter panel. Each one is a name and a url:
# the whole view the button puts the map into -- the dates, the fronts, the
# level it is drawn at, where it looks and which tiles it looks through --
# written exactly as the address bar writes them. So a button is made by
# shaping the map by hand and copying the url out of the address bar, and
# nothing here needs to know what any of the parameters mean.
#
# The first has no query at all, which is the bare page: the whole war, every
# front, no filter. Iraq is inside it and inside צפון, and in nothing else.
CAMPAIGNS = [
    {'name': 'חרבות ברזל (הכל)', 'name_en': 'Iron Swords (all)', 'url': ''},
    {'name': '7 באוקטובר', 'name_en': 'Oct 7',
     'url': 'to=2023-10-07&center=31.39643,34.39682&zoom=12'
            '&base=esri-2024-11-18&level=places&front=Gaza'},
    {'name': 'תמרון בעזה', 'name_en': 'Gaza ground manoeuvre',
     'url': 'from=2023-10-27&to=2025-10-10&center=31.33575,34.30678&zoom=14'
            '&front=Gaza&layers=localities&category=roles'},
    {'name': 'עם כלביא', 'name_en': 'Twelve-Day War',
     'url': 'from=2025-06-13&to=2025-06-24&center=32.26233,35.03373&zoom=9'
            '&front=Iran&level=places'},
    {'name': 'שאגת הארי', 'name_en': 'Epic Fury',
     'url': 'from=2026-02-28&to=2026-06-17&center=32.42402,35.06287&zoom=9'
            '&front=North,Iran&level=places'},
    {'name': 'צפון', 'name_en': 'North',
     'url': 'front=North,Iraq&center=33.07083,35.49477&zoom=11'
            '&level=places&category=roles&base=govmap'},
]

# The page the question mark beside the search box points at: the map's own
# guide, on the same site as the map.
HELP_URL = 'https://info.oct7database.com/map_info'

LABELS = {
    'he': {
        'title': 'מפת מיקומים – חרבות ברזל',
        'search': 'חיפוש לפי שם או מקום...',
        'killed': 'מקום אירוע',
        'killed_exact': 'מקום אירוע (רצח/נפילה) - מדויק',
        'killed_approx': 'מקום אירוע - מקורב',
        'kidnapped': 'מקום חטיפה',
        'kidnapped_exact': 'מקום חטיפה - מדויק',
        'kidnapped_approx': 'מקום חטיפה - מקורב',
        'died': 'מקום מוות',
        'unpublished': 'מיקום לא פורסם',
        'died_exact': 'מקום מוות - מדויק',
        'died_approx': 'מקום מוות - מקורב',
        'died_note': 'אם שונה ממקום האירוע',
        # What the (i) at the end of a legend row opens. One per kind of
        # approximate mark, and one for the rings the public map draws instead
        # of the addresses it is not allowed to publish.
        'info_killed_approx':
            'הסימון מציג את האזור הכללי שבו אירע המקרה, כאשר לא קיימת נקודת '
            'ציון מדוייקת.',
        'info_died_approx':
            'הסימון מציג את האזור הכללי שבו אירע המוות (אם שונה ממקום האירוע), '
            'כאשר לא קיימת נקודת ציון מדוייקת.',
        'info_kidnapped_approx':
            'הסימון מציג את האזור הכללי שבו אירעה החטיפה, כאשר לא קיימת נקודת '
            'ציון מדוייקת. קיים מקרה אחד.',
        'info_areas':
            'סימון זה מרכז כמה נרצחים/נופלים באותו אזור. המיקומים המדויקים '
            'ידועים, אך אינם מוצגים במפה מטעמי שמירה על הפרטיות.',
        'hostages': 'חטופים',
        'at_event': '(אירוע)',
        'at_death': '(מוות)',
        'others': 'אחרים',
        'areas': 'מקבץ אזורי (שכונה/יישוב)',
        'legend': 'מקרא',
        'all': 'הכל',
        'clear': 'נקה',
        'reset': 'איפוס',
        'reset_hint': 'ביטול כל הסינונים וחזרה לתצוגת ברירת המחדל',
        'help': 'מידע נוסף',
        'halo_hint': 'לחץ לשינוי עיצוב הטקסט',
        'localities': 'גבולות שכונות ויישובים (OSM)',
        'neighbourhoods': 'מרכזי שכונות (OCHA)',
        'front': 'זירה',
        # What a view button says on hover, where it keeps every front.
        'all_fronts': 'כל הזירות',
        'level_fronts': 'זירות',
        'level_places': 'יישובים',
        'level_marks': 'מיקומים מדויקים',
        'level_heat': 'מפת חום',
        'heat_smooth': 'רדיוס החלקה',
        'km': 'ק"מ',
        'heat_units': 'הרוגים לקמ"ר',
        'panel_hint': 'תצוגה ושכבות',
        'panel_display': 'תצוגה',
        'panel_colour': 'פילוח',
        'panel_base': 'מפת רקע',
        'panel_layers': 'שכבות ברצועת עזה',
        'panel_halo': 'הדגשת טקסט',
        'cat_status': 'נהרגו \\ נחטפו',
        'cat_roles': 'אזרחים \\ שוטרים \\ חיילים',
        'cat_off': 'פילוח מעומעם לא חל בתצוגת מיקומים מדויקים',
        # The three groups the blue mark can stand for, offered in a menu
        # under the נהרגו \\ נחטפו button, behind the words that say what the
        # menu is choosing: which of them the blue mark is.
        'in_blue': 'בכחול:',
        'taken_any': 'כל החטופים',
        'taken_alive': 'נחטפו חיים',
        'taken_survived': 'שרדו את השבי',
        'slice_killed': 'נהרגו במקום האירוע',
        'slice_taken': 'נחטפו חיים',
        'slice_kidnapped': 'נחטפו',
        'slice_lost': 'נהרגו או נספו בשבי',
        'slice_survived': 'שרדו את השבי',
        'killed_short': 'נהרגו',
        'taken_short': 'נחטפו חיים',
        'taken_any_short': 'נחטפו',
        'survived_short': 'שרדו',
        'any_note':
            'הכחול מסמן כל מי שנחטף, כולל מי שנרצחו ורק אז נחטפו.',
        'survived_note':
            'הכחול מסמן חטופים ששרדו את השבי, כולל מי שנפטרו לאחר השחרור.',
        'role_civil': 'אזרחים, כבאים וצוותים רפואיים',
        'role_police': 'משטרה',
        'role_forces': 'חיילים, שב"כ וכיתות כוננות',
        'civil_short': 'אזרחים',
        'police_short': 'משטרה',
        'forces_short': 'צבא',
        'g_strip': 'רצועת עזה',
        'g_envelope': 'עוטף עזה',
        'g_lebanon': 'דרום לבנון',
        'g_north': 'גבול הצפון',
        'no_survivors': 'ללא שורדי שבי ששוחררו או חולצו',
        'role': 'תפקיד',
        'status': 'סטטוס',
        'unspecified': 'לא צוין',
        'showing': 'מוצגים',
        'unplaced': 'ללא מיקום:',
        'filters': 'סינון',
        'by_event_date': 'תאריך האירוע',
        'by_death_date': 'תאריך המוות',
        'private': 'מפה פרטית – כוללת כתובות מדויקות שלא פורסמו. לא לשיתוף.',
    },
    'en': {
        'title': 'Iron Swords locations',
        'search': 'Search by name or place...',
        'killed': 'Event location',
        'killed_exact': 'Event location (murdered/fallen) - exact',
        'killed_approx': 'Event location - approximate',
        'kidnapped': 'Kidnapping location',
        'kidnapped_exact': 'Kidnapping location - exact',
        'kidnapped_approx': 'Kidnapping location - approximate',
        'died': 'Death location',
        'unpublished': 'location not published',
        'died_exact': 'Death location - exact',
        'died_approx': 'Death location - approximate',
        'died_note': 'if different from the event location',
        'info_killed_approx':
            'The mark shows the general area the event happened in, where no '
            'exact coordinate is held.',
        'info_died_approx':
            'The mark shows the general area the death happened in (where that '
            'differs from the event location), and no exact coordinate is held.',
        'info_kidnapped_approx':
            'The mark shows the general area the kidnapping happened in, where '
            'no exact coordinate is held. There is one such case.',
        'info_areas':
            'This mark gathers several people murdered or fallen in one area. '
            'The exact locations are known, but are not shown on the map, to '
            'protect privacy.',
        'hostages': 'Hostages',
        'at_event': '(event)',
        'at_death': '(death)',
        'others': 'Others',
        'areas': 'Area cluster (neighbourhood/locality)',
        'legend': 'Legend',
        'all': 'All',
        'clear': 'Clear',
        'reset': 'Reset',
        'reset_hint': 'Clear every filter and return to the default view',
        'help': 'More information',
        'halo_hint': 'Click to change text styling',
        'localities': 'Locality boundaries (OSM)',
        'neighbourhoods': 'Neighbourhood centres (OCHA)',
        'front': 'Front',
        # What a view button says on hover, where it keeps every front.
        'all_fronts': 'All fronts',
        'level_fronts': 'Fronts',
        'level_places': 'Localities',
        'level_marks': 'Exact locations',
        'level_heat': 'Heatmap',
        'heat_smooth': 'Smoothing radius',
        'km': 'km',
        'heat_units': 'deaths per km²',
        'panel_hint': 'Display and layers',
        'panel_display': 'Display',
        'panel_colour': 'Breakdown',
        'panel_base': 'Base map',
        'panel_layers': 'Layers in the Gaza Strip',
        'panel_halo': 'Text styling',
        'cat_status': 'Killed / taken',
        'cat_roles': 'Civilians / police / soldiers',
        'cat_off': 'a dimmed breakdown is not used at the level of exact '
                   'locations',
        # The three groups the blue mark can stand for, offered in a menu
        # under the killed / taken button, behind the words that say what the
        # menu is choosing: which of them the blue mark is.
        'in_blue': 'In blue:',
        'taken_any': 'All kidnapped',
        'taken_alive': 'Taken alive',
        'taken_survived': 'Survived captivity',
        'slice_killed': 'Killed at the event',
        'slice_taken': 'Taken alive',
        'slice_kidnapped': 'Kidnapped',
        'slice_lost': 'Killed, or died in captivity',
        'slice_survived': 'Survived captivity',
        'killed_short': 'killed',
        'taken_short': 'taken alive',
        'taken_any_short': 'kidnapped',
        'survived_short': 'survived',
        'any_note':
            'Blue marks everyone the csv records as kidnapped, those killed '
            'before they were taken included.',
        'survived_note':
            'Blue marks hostages who survived captivity, including those who '
            'died after release.',
        'role_civil': 'Civilians, firefighters, medical teams',
        'role_police': 'Police',
        'role_forces': 'Soldiers, Shin Bet, standby squads',
        'civil_short': 'civilians',
        'police_short': 'police',
        'forces_short': 'forces',
        'g_strip': 'Gaza Strip',
        'g_envelope': 'Gaza envelope',
        'g_lebanon': 'South Lebanon',
        'g_north': 'Northern border',
        'no_survivors': 'released and rescued hostages not counted',
        'role': 'Role',
        'status': 'Status',
        'unspecified': 'Unspecified',
        'showing': 'Showing',
        'unplaced': 'not placed:',
        'filters': 'Filters',
        'by_event_date': 'Event date',
        'by_death_date': 'Death date',
        'private': 'Private map – holds exact unpublished addresses. Do not share.',
    },
}


# Points we hold ourselves, for people the google sheet has no coordinate for.
# Only where the circle the person falls into says the wrong thing about them:
# pid 964 was taken alive from the Nova festival and had no point of her own,
# so she was drawn inside the festival's red disc -- the one person on it who
# was not killed there, reading as one of the Nova dead. This is where she was
# taken, as near as it is known, which is why the page draws it as a solid
# square rather than the outline it gives an address.
#
# The sheet wins if it ever gains a coordinate for the same pid.
APPROX_EVENT = {964: (31.398951, 34.463972)}


def approximate(people):
    """Fill in the points we hold outside the sheet, flagged as approximate.

    Before place_people(), which hands a circle to everyone with no event
    coordinate: with a point of their own they are not on a circle at all.
    """
    for person in people:
        coo = APPROX_EVENT.get(person['pid'])
        if coo and person['event_coo'] is None:
            person['event_coo'] = coo
            person['approx'] = True


def markers(person, unknown):
    """(red, blue, white) coordinates for one person, any of them None."""
    status = person['Status'].strip()
    parts = [p.strip() for p in status.split(';') if p.strip()]
    event, death = person['event_coo'], person['death_coo']

    if status not in KNOWN_STATUS:
        unknown[status] += 1

    # Blue is now "taken alive", full stop: any Status that opens with
    # kidnapped, whether or not it ends in killed. Red is left for those who
    # were killed where the event happened. What became of someone taken alive
    # is told by the white marker and by the survivor note, not by the colour
    # of the point they were taken from.
    taken_alive = bool(parts) and parts[0] == 'kidnapped'

    if 'killed' in parts:
        if 'kidnapped' in parts and parts.index('killed') < parts.index('kidnapped'):
            # Killed at the scene, the body taken and later retrieved. Where it
            # was retrieved from is not where he died.
            return event, None, None
    elif 'released' not in parts and 'rescued' not in parts:
        raise ValueError(
            f'pid {person["pid"]}: Status {status!r} has neither killed nor '
            f'released/rescued, so no colour rule applies. Add it to '
            f'war_victims_map_plan.md and to markers() in this file.')

    # A death coordinate only means something for someone who died; the people
    # who came home have one that is not a death place.
    white = death if 'killed' in parts else None
    return (None, event, white) if taken_alive else (event, None, white)


def survivor_note(person):
    """(Hebrew, English) note for someone who came back from captivity, else None.

    Read off Status, not off the blue marker: someone with no coordinate has no
    marker at all, and it is exactly there that the note is needed. On a circle
    there is no colour to say it -- a released hostage sits in the same orange
    dot as the people murdered at that place, which is how pid 964 read as one
    of the Nova dead. Gendered, Hebrew having no neutral form here.
    """
    parts = [p.strip() for p in person['Status'].split(';') if p.strip()]
    if 'kidnapped' not in parts or 'killed' in parts or 'died' in parts:
        return None
    if 'released' not in parts and 'rescued' not in parts:
        return None
    return ('שורדת שבי' if person['Gender'] == 'F' else 'שורד שבי',
            'captivity survivor')


def death_circle(person, white, geometry):
    """The circle someone is drawn on at the place they died, or None.

    For anyone killed somewhere other than where the event was, when that
    death place has no coordinate of its own -- the same rule the white mark
    follows when the sheet does hold one. Not for a body retrieved from
    somewhere: killed before kidnapped in Status means the place written as
    the death place is where he was brought back from, not where he died.

    It began as a rule for hostages alone, whose death place is written
    without the 'רצועת עזה' the event places carry -- bare רפיח, ג'באליה --
    so the join runs through the alias rows in data/coord_circle.csv rather
    than matching by string. Fix the names in the csv and the aliases can go.
    """
    parts = [x.strip() for x in person['Status'].split(';') if x.strip()]
    if 'killed' not in parts or white:
        return None
    if 'kidnapped' in parts and parts.index('killed') < parts.index('kidnapped'):
        return None
    place, event = normalize(person['מקום המוות']), normalize(person['מקום האירוע'])
    if not place or place == event or event.startswith(place + '; '):
        # No death place, or the same one, or a coarser name for the same one
        # -- 'דרום לבנון' under 'דרום לבנון; חולא' -- which says nothing the
        # event place did not, and would put a white mark at a region's point.
        return None
    circles, declined, aliases = geometry
    kind, circle = resolve(place, circles, declined, aliases)
    if circle and person['circle'] and \
            circle['name_he'] == person['circle']['name_he']:
        # Died where they were taken from, by two different spellings that land
        # on one circle. One dot, one list -- not a name in both of them.
        return None
    return (place, kind, circle)


def person_record(person, red, blue, white):
    """The compact dict the page filters on. Absent keys keep the file small."""
    record = {
        'p': person['pid'],
        'n': f'{person["שם פרטי"]} {person["שם משפחה"]}'.strip(),
        'd': person['Event date'],
        's': person['Status'],
    }
    name_en = f'{person["first name"]} {person["last name"]}'.strip()
    if name_en:
        record['ne'] = name_en
    # Family name kept apart from the display name: the popups sort on it, and
    # a surname of two words cannot be recovered from 'first last'.
    for key, column in (('ln', 'שם משפחה'), ('lne', 'last name')):
        if person[column].strip():
            record[key] = person[column].strip()
    note = survivor_note(person)
    if note:
        record['note'], record['note_en'] = note
    for key, column in (('dd', 'Death date'), ('r', 'Role'), ('f', 'front'),
                        ('loc', 'מקום האירוע'), ('loce', 'Event location')):
        if person[column]:
            record[key] = person[column]
    if white:
        # The white marker stands somewhere else entirely -- a hospital, a spot
        # in Gaza -- so it has to be labelled with the death place. Labelling it
        # with the event place is what made pid 2416's x at Afula read as Jenin.
        for key, column in (('dloc', 'מקום המוות'), ('dloce', 'Death location')):
            if person[column]:
                record[key] = person[column]
    for key, coo in (('red', red), ('blue', blue), ('white', white)):
        if coo:
            record[key] = [round(coo[0], 6), round(coo[1], 6)]
    # A point of ours rather than the sheet's, and not an address: the page
    # draws it as a solid mark, the way it draws the circles.
    if person.get('approx'):
        record['ap'] = 1
    return record


def build(people, private, areas, geometry, exact):
    """(records, polygons, hidden, unplaced_deaths, nowhere, idle) per visibility level.

    exact is data/coord_exact.tsv as load_exact() returns it. idle lists the
    pids in it that no ring would have blurred anyway, so their row does
    nothing; it is only meaningful for the public build.
    """
    records, rings, hidden, nowhere = [], {}, [], []
    shielded = set()
    unknown, unplaced_deaths = Counter(), {}
    no_link_text = set()

    for person in people:
        red, blue, white = markers(person, unknown)
        record = person_record(person, red, blue, white)

        found = death_circle(person, white, geometry)
        if found:
            place, kind, circle = found
            if circle:
                record['dcirc'] = circle['name_he']
            else:
                unplaced_deaths.setdefault((place, kind), []).append(person['pid'])

        # In data/coord_exact.tsv: their place is already public, so the ring
        # over their neighbours is not drawn over them.
        named = person['pid'] in exact
        source = exact.get(person['pid'])

        if not private:
            # A coordinate inside an area whose addresses were never published
            # is replaced by the ring. Applied to the death point too: it is a
            # coordinate in the same file, and it can fall in the same area.
            for key in ('red', 'blue', 'white'):
                coo = record.get(key)
                if not coo:
                    continue
                props = area_for(person['מקום האירוע'], coo, areas)
                if props is None or props['public_exact']:
                    continue
                if named:
                    shielded.add(person['pid'])
                    continue
                record.pop(key)
                ring = next((g for p, g in areas if p['name_he'] == props['name_he']
                             and g is not None), None)
                if ring is None:
                    # Recorded as private but never drawn: nothing to show, and
                    # publishing the point is exactly what must not happen.
                    hidden.append((person['pid'], props['name_he']))
                    continue
                record['poly'] = props['name_he']
                # Which mark the ring stands in for. Zoomed out the page draws
                # a settlement as one circle split by colour, and a person whose
                # point was replaced still has to count as the red or the blue
                # they would have been. Only for an event mark: a ring standing
                # in for a white x is a death place, and that is counted at the
                # event, not twice.
                if key in ('red', 'blue'):
                    record['pk'] = key
                rings[props['name_he']] = (props, ring)

        # The publication that already put this area's addresses in the open.
        # It is the reason the marker is allowed to stand on the exact spot, so
        # the popup names it and links to it: the addresses were published
        # there, not here. Read from the event point, the one both the red and
        # the blue marker stand on, and gone from the record when that point
        # was replaced by a ring just above.
        coo = record.get('red') or record.get('blue')
        if source:
            # The tsv row's own publication, whatever area the point is in.
            record['src'], record['url'] = source
            # Reaches the death popup too, unlike an area's own source.
            record['srcd'] = 1
        elif coo:
            props = area_for(person['מקום האירוע'], coo, areas)
            if props and props['public_exact'] and props['source_url']:
                if not props['source_text']:
                    no_link_text.add(props['name_he'])
                else:
                    record['src'] = props['source_text']
                    record['url'] = props['source_url']

        if person['circle']:
            record['circ'] = person['circle']['name_he']
        # Someone with no coordinate, no circle and no ring is still written
        # out. Nothing draws them -- they carry no key to be drawn by -- but
        # the page's front view lumps every case of a front into one mark, and
        # a front that leaves its unplaced people out is counted short.
        if not any(k in record for k in ('red', 'blue', 'white', 'circ', 'poly',
                                          'dcirc')):
            nowhere.append(record['p'])
        records.append(record)

    if no_link_text:
        print('\npublished areas with a source_url but no source_text, so the '
              'popup has nothing to write the link on:')
        for name in sorted(no_link_text):
            print(f'  {name}')

    if unknown:
        print('\nStatus values not in the plan\'s table -- the colour rules '
              'handled them, check the table is still right:')
        for status, n in unknown.most_common():
            print(f'  {n:>4}  {status!r}')

    polygons = [{'name_he': props['name_he'],
                 'name_en': props.get('name_en') or props['name_he'],
                 'ring': [list(c) for c in ring.exterior.coords]}
                for props, ring in rings.values()]
    idle = sorted(pid for pid in exact if pid not in shielded)
    return records, polygons, hidden, unplaced_deaths, nowhere, idle


def translation_gaps(people):
    """Hebrew that reaches the English map untranslated.

    Nothing breaks: every label falls back to the Hebrew. But the English map
    then shows a Hebrew name, so this is the queue for data/dictionaries.json.
    """
    gaps = {'מקום האירוע': Counter(), 'מקום המוות': Counter(), 'name': []}
    for person in people:
        for he_col, en_col in (('מקום האירוע', 'Event location'),
                               ('מקום המוות', 'Death location')):
            if person[he_col].strip() and not person[en_col].strip():
                gaps[he_col][person[he_col].strip()] += 1
        if not f'{person["first name"]}{person["last name"]}'.strip():
            gaps['name'].append(person['pid'])

    if not any(gaps[k] for k in gaps):
        return
    print('\nmissing English, shown in Hebrew on the English map:')
    for he_col in ('מקום האירוע', 'מקום המוות'):
        for place, n in gaps[he_col].most_common():
            print(f'  {n:>4}  {he_col}  {place}')
    if gaps['name']:
        print(f'  {len(gaps["name"]):>4}  people with no English name: '
              f'{", ".join(str(p) for p in gaps["name"][:20])}')


def filter_translations(lang):
    """Raw value -> what the filter list shows, per language.

    data/dictionaries.json stores each pair in one direction only, and not the
    same direction for every column: frontEn and statusEn are English keyed to
    Hebrew, roleHe is Hebrew keyed to English. The csv holds the key side, so
    each language translates a different pair of fields and leaves the third.
    """
    with open(os.path.join(ROOT, 'data', 'dictionaries.json'), encoding='utf-8') as f:
        words = json.load(f)
    if lang == 'he':
        return {'f': words['frontEn'], 's': words['statusEn'], 'r': {}}
    return {'f': {}, 's': {}, 'r': words['roleHe']}


def localities_payload():
    """Gaza boundaries for the reference overlay, or [] if never fetched.

    Deliberately not merged into the polygon layer: these carry no privacy
    meaning, they only say which neighbourhood an orange dot stands in.
    """
    path = os.path.join(ROOT, 'data', 'coord_locality.geojson')
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as f:
        collection = json.load(f)

    areas = [{'name': p['name_en'] or p['name'],
              'name_he': p['name_he'] or p['name_en'] or p['name'],
              'level': p['admin_level'],
              'size': shape(feature['geometry']).area,
              'geometry': feature['geometry']}
             for feature in collection['features']
             for p in [feature['properties']]]

    # Biggest first, so the smallest area a point falls in is drawn last and is
    # the one that answers the hover. Sorting on admin_level would not do it:
    # as text '10' sorts before '8', which put the Gaza municipality on top of
    # every neighbourhood inside it and made all of them read עזה.
    areas.sort(key=lambda a: -a['size'])
    for area in areas:
        del area['size']
    return areas


def neighbourhoods_payload():
    """OCHA neighbourhood centres, or [] if never fetched. Names only, no shape:
    OSM has neighbourhood polygons for Gaza City alone, and these cover the
    Strip -- Rafah and Khan Yunis included, which have no polygons anywhere."""
    path = os.path.join(ROOT, 'data', 'coord_neighbourhood.csv')
    if not os.path.exists(path):
        return []
    with open(path, newline='', encoding='utf-8') as f:
        return [{'name': row['name'], 'municipality': row['municipality'],
                 'lat': float(row['lat']), 'lon': float(row['lon'])}
                for row in csv.DictReader(f) if row['name']]


def camps_payload():
    """Refugee camp borders, or [] if the file is missing. Traced from map
    snapshots (~/Data/camps/*.png) georeferenced on the OCHA neighbourhood
    centres they share, so they ride on the OCHA layer."""
    path = os.path.join(ROOT, 'data', 'coord_camp.geojson')
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as f:
        collection = json.load(f)
    return [{'name': feature['properties']['name'],
             'name_he': feature['properties']['name_he'],
             'geometry': feature['geometry']}
            for feature in collection['features']]


def places_payload():
    """City and town names for the base map, or [] if never fetched.

    The satellite tiles carry no names of their own, so without these the reader
    is looking at fields. Cities and towns from OSM -- see fetch_places.py for
    why the map holds the names instead of a labelled tile layer. Each row keeps
    the local name as the fallback both languages share.
    """
    path = os.path.join(ROOT, 'data', 'coord_place.csv')
    if not os.path.exists(path):
        return []
    with open(path, newline='', encoding='utf-8') as f:
        return [{'he': row['name_he'] or row['name'],
                 'en': row['name_en'] or row['name'],
                 'city': row['place'] == 'city',
                 'lat': float(row['lat']), 'lon': float(row['lon'])}
                for row in csv.DictReader(f)]


def place_english(people):
    """{normalised Hebrew place: English}, out of the csv's own two pairs of
    columns. A circle carries no English of its own -- it would be a second
    copy of what the csv already says about that place -- so this is where a
    circle's label on the English map comes from. Where the csv is not
    consistent about a name the most common form wins; check_locations.py is
    the tool for making it consistent.

    A name nobody carries on its own, only as the head of longer paths --
    רצועת עזה, which everyone in the Strip has in front of a town -- takes the
    head of those paths' English, when the two paths run part for part:
    'Gaza Strip' out of 'Gaza Strip; Rafah'. Only where the csv has no direct
    form.
    """
    direct, derived = {}, {}
    for person in people:
        for he_col, en_col in (('מקום האירוע', 'Event location'),
                               ('מקום המוות', 'Death location')):
            he, en = normalize(person[he_col]), person[en_col].strip()
            if not he or not en:
                continue
            direct.setdefault(he, Counter())[en] += 1
            he_parts = he.split('; ')
            en_parts = [x.strip() for x in en.split(';')]
            if len(en_parts) != len(he_parts):
                continue
            for k in range(1, len(he_parts)):
                head = '; '.join(he_parts[:k])
                derived.setdefault(head, Counter())['; '.join(en_parts[:k])] += 1
    english = {he: forms.most_common(1)[0][0] for he, forms in derived.items()}
    english.update({he: forms.most_common(1)[0][0]
                    for he, forms in direct.items()})
    return english


# A pie on a caption stands this far south of it: right on it, the number in
# the pie hid under the name.
LABEL_SOUTH_KM = 0.5


def pie_point(circle, captions):
    """Where the settlement's pie stands, when coord_circle.csv says other
    than on the circle: 'mean', or for 'label' the [lat, lon] of the OSM
    caption of the same name, LABEL_SOUTH_KM below it. None when the row says
    nothing."""
    pie = circle.get('pie')
    if pie == 'mean' or not pie:
        return pie
    if pie == 'label':
        name = circle['name_he'].split('; ')[-1]
        if name in captions:
            lat, lon = captions[name]
            return [round(lat - LABEL_SOUTH_KM / 111.32, 6), lon]
        print(f'pie: label, but no caption in coord_place.csv is called '
              f'{name} -- the pie stays on the circle')
        return None
    print(f"unknown pie: {pie} on {circle['name_he']} -- "
          f"'mean' and 'label' are what the build reads")
    return None


def circles_payload(circles, records, english):
    used = {r['circ'] for r in records if 'circ' in r}
    used |= {r['dcirc'] for r in records if 'dcirc' in r}
    captions = {p['he']: [p['lat'], p['lon']] for p in places_payload()}
    # general marks a too_general circle: a point chosen so its people are on
    # the map at all, which the popup says in as many words. pie is where a
    # settlement's pie stands when not on the circle; a circle carrying one is
    # sent even with nobody on it, since the settlement's exact points still
    # make a pie -- and a circle with no people draws nothing.
    payload = []
    for name, c in sorted(circles.items()):
        pie = pie_point(c, captions)
        if name not in used and not pie:
            continue
        payload.append({'name_he': c['name_he'],
                        'name_en': english.get(c['name_he'], ''),
                        'lat': c['lat'], 'lon': c['lon'],
                        **({'general': 1} if c['general'] else {}),
                        **({'pie': pie} if pie else {})})
    return payload


def map_center(records, circles, polygons, report=False):
    """Midrange of everything drawn inside REGION: (min + max) / 2 per axis.

    The midrange sits in the middle of the ground covered rather than in the
    middle of the crowd, so the sparse north weighs as much as the envelope.
    That also makes it defenceless against a single far-off mark, which is why
    it is computed over REGION alone.

    report says what was left out of the framing. Off by default: the centre is
    computed six times a build -- four files and the two summary lines -- and
    the same sentence six times reads as six different findings. The Hebrew
    public pass asks for it, and the count is the same for all six.
    """
    point = {c['name_he']: (c['lat'], c['lon']) for c in circles}
    ring = {}
    for poly in polygons:
        lats = [c[1] for c in poly['ring']]
        lons = [c[0] for c in poly['ring']]
        ring[poly['name_he']] = (sum(lats) / len(lats), sum(lons) / len(lons))

    lats, lons = [], []
    for record in records:
        for key in ('red', 'blue', 'white'):
            if key in record:
                lats.append(record[key][0])
                lons.append(record[key][1])
        for key, table in (('circ', point), ('dcirc', point), ('poly', ring)):
            if record.get(key) in table:
                lat, lon = table[record[key]]
                lats.append(lat)
                lons.append(lon)

    inside = [(lat, lon) for lat, lon in zip(lats, lons)
              if REGION['south'] <= lat <= REGION['north']
              and REGION['west'] <= lon <= REGION['east']]
    if not inside:
        return CENTER_FALLBACK
    lat_values = [lat for lat, _ in inside]
    lon_values = [lon for _, lon in inside]
    dropped = len(lats) - len(inside)
    if dropped and report:
        print(f'  {dropped} marks outside the region ignored when centring')
    return [round((min(lat_values) + max(lat_values)) / 2, 6),
            round((min(lon_values) + max(lon_values)) / 2, 6)]


def render(records, circles, polygons, localities, neighbourhoods, lang,
           private, unplaced):
    with open(TEMPLATE, encoding='utf-8') as f:
        html = f.read()

    dates = sorted(r['d'] for r in records if r['d'])
    labels = LABELS[lang]

    config = {
        'lang': lang,
        'labels': labels,
        'campaigns': CAMPAIGNS,
        'center': map_center(records, circles, polygons,
                             report=lang == 'he' and not private),
        'region': REGION,
        'zoom': 9,
        'date_min': dates[0],
        'date_max': dates[-1],
        'unplaced': unplaced,
        'translate': filter_translations(lang),
    }
    banner = (f'<div id="private-banner">{labels["private"]}</div>'
              if private else '')

    for token, value in (
            ('__TITLE__', labels['title'] + (' (private)' if private else '')),
            ('__SEARCH_PLACEHOLDER__', labels['search']),
            ('__FILTERS__', labels['filters']),
            ('__RESET__', labels['reset']),
            ('__RESET_HINT__', labels['reset_hint']),
            # The switch to the other language: the same page, the other
            # file. Its label is the other language's own name, short.
            ('__OTHER_LANG_FILE__', BASENAME + ('_private' if private else '')
             + ('' if lang == 'en' else '_en') + '.html'),
            ('__OTHER_LANG__', 'עב' if lang == 'en' else 'En'),
            ('__LEGEND__', labels['legend']),
            ('__HELP_URL__', HELP_URL),
            ('__HELP_TITLE__', labels['help']),
            ('__DIR__', 'rtl' if lang == 'he' else 'ltr'),
            ('__BY_EVENT_DATE__', labels['by_event_date']),
            ('__BY_DEATH_DATE__', labels['by_death_date']),
            ('__BANNER__', banner),
            # The AI button, docs/ai_chat.js in misc. Public maps only.
            ('__AI__', '' if private else
             '    <script src="ai_chat.js" defer></script>\n'),
            ('__CONFIG__', json.dumps(config, ensure_ascii=False)),
            ('__PEOPLE__', json.dumps(records, ensure_ascii=False)),
            ('__CIRCLES__', json.dumps(circles, ensure_ascii=False)),
            ('__POLYGONS__', json.dumps(polygons, ensure_ascii=False)),
            ('__LOCALITIES__', json.dumps(localities, ensure_ascii=False)),
            ('__NEIGHBOURHOODS__', json.dumps(neighbourhoods, ensure_ascii=False)),
            ('__CAMPS__', json.dumps(camps_payload(), ensure_ascii=False)),
            ('__PLACES__', json.dumps(places_payload(), ensure_ascii=False)),
            ('__COMMENT__', f'{version()}, {len(records)} people, built by '
                            f'code/iron_swords_map.py')):
        html = html.replace(token, value)
    return html


def version():
    """What to call this build: the newest map-v tag, or the commit alone.

    `git describe` answers `map-v1.0.0` on the tagged commit, `map-v1.0.0-3-gabc1234`
    three commits later, and the bare hash while there is no tag at all. A
    `-dirty` on the end means the build came from a tree with uncommitted edits,
    which is the one thing worth knowing about a page that has been published.
    """
    try:
        described = subprocess.run(
            ['git', 'describe', '--tags', '--match', 'map-v*', '--always',
             '--dirty'],
            cwd=ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return 'unknown version'
    if described.returncode:
        return 'unknown version'
    return described.stdout.strip() or 'unknown version'


USAGE = f"""\
usage: python code/iron_swords_map.py [-v | --verbose] [--cache FILE]

Builds the iron_swords_locations map, public and private, into $WEBSITE
({WEBSITE}). Reads data/oct7database.csv from github and the coordinates
from the google sheet; the build stops if the local csv was never pushed.

  -v, --verbose   print every build note: what could not be placed, missing
                  English, the exact-inside-a-ring list, file sizes. Without
                  it only the too-general places and their counts are printed,
                  plus one line counting the notes held back.
  --cache FILE    reuse a saved sheet download instead of calling the
                  deployment; the csv is then read from the working copy,
                  pushed or not.
  -h, --help      this text.

Data files the build reads, all under data/:
  oct7database.csv     the people (from github)
  coord_circle.csv     centres for places with no coordinate of their own
  coord_area.geojson   rings over areas whose addresses are hidden
  coord_exact.tsv      people shown exact inside a hidden ring
  coord_locality.geojson, coord_neighbourhood.csv, coord_place.csv,
  coord_camp.geojson   backdrop

See iron_swords_map_update.md for what to do about each note it prints."""

OPTIONS = {'-v', '--verbose', '--cache', '-h', '--help'}


def main():
    """Quiet by default: the build prints the too-general list and one line
    counting whatever else it had to say. --verbose prints all of it. An error
    prints the notes gathered up to it first, so nothing is lost to the
    silence."""
    if '-h' in sys.argv or '--help' in sys.argv:
        print(USAGE)
        return
    unknown = [a for a in sys.argv[1:] if a.startswith('-') and a not in OPTIONS]
    if unknown:
        sys.exit(f'unknown option {" ".join(unknown)}\n\n{USAGE}')
    verbose = '--verbose' in sys.argv or '-v' in sys.argv
    notes = io.StringIO()
    try:
        with nullcontext() if verbose else redirect_stdout(notes):
            cases = run()
    except BaseException:
        sys.stdout.write(notes.getvalue())
        raise
    report_general(cases)
    hidden = len(notes.getvalue().strip().splitlines())
    if hidden:
        print(f'\n{hidden} more lines of build notes -- run with --verbose to '
              f'read them')


def run():
    """The build itself. Returns the placement cases for the summary."""
    cache = None
    if '--cache' in sys.argv:
        cache = sys.argv[sys.argv.index('--cache') + 1]
        cache = cache if os.path.exists(cache) else None

    people = load_people(cache)
    approximate(people)
    circles, cases = place_people(people)
    report(cases)
    translation_gaps(people)

    areas = load_polygons()
    localities = localities_payload()
    neighbourhoods = neighbourhoods_payload()
    unplaced = sum(len(e['pids']) for kind in ('region', 'missing')
                   for e in cases[kind].values())

    geometry = load_circles(people)
    exact = load_exact(people)
    english = place_english(people)
    for private in (False, True):
        records, polygons, hidden, unplaced_deaths, nowhere, idle = build(
            people, private, areas, geometry, exact)
        payload = circles_payload(circles, records, english)
        for lang in ('he', 'en'):
            name = BASENAME + ('_private' if private else '') + \
                ('_en' if lang == 'en' else '') + '.html'
            path = os.path.join(WEBSITE, name)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(render(records, payload, polygons, localities,
                               neighbourhoods, lang, private, unplaced))
            print(f'{path}  {os.path.getsize(path) / 1e6:.1f} MB')

        kind = 'private' if private else 'public'
        centre = map_center(records, payload, polygons)
        print(f'  {kind}: {len(records) - len(nowhere)} people drawn, '
              f'{len(nowhere)} carried without a location for the front view, '
              f'{len(polygons)} rings, {len(payload)} circles, '
              f'centre {centre[0]}, {centre[1]}')
        if hidden:
            places = Counter(name for _, name in hidden)
            print(f'  {len(hidden)} people are in an area with no ring and no '
                  f'publication, so the public map cannot show them at all:')
            for name, n in places.most_common():
                print(f'      {n:>4}  {name}')
        if idle and not private:
            print(f'  {len(idle)} in coord_exact.tsv stand in no hidden ring, '
                  f'so their row does nothing: pid '
                  f'{" ".join(str(p) for p in idle)}')
        if unplaced_deaths and not private:
            total = sum(len(v) for v in unplaced_deaths.values())
            print(f'  {total} people died somewhere with no circle to put '
                  f'them on:')
            for (place, kind), pids in sorted(unplaced_deaths.items(),
                                              key=lambda kv: -len(kv[1])):
                print(f'      {len(pids):>4}  {place}  ({kind})  '
                      f'pid {", ".join(str(p) for p in pids)}')
    return cases


if __name__ == '__main__':
    main()
