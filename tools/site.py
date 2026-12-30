#!/usr/bin/env python3
"""Transport Deep Dive web page helper (replaces the PDF flow).
  site.py page CONTENT.html SUMMARY.txt YYYY-MM-DD  -> writes d/YYYY-MM-DD-<token>.html, prints JSON {url, path, articles, ids, warnings}
  site.py publish YYYY-MM-DD [keep_days]            -> deletes d/*.html and old PDFs older than keep_days (default 7), rebuilds index.html, commits, pushes
Run from the repo root. CONTENT.html = the <article data-item="C.N"> blocks (same markup as tools/example_content.html).
SUMMARY.txt = 3-5 plain-text sentences for the Executive Summary at the top of the page."""
import sys, os, re, json, glob, html, secrets, datetime, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://jiatthasit.github.io/transport-deep-dive'
CATS = {1: ('เชื้อเพลิงและพลังงาน', 'fuel', '#2563EB', '#E8EFFE'), 2: ('ภูมิอากาศและเส้นทางขนส่ง', 'road', '#B91C1C', '#F8E9E9'),
        3: ('เศรษฐกิจ', 'eco', '#0F766E', '#E3F0EE'), 4: ('ธุรกิจขนส่งและโลจิสติกส์', 'logi', '#7C3AED', '#EFE8FD'),
        5: ('เทคโนโลยีและ AI', 'ai', '#0EA5E9', '#E3F4FC'), 6: ('Carbon Emission', 'carbon', '#15803D', '#E6F2E9')}
MONTHS = ['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม']
def thai_date(s):
    y, m, d = map(int, s.split('-')); return f'{d} {MONTHS[m-1]} {y+543}'
strip = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()

def page(content_path, summary_path, date):
    content = open(content_path, encoding='utf8').read()
    arts = re.findall(r'<article data-item="(\d+)\.(\d+)">(.*?)</article>', content, re.S)
    if not arts: print('no <article data-item="C.N"> found'); sys.exit(1)
    css = open(f'{ROOT}/tools/web.css', encoding='utf8').read()
    warn = []; out = ''; exe = ''; first = {}; ids = []
    for c, n, body in arts:
        c = int(c); name, icon, col, tint = CATS.get(c, CATS[1]); iid = f'i{c}-{n}'; ids.append(iid)
        first.setdefault(c, iid)
        m = re.search(r'<h2>(.*?)</h2>', body, re.S)
        title = strip(m.group(1)) if m else f'{c}.{n}'
        if not m: warn.append(f'{c}.{n}: no <h2>')
        else: body = body.replace(m.group(0), f'<div class="hd"><img src="../icons/{icon}.png" alt=""><h2>{m.group(1)}</h2></div>', 1)
        if 'class="act"' not in body: warn.append(f'{c}.{n}: no div.act')
        if 'class="foot"' not in body or '<a href' not in body: warn.append(f'{c}.{n}: no sources with links')
        li = re.search(r'class="act".*?<li>(.*?)</li>', body, re.S)
        act = strip(li.group(1)) if li else ''
        out += f'<article id="{iid}" data-item="{c}.{n}" style="--c:{col};--t:{tint}">{body}</article>\n'
        exe += f'<tr><td class="ic"><img src="../icons/{icon}.png" alt="">#{c}.{n}</td><td><a href="#{iid}">{html.escape(title, quote=False)}</a></td><td>{html.escape(act, quote=False)}</td></tr>'
    nav = ''.join(f'<a href="#{first[c]}" style="border-color:{CATS[c][2]};color:{CATS[c][2]}">{CATS[c][0]}</a>' for c in sorted(first) if c in CATS)
    summary = html.escape(open(summary_path, encoding='utf8').read().strip(), quote=False)
    doc = (f'<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>Transport Deep Dive {thai_date(date)}</title><style>{css}</style></head><body><div class="wrap" id="top">'
           f'<header><h1>Transport Deep Dive</h1><p>ประจำวันที่ {thai_date(date)} · TMS Transport Management Division</p></header><nav class="x">{nav}</nav>'
           f'<section class="ex"><h2>สรุปผู้บริหาร (Executive Summary)</h2><p>{summary}</p><table><tr><th>เรื่อง</th><th>หัวข้อ</th><th>ข้อแนะนำเร่งด่วน</th></tr>{exe}</table></section>\n{out}</div></body></html>')
    os.makedirs(f'{ROOT}/d', exist_ok=True)
    for old in glob.glob(f'{ROOT}/d/{date}-*.html'): os.remove(old)
    fn = f'{date}-{secrets.token_hex(4)}.html'
    open(f'{ROOT}/d/{fn}', 'w', encoding='utf8').write(doc)
    print(json.dumps({'url': f'{BASE}/d/{fn}', 'path': f'd/{fn}', 'articles': len(arts), 'ids': ids, 'size_kb': len(doc)//1024, 'warnings': warn}, ensure_ascii=False))

def publish(date, keep=7):
    today = datetime.date.fromisoformat(date)
    for f in glob.glob(f'{ROOT}/d/*.html') + glob.glob(f'{ROOT}/TransportDeepDive_*.pdf'):
        m = re.search(r'(\d{4}-\d{2}-\d{2})', os.path.basename(f))
        if m and (today - datetime.date.fromisoformat(m.group(1))).days > keep:
            subprocess.run(['git', 'rm', '-q', '-f', f], cwd=ROOT, check=True); print('removed', os.path.basename(f))
    pdfs = sorted((os.path.basename(f) for f in glob.glob(f'{ROOT}/TransportDeepDive_*.pdf')), reverse=True)
    li = ''.join(f'<li><a href="{f}">{f[len("TransportDeepDive_"):-4]}</a></li>' for f in pdfs)
    open(f'{ROOT}/index.html', 'w', encoding='utf8').write(
        '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Transport Deep Dive</title><body style="font-family:Tahoma,sans-serif;max-width:560px;margin:24px auto;padding:0 16px"><h1>Transport Deep Dive</h1>'
        f'<p>บทวิเคราะห์รายวันเปิดจากลิงก์ในอีเมล Transport Briefing</p>' + (f'<p>รายงาน PDF เดิม (กำลังทยอยลบ)</p><ul>{li}</ul>' if li else '') + '</body>')
    run = lambda *a: subprocess.run(['git', '-c', 'user.name=Transport Deep Dive Bot', '-c', 'user.email=noreply@anthropic.com', *a], cwd=ROOT, capture_output=True, text=True)
    run('add', '-A')
    c = run('commit', '-m', f'Deep Dive {date}\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>'); print(c.stdout.strip() or c.stderr.strip())
    for attempt, w in enumerate([0, 30, 90, 180]):
        if w: print(f'push retry {attempt} after {w}s', flush=True); time.sleep(w)
        r = run('push', 'origin', 'HEAD:main')
        if r.returncode == 0: print('pushed'); return
        print('push error:', r.stderr.strip()[-300:], flush=True)
        if '403' not in r.stderr: run('pull', '--rebase', 'origin', 'main')
    print('PUSH FAILED', r.stderr); sys.exit(1)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['page'] and len(a) == 4: page(a[1], a[2], a[3])
    elif a[:1] == ['publish'] and len(a) >= 2: publish(a[1], int(a[2]) if len(a) > 2 else 7)
    else: print(__doc__); sys.exit(2)
