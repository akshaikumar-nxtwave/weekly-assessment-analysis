#!/usr/bin/env python3
"""Builds Weekly_Assessment_Analysis_Weeks1-6.html from the CSV exports in this folder.

Cut-offs are read from the two design CSVs for each week, so a week with a
different cut-off is handled without code changes. Styles come from report_styles.css.
Run:  python3 build_assessment_report.py
"""
import collections
import csv
import glob
import html
import os
import re
import statistics as st

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'Weekly_Assessment_Analysis_Weeks1-6.html')
STYLE = open(os.path.join(ROOT, 'report_styles.css'), encoding='utf-8').read()

WEEKS = range(1, 7)
TRACKS = ('DSA', 'FE')
LABEL = {'DSA': 'DSA', 'FE': 'Frontend'}
DESIGN = {
    'DSA': 'Academy Bootcamp + Pace Weekly Assessment Design - DSA - Design.csv',
    'FE': 'Academy Bootcamp + Pace Weekly Assessment Design - Frontend - Design.csv',
}
MAIN = {
    'DSA': 'Competency Offline scores - DSA master.csv',
    'FE': 'Competency Offline scores - Frontend master.csv',
}
MAIN_QUAL_COL = {'DSA': 'Qualified status', 'FE': 'Qualified Status'}


def P(name):
    return os.path.join(ROOT, name)


def esc(x):
    return html.escape(str(x), quote=True)


def to_f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fmt(x):
    return '%g' % x


def pct(a, b):
    return round(100 * a / b) if b else 0


def week_files():
    out = {}
    for f in glob.glob(P('Results Sheet*.csv')):
        name = os.path.basename(f)
        track = 'DSA' if 'Programming' in name else 'FE' if 'Frontend' in name else None
        m = re.search(r'Week-?\s?(\d+)', name)
        if track and m:
            out[(track, int(m.group(1)))] = f
    return out


def read_design(track):
    rows = list(csv.reader(open(P(DESIGN[track]), encoding='utf-8', errors='replace')))
    out = {}
    for r in rows[1:]:
        if len(r) < 9:
            continue
        m = re.match(r'\s*Week (\d+)\s*$', r[1])
        if not m:
            continue
        w = int(m.group(1))
        if w in out:
            continue
        topics = re.sub(r'^\s*(DSA|Frontend):\s*', '', ' '.join(r[3].split()))
        topics = [t.strip() for t in topics.split(',') if t.strip()]
        marks, pcts = {}, {}
        for line in r[7].splitlines():
            if '-' in line:
                k, v = line.rsplit('-', 1)
                if to_f(v) is not None:
                    marks[k.strip()] = to_f(v)
        for line in r[8].splitlines():
            if '-' in line:
                k, v = line.rsplit('-', 1)
                if to_f(v.replace('%', '')) is not None:
                    pcts[k.strip()] = to_f(v.replace('%', ''))
        out[w] = dict(date=r[0].strip(), topics=topics, marks=marks, pcts=pcts)
    return out


def risk_reasons(r):
    def v(k):
        return to_f(r.get(k)) or 0
    out = []
    if v('candidate_face_not_detected_count') >= 3:
        out.append('face not detected ×%d' % v('candidate_face_not_detected_count'))
    if v('multiple_faces_detected_count') >= 1:
        out.append('multiple faces ×%d' % v('multiple_faces_detected_count'))
    if v('candidate_moved_out_of_window_count') >= 2:
        out.append('left window ×%d' % v('candidate_moved_out_of_window_count'))
    if v('audio_violation_count') >= 5:
        out.append('audio ×%d' % v('audio_violation_count'))
    if r.get('is_fullscreen_violated') == 'TRUE':
        out.append('fullscreen violated')
    if r.get('is_dual_monitor_detected') == 'TRUE':
        out.append('dual monitor')
    return out


def analyse(track, w, FILES, DES):
    rows = list(csv.DictReader(open(FILES[(track, w)], newline='', encoding='utf-8', errors='replace')))
    hdr = list(rows[0].keys())
    att = [r for r in rows if r['attempt_status'].strip() == 'ATTEMPTED']
    d = DES[track][w]

    def maxof(col):
        vals = collections.Counter(to_f(r.get(col)) for r in att if to_f(r.get(col)) is not None)
        return vals.most_common(1)[0][0] if vals else None

    mcq_col = next(h for h in hdr if h.endswith('MCQs user score'))
    mcq_max = maxof(mcq_col.replace('user score', 'max score'))
    mcq_cut = d['marks']['MCQs']
    coding_col = next((h for h in hdr if h.endswith('Coding user score')), None)
    coding = None
    if coding_col:
        cmax = maxof(coding_col.replace('user score', 'max score'))
        if track == 'DSA':
            coding = dict(label='Coding', cut=d['pcts']['Coding'] / 100 * cmax, max=cmax, col=coding_col)
        else:
            key = next(k for k in d['marks'] if k != 'MCQs')
            coding = dict(label=key, cut=d['marks'][key], max=cmax, col=coding_col)

    rec = dict(track=track, w=w, n=len(att), date=d['date'], topics=d['topics'],
               mcq_cut=mcq_cut, mcq_max=mcq_max, coding=coding)
    mcq_scores, cod_scores = [], []
    pass_m = pass_c = both = full = quit_ = zero = 0
    emails_att, emails_cl, ids_att = set(), set(), set()
    flagged = []
    for r in att:
        m = to_f(r.get(mcq_col))
        pm = m is not None and m >= mcq_cut
        if m is not None:
            mcq_scores.append(m)
        pc = True
        if coding:
            c = to_f(r.get(coding['col']))
            pc = c is not None and c >= coding['cut']
            if c is not None:
                cod_scores.append(c)
                if coding['max'] and c == coding['max']:
                    full += 1
                if c == 0:
                    zero += 1
            if track == 'DSA' and r.get('Coding end reason') == 'ENDED_BY_USER_USING_QUIT_BUTTON':
                quit_ += 1
        pass_m += pm
        if coding:
            pass_c += pc
        cleared = pm and pc
        both += cleared
        e = r['email'].strip().lower()
        emails_att.add(e)
        if cleared:
            emails_cl.add(e)
        ids_att.add(r['candidate_id'].strip())
        reasons = risk_reasons(r)
        if reasons:
            flagged.append(dict(name=r['name'].strip(), flags=len(reasons),
                                reasons='; '.join(reasons),
                                link=r.get('candidate_report_link', '').strip()))
    flagged.sort(key=lambda x: -x['flags'])
    rec.update(pass_m=pass_m, pass_c=pass_c, both=both, full=full, quit=quit_, zero=zero,
               mcq_avg=round(st.mean(mcq_scores), 2) if mcq_scores else None,
               cod_avg=round(st.mean(cod_scores), 2) if cod_scores else None,
               f1=sum(1 for x in flagged if x['flags'] == 1),
               f2=sum(1 for x in flagged if x['flags'] >= 2),
               flagged=flagged, emails_att=emails_att, emails_cl=emails_cl, ids_att=ids_att)
    return rec


def cutoff_text(rec):
    s = f"MCQ ≥ {fmt(rec['mcq_cut'])}/{fmt(rec['mcq_max'])}"
    if rec['coding']:
        c = rec['coding']
        return f"{s} · {c['label']} ≥ {fmt(c['cut'])}/{fmt(c['max'])} ({pct(c['cut'], c['max'])}%)"
    return f"{s} ({pct(rec['mcq_cut'], rec['mcq_max'])}%)"


def flag_list(rec, mode):
    items = [x for x in rec['flagged'] if (x['flags'] == 1 if mode == 1 else x['flags'] >= 2)]
    if not items:
        return 'None'
    lis = ''.join(f'<li>{esc(x["name"])} · <a href="{esc(x["link"])}" target="_blank" rel="noopener">Open report</a></li>'
                  for x in items)
    plural = '' if len(items) == 1 else 's'
    return f'<details><summary>{len(items)} candidate{plural}</summary><ul class="plain">{lis}</ul></details>'


def bar(p, caution=False):
    cls = ' caution' if caution else ''
    return f'<div class="cell-bar"><div class="bar{cls}"><span style="width:{p}%"></span></div><span class="pct">{p}%</span></div>'


EXTRA_NOTES = {
    ('FE', 5): 'Fullscreen violations drive most of this week\'s flags (14 of 41 candidates, against 3 of 130 in Week 1). '
               'That jump may reflect a change in the proctoring setup, so check it before acting on these flags.',
}


def week_block(rec):
    t, w, n = rec['track'], rec['w'], rec['n']
    c = rec['coding']
    if c:
        stats = f'''<div class="stats">
  <div class="stat"><div class="v">{n}</div><div class="k">Attempted</div></div>
  <div class="stat"><div class="v">{pct(rec['pass_m'], n)}%</div><div class="k">Cleared MCQ cut-off</div></div>
  <div class="stat"><div class="v">{pct(rec['pass_c'], n)}%</div><div class="k">Cleared {esc(c['label'])} cut-off</div></div>
  <div class="stat"><div class="v">{pct(rec['both'], n)}%</div><div class="k">Cleared both</div></div>
</div>'''
    else:
        stats = f'''<div class="stats">
  <div class="stat"><div class="v">{n}</div><div class="k">Attempted</div></div>
  <div class="stat"><div class="v">{pct(rec['pass_m'], n)}%</div><div class="k">Cleared MCQ cut-off</div></div>
  <div class="stat"><div class="v">{rec['mcq_avg']}</div><div class="k">Average score out of {fmt(rec['mcq_max'])}</div></div>
</div>'''
    rows = [f'<tr><td>MCQ average</td><td class="num">{rec["mcq_avg"]} / {fmt(rec["mcq_max"])}</td>'
            f'<td>{rec["pass_m"]} of {n} at or above cut-off</td></tr>']
    if c:
        rows.append(f'<tr><td>{esc(c["label"])} average</td><td class="num">{rec["cod_avg"]} / {fmt(c["max"])}</td>'
                    f'<td>{rec["pass_c"]} of {n} at or above cut-off</td></tr>')
        rows.append(f'<tr><td>Full {esc(c["label"])} marks</td><td class="num">{rec["full"]}</td>'
                    f'<td>Scored {fmt(c["max"])} of {fmt(c["max"])}</td></tr>')
    if t == 'DSA':
        rows.append(f'<tr><td>Quit the coding round</td><td class="num">{rec["quit"]}</td><td>Ended with the Quit button</td></tr>')
        rows.append(f'<tr><td>Zero on coding</td><td class="num">{rec["zero"]}</td><td>Scored 0</td></tr>')
    rows.append(f'<tr><td>Integrity flag (1)</td><td class="num">{rec["f1"]}</td><td>{flag_list(rec, 1)}</td></tr>')
    rows.append(f'<tr><td>Integrity flags (2+)</td><td class="num">{rec["f2"]}</td><td>{flag_list(rec, 2)}</td></tr>')
    table = ('<div class="table-wrap"><table>\n<thead><tr><th>Measure</th><th class="num">Value</th><th>Detail</th></tr></thead>\n<tbody>\n'
             + '\n'.join(rows) + '\n</tbody></table></div>')

    if c:
        note = (f"{pct(rec['both'], n)}% cleared both sections. "
                + (f"{rec['quit']} quit the coding round and {rec['zero']} scored zero. " if t == 'DSA' else ''))
    else:
        note = f"{pct(rec['pass_m'], n)}% cleared the MCQ cut-off. Average score {rec['mcq_avg']} of {fmt(rec['mcq_max'])}. "
    if n < 30:
        note += f"Small sample ({n} attempts); read as indicative only. "
    note += EXTRA_NOTES.get((t, w), '')
    topics = ''.join(f'<li>{esc(x)}</li>' for x in rec['topics'])
    return f'''<section id="{t.lower()}-w{w}">
<h2>{LABEL[t]} · Week {w} · {esc(rec['date'])}</h2>
<p class="cutoff"><span class="muted">Cut-off used:</span> <strong>{esc(cutoff_text(rec))}</strong></p>
<h3>Topics</h3>
<ul class="plain topics">{topics}</ul>
{stats}
{table}
<div class="note"><p>{esc(note)}</p></div>
</section>'''


def unique_table(title, recs_for, keys):
    rows = ''
    tot_att, tot_cl = set(), set()
    for w in WEEKS:
        a, c = recs_for(w)
        tot_att |= a
        tot_cl |= c
        rows += f'<tr><td>Week {w}</td><td class="num">{len(a)}</td><td class="num">{len(c)}</td></tr>'
    rows += (f'<tr><td><strong>Overall</strong></td><td class="num"><strong>{len(tot_att)}</strong></td>'
             f'<td class="num"><strong>{len(tot_cl)}</strong></td></tr>')
    return (f'<h3>{title}</h3>\n<div class="table-wrap"><table>\n<thead><tr><th>Week</th>'
            f'<th class="num">Unique students attempted</th><th class="num">Unique students cleared</th></tr></thead>\n'
            f'<tbody>{rows}</tbody></table></div>')


def main_to_weekly(recs, main_ids):
    """Main-exam students' view: how many attempted weekly assessments, by qualification and week."""
    def group_rows(t, label_filter):
        M = {i: q for i, q in main_ids[t].items() if label_filter(q)}
        total = len(M)
        ids_w = {w: recs[(t, w)]['ids_att'] & set(M) for w in WEEKS}
        any_ = set().union(*ids_w.values())
        all6 = set.intersection(*ids_w.values()) if ids_w else set()
        other = 'FE' if t == 'DSA' else 'DSA'
        other_any = set().union(*[recs[(other, w)]['ids_att'] for w in WEEKS]) & set(M)
        return total, len(any_), len(all6), len(other_any)

    def track_section(t):
        other = 'FE' if t == 'DSA' else 'DSA'
        groups = [('Not qualified in main exam', lambda q: q != 'Qualified')]
        rows = ''
        for name, f in groups:
            total, any_, all6, oth = group_rows(t, f)
            rows += (f'<tr><td>{name}</td><td class="num">{total}</td>'
                     f'<td class="num">{any_} ({pct(any_, total)}%)</td>'
                     f'<td class="num">{all6}</td>'
                     f'<td class="num">{oth} ({pct(oth, total)}%)</td></tr>')
        nq_ids = {i for i, q in main_ids[t].items() if q != 'Qualified'}
        wk = ''
        for w in WEEKS:
            att = recs[(t, w)]['ids_att'] & nq_ids
            wk += (f'<tr><td>Week {w}</td><td class="num">{len(att)}</td>'
                   f'<td class="num">{pct(len(att), len(nq_ids))}%</td></tr>')
        return f'''<h3>{LABEL[t]} main exam: not-qualified students ({sum(1 for q in main_ids[t].values() if q != 'Qualified')})</h3>
<div class="table-wrap"><table>
<thead><tr><th>Group</th><th class="num">Unique students</th><th class="num">Attempted {LABEL[t]} weekly (any week)</th><th class="num">Attempted all six weeks</th><th class="num">Attempted {LABEL[other]} weekly (any week)</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h3>{LABEL[t]} not-qualified students attempting each weekly assessment</h3>
<div class="table-wrap"><table>
<thead><tr><th>Week</th><th class="num">Unique not-qualified students attempting</th><th class="num">% of not-qualified students</th></tr></thead>
<tbody>{wk}</tbody></table></div>'''

    nq_all = {(t, i) for t in TRACKS for i, q in main_ids[t].items() if q != 'Qualified'}
    nq_unique = {i for _, i in nq_all}
    attempted_nq = {i for i in nq_unique
                    if any(i in recs[(t, w)]['ids_att'] for t in TRACKS for w in WEEKS)}
    return f'''<section id="main-to-weekly">
<h2>Main assessment to weekly assessment</h2>
<p class="muted">Only students who were not qualified in the main exam. Students are matched by ID, and each student is counted once.</p>
<div class="stats">
  <div class="stat"><div class="v">{len(attempted_nq)}</div><div class="k">Unique not-qualified students who attempted any weekly assessment</div></div>
  <div class="stat"><div class="v">{pct(len(attempted_nq), len(nq_unique))}%</div><div class="k">of {len(nq_unique)} unique not-qualified students</div></div>
</div>
{track_section('DSA')}
{track_section('FE')}
</section>'''


def main(FILES, DES):
    recs = {(t, w): analyse(t, w, FILES, DES) for t in TRACKS for w in WEEKS}

    # Cut-offs overview
    cut_rows = ''.join(
        f"<tr><td>{LABEL[t]}</td><td>Week {w}</td><td>{esc(recs[(t, w)]['date'])}</td>"
        f"<td>{esc(cutoff_text(recs[(t, w)]))}</td><td>{esc(', '.join(recs[(t, w)]['topics']))}</td></tr>"
        for t in TRACKS for w in WEEKS)

    # Unique students
    def fe_sets(w):
        r = recs[('FE', w)]
        return r['emails_att'], r['emails_cl']

    def dsa_sets(w):
        r = recs[('DSA', w)]
        return r['emails_att'], r['emails_cl']

    def both_sets(w):
        a = recs[('DSA', w)]['emails_att'] | recs[('FE', w)]['emails_att']
        c = recs[('DSA', w)]['emails_cl'] | recs[('FE', w)]['emails_cl']
        return a, c
    unique = f'''<section id="unique">
<h2>Unique students</h2>
<p class="muted">Students are counted by email. "Cleared" means cleared that week's cut-off. In the overall row, a student who cleared in any week counts once.</p>
{unique_table("Overall Frontend", fe_sets, None)}
{unique_table("Overall DSA", dsa_sets, None)}
{unique_table("Overall, both tracks combined", both_sets, None)}
</section>'''

    # Main exam vs weekly
    main_ids = {}
    for t in TRACKS:
        rows = list(csv.DictReader(open(P(MAIN[t]), newline='', encoding='utf-8', errors='replace')))
        main_ids[t] = {r['user_id'].strip(): r.get(MAIN_QUAL_COL[t], '').strip() for r in rows}
    mrows = {t: list(csv.DictReader(open(P(MAIN[t]), newline='', encoding='utf-8', errors='replace'))) for t in TRACKS}
    dsa_main_n = len(main_ids['DSA'])
    fe_main_n = len(main_ids['FE'])
    dsa_q = sum(1 for v in main_ids['DSA'].values() if v == 'Qualified')
    fe_q = sum(1 for v in main_ids['FE'].values() if v == 'Qualified')
    all_main = set(main_ids['DSA']) | set(main_ids['FE'])
    took_both = len(set(main_ids['DSA']) & set(main_ids['FE']))

    def track_overlap(t):
        weekly = set().union(*[recs[(t, w)]['ids_att'] for w in WEEKS])
        inm = weekly & set(main_ids[t])
        q = sum(1 for i in inm if main_ids[t][i] == 'Qualified')
        return dict(weekly=len(weekly), inm=len(inm), only=len(weekly - set(main_ids[t])), q=q, nq=len(inm) - q)
    ov = {t: track_overlap(t) for t in TRACKS}
    comb_weekly = set().union(*[recs[(t, w)]['ids_att'] for t in TRACKS for w in WEEKS])
    comb_inm = comb_weekly & all_main
    week_rows = ''.join(
        f"<tr><td>Week {w}</td><td class=\"num\">{recs[('DSA', w)]['n']}</td>"
        f"<td class=\"num\">{len(recs[('DSA', w)]['ids_att'] & set(main_ids['DSA']))}</td>"
        f"<td class=\"num\">{recs[('FE', w)]['n']}</td>"
        f"<td class=\"num\">{len(recs[('FE', w)]['ids_att'] & set(main_ids['FE']))}</td></tr>"
        for w in WEEKS)
    main_sec = main_to_weekly(recs, main_ids)

    # Attendance
    att_rows = ''
    for t in TRACKS:
        counts = ''.join(f'<td class="num">{recs[(t, w)]["n"]}</td>' for w in WEEKS)
        every = set.intersection(*[recs[(t, w)]['emails_att'] for w in WEEKS])
        att_rows += f'<tr><td>{LABEL[t]}</td>{counts}<td class="num">{len(every)}</td></tr>'
    attendance = f'''<section id="attendance">
<h2>Attendance</h2>
<div class="table-wrap"><table>
<thead><tr><th>Track</th><th class="num">W1</th><th class="num">W2</th><th class="num">W3</th><th class="num">W4</th><th class="num">W5</th><th class="num">W6</th><th class="num">Attempted all six weeks</th></tr></thead>
<tbody>{att_rows}</tbody></table></div>
<p class="muted">Counts are attempted candidates per week. "All six weeks" counts students who attempted every week in that track.</p>
</section>'''

    # Integrity drop-downs
    integ_items = ''
    for t in TRACKS:
        for w in WEEKS:
            r = recs[(t, w)]
            rows = ''.join(
                f'<tr><td>{esc(x["name"])}</td><td class="num">{x["flags"]}</td><td>{esc(x["reasons"])}</td>'
                f'<td><a href="{esc(x["link"])}" target="_blank" rel="noopener">Open report</a></td></tr>'
                for x in r['flagged'])
            integ_items += f'''<details>
<summary>{LABEL[t]} · Week {w} · {esc(r['date'])} · {len(r['flagged'])} flagged candidates</summary>
<div class="table-wrap"><table>
<thead><tr><th>Candidate</th><th class="num">Flags</th><th>What triggered</th><th>Report</th></tr></thead>
<tbody>{rows}</tbody></table></div>
</details>
'''
    integrity = f'''<section id="integrity">
<h2>Integrity</h2>
<p class="muted">A flag is raised for any one of: face not detected 3 or more times, multiple faces at least once, left the window 2 or more times, audio violations 5 or more, fullscreen violated, or dual monitor. Each candidate is counted once per week, with the number of flags they triggered.</p>
<div class="dropdowns">
{integ_items}</div>
</section>'''

    # Blocks
    blocks = {t: ''.join(week_block(recs[(t, w)]) for w in WEEKS) for t in TRACKS}
    toc = ''.join(f'<a href="{t.lower()}-w{w}">{LABEL[t]} W{w}</a>' for t in TRACKS for w in WEEKS)
    cut_table = ('<h2 class="track-title" style="margin-top:8px">Cut-offs by week</h2>\n'
                 '<div class="table-wrap"><table>\n<thead><tr><th>Track</th><th>Week</th><th>Date</th>'
                 '<th>Cut-off</th><th>Topics</th></tr></thead>\n<tbody>\n' + cut_rows + '\n</tbody></table></div>')

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>Weekly Assessment Analysis</title>
<style>{STYLE}</style>
</head>
<body>
<div class="wrap">
<header>
  <p class="eyebrow">Assessment review · Weeks 1–6</p>
  <h1>Weekly Assessment Analysis</h1>
  <p class="lede">Results for each week, reported separately. Each week uses the cut-off set in its design file. DSA and Frontend are both shown.</p>
  <nav class="toc" aria-label="Jump to week">{toc}</nav>
</header>

{cut_table}

{unique}

<h2 class="track-title">DSA</h2>
{blocks['DSA']}
<h2 class="track-title">Frontend</h2>
{blocks['FE']}

{integrity}

{main_sec}

{attendance}
</div>
</body>
</html>
'''
    open(OUT, 'w', encoding='utf-8').write(page)
    print('wrote', OUT, len(page), 'bytes')
    for t in TRACKS:
        for w in WEEKS:
            r = recs[(t, w)]
            print(f"{t} W{w}: n={r['n']} mcq_pass={r['pass_m']} cod_pass={r['pass_c'] if r['coding'] else '-'} both={r['both']} flag1={r['f1']} flag2={r['f2']} cut={cutoff_text(r)}")


if __name__ == '__main__':
    FILES = week_files()
    DES = {t: read_design(t) for t in TRACKS}
    main(FILES, DES)
