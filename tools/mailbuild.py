#!/usr/bin/env python3
"""Build the Transport Briefing email (newspaper front-page layout) from a JSON file.
  mailbuild.py BRIEFING.json OUT.html   -> writes OUT.html and prints JSON {htmlBody, attachments, visible_chars, html_chars, warnings}
BRIEFING.json (all text is PLAIN text; this script escapes it; never put HTML in it):
{ "date_th": "วันพุธที่ 30 ธันวาคม 2569", "send_time": "08:00 น.",
  "ticker": [ {"label":"⛽ ดีเซล B7","value":"38.64","unit":"บาท/ลิตร"}, ... up to 4 ],
  "lead":    {"cat":"road","tag":"🚧 เส้นทาง & อากาศ","urgent":true,"headline":"...","body":"...","action":"...","link":"i2-2"},
  "stories": [ {"cat":"fuel","tag":"⛽ เชื้อเพลิง","headline":"...","body":"...","action":"...","link":"i1-1"}, ... up to 6, filled left-to-right, two per row ],
  "unreadable": "NGV (ล่าสุด 20.00 บาท/กก. เมื่อ 26 ต.ค.) · ฟีดทางหลวง · TMD",   // sources that could not be opened today, may be ""
  "deep_url": "https://jiatthasit.github.io/transport-deep-dive/d/2026-12-30-ab12cd34.html",   // "" when the page is not available
  "note": ""    // optional one-line plain-text notice shown above the footer (for example when the deep page is not live yet)
}
cat is one of: road fuel ev eco logi ai carbon (ev reuses the fuel icon). link is the article anchor id "iC-N" of the deep page (item 1.1 -> i1-1)."""
import sys, json, re, html, hashlib, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = "font-family:Tahoma,sans-serif;"
COL = {'fuel':'#2563EB','ev':'#2563EB','road':'#B91C1C','eco':'#0F766E','logi':'#7C3AED','ai':'#0EA5E9','carbon':'#15803D'}
TINT = {'fuel':'#E8EFFE','ev':'#E8EFFE','road':'#F8E9E9','eco':'#E3F0EE','logi':'#EFE8FD','ai':'#E3F4FC','carbon':'#E6F2E9'}
ICON = {'fuel':'fuel','ev':'fuel','road':'road','eco':'eco','logi':'logi','ai':'ai','carbon':'carbon'}
e = lambda s: html.escape(str(s), quote=False)

def build(b):
    used = []   # icon names in order of first use -> cid index
    def img(cat, w):
        ic = ICON[cat]
        if ic not in used: used.append(ic)
        return f'<img src="cid:att{used.index(ic)}" width="{w}" height="{w}" alt="" style="display:block;border:0;width:{w}px;height:{w}px;">'
    deep = b.get('deep_url') or ''
    def link(item, c):
        if not deep or not item.get('link'): return ''
        return f'<div style="padding-top:7px;font-size:12.5px;"><a href="{e(deep)}#{e(item["link"])}" style="color:{c};font-weight:bold;text-decoration:none;">อ่านวิเคราะห์เชิงลึก →</a></div>'
    def action(item, c):
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:8px;"><tr><td style="{F}background:{TINT[item["cat"]]};border-left:3px solid {c};padding:7px 10px;font-size:12.5px;line-height:1.5;color:#111827;">'
                f'<b style="color:{c};">ข้อแนะนำ:</b> {e(item["action"])}</td></tr></table>')
    def story(s):
        c = COL[s['cat']]
        return (f'<div style="{F}"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td width="60" valign="top" style="padding-right:10px;">{img(s["cat"],56)}</td>'
                f'<td valign="top" style="{F}"><div style="font-size:11px;font-weight:bold;letter-spacing:1px;color:{c};padding-top:2px;">{e(s["tag"])}</div>'
                f'<div style="font-size:15px;font-weight:bold;color:#111827;line-height:1.35;padding-top:3px;">{e(s["headline"])}</div></td></tr></table>'
                f'<div style="font-size:13px;line-height:1.6;color:#374151;padding-top:7px;">{e(s["body"])}</div>{action(s,c)}{link(s,c)}</div>')
    def col(inner, left=False):
        bd = 'border-left:1px solid #CBD5E1;' if left else ''
        return f'<td width="50%" valign="top" style="{F}padding:14px 14px 14px {"16px" if left else "0"};{bd}">{inner}</td>'
    def tick(t, last):
        bd = '' if last else 'border-right:1px solid #CBD5E1;'
        return (f'<td align="center" style="{F}padding:8px 4px;{bd}"><div style="font-size:10.5px;color:#6B7280;">{e(t["label"])}</div>'
                f'<div style="font-size:18px;font-weight:bold;color:#16324F;">{e(t["value"])}</div><div style="font-size:10.5px;color:#6B7280;">{e(t.get("unit",""))}</div></td>')
    rule = '<tr><td style="padding:0 22px;"><div style="border-top:1px solid #CBD5E1;font-size:0;line-height:0;">&nbsp;</div></td></tr>'
    dbl = '<tr><td style="padding:0 22px;"><div style="border-top:3px double #16324F;font-size:0;line-height:0;">&nbsp;</div></td></tr>'
    L = b['lead']; lc = COL[L['cat']]
    urgent = ' · <span style="background:#F59E0B;color:#fff;padding:1px 6px;">ต้องทำวันนี้</span>' if L.get('urgent') else ''
    lead_txt = (f'<div style="font-size:11px;font-weight:bold;letter-spacing:1px;color:{lc};">{e(L["tag"])}{urgent}</div>'
                f'<div style="font-size:21px;font-weight:bold;color:#111827;line-height:1.3;padding:5px 0 7px;">{e(L["headline"])}</div>'
                f'<div style="font-size:13px;line-height:1.65;color:#374151;">{e(L["body"])}</div>{action(L,lc)}{link(L,lc)}')
    lead = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td valign="top" style="{F}padding-right:14px;">{lead_txt}</td>'
            f'<td valign="top" width="110" style="{F}">{img(L["cat"],110)}</td></tr></table>')
    ss = b['stories']; rows = ''
    for i in range(0, len(ss), 2):
        a = ss[i]; c2 = ss[i+1] if i+1 < len(ss) else None
        right = col(story(c2), True) if c2 else col('&nbsp;', True)
        rows += f'<tr><td style="padding:0 22px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{col(story(a))}{right}</tr></table></td></tr>' + rule
    tk = b.get('ticker', [])[:4]
    ticker = ''.join(tick(t, i == len(tk)-1) for i, t in enumerate(tk))
    unread = f'<b>เปิดแหล่งข้อมูลไม่ได้วันนี้:</b> {e(b["unreadable"])}' if b.get('unreadable') else ''
    btn = (f'<div style="padding-top:10px;"><a href="{e(deep)}" style="background:#16324F;color:#fff;text-decoration:none;font-size:13px;font-weight:bold;padding:9px 16px;display:inline-block;">📖 อ่านบทวิเคราะห์เชิงลึกทั้งฉบับ</a></div>'
           f'<div style="padding-top:6px;font-size:10.5px;color:#9CA3AF;">หากขึ้นหน้า "Redirect Notice" ของ Google ให้กดลิงก์ในหน้านั้นต่อ</div>') if deep else ''
    note = f'<div style="padding-top:6px;color:#B45309;">{e(b["note"])}</div>' if b.get('note') else ''
    doc = f'''<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"></head><body style="margin:0;background:#EEF1F5;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px 8px;"><table role="presentation" width="640" cellpadding="0" cellspacing="0" style="width:640px;background:#FFFFFF;{F}">
<tr><td style="{F}padding:10px 22px 0;border-top:6px solid #16324F;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td style="{F}font-size:11px;color:#374151;">ฉบับ{e(b["date_th"])}</td><td align="center" style="{F}font-size:11px;color:#374151;letter-spacing:2px;">DAILY BRIEFING</td><td align="right" style="{F}font-size:11px;color:#374151;">ส่งเวลา {e(b.get("send_time","08:00 น."))}</td></tr></table></td></tr>
<tr><td align="center" style="{F}padding:2px 22px 4px;"><div style="font-size:36px;font-weight:bold;color:#16324F;letter-spacing:2px;line-height:1.15;">TRANSPORT BRIEFING</div><div style="font-size:12.5px;color:#374151;">สรุปผู้บริหาร (Executive Summary) · ข่าวขนส่งและโลจิสติกส์ประจำวัน</div></td></tr>
{dbl}
<tr><td style="padding:0 22px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F3F6FA;"><tr>{ticker}</tr></table></td></tr>
<tr><td style="padding:14px 22px 14px;">{lead}</td></tr>
{dbl}
{rows}<tr><td style="{F}padding:10px 22px 16px;font-size:11.5px;color:#6B7280;line-height:1.5;">⚠️ = ข้อมูลอัพเดทล่าสุด ณ วันที่ระบุ{(" · "+unread) if unread else ""}{note}{btn}</td></tr>
</table></td></tr></table></body></html>'''
    return doc, used

def main():
    if len(sys.argv) != 3: print(__doc__); sys.exit(2)
    b = json.load(open(sys.argv[1], encoding='utf8'))
    warn = []
    for k in ('date_th', 'lead', 'stories'):
        if k not in b: print('missing field', k); sys.exit(1)
    for s in [b['lead']] + b['stories']:
        for k in ('cat', 'tag', 'headline', 'body', 'action'):
            if not s.get(k): print('story missing', k, s.get('headline')); sys.exit(1)
        if s['cat'] not in COL: print('bad cat', s['cat']); sys.exit(1)
        if re.search(r'<[a-z/]', s['body'] + s['headline'] + s['action']): warn.append('HTML tags found in text; they will be shown literally')
    doc, used = build(b)
    open(sys.argv[2], 'w', encoding='utf8').write(doc)
    vis = len(re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', doc))).strip())
    if vis > 6500: warn.append(f'visible text {vis} chars is above the 6,500 target: shorten body texts')
    if len(doc) > 90000: warn.append('html above 90,000 chars: Gmail will clip it')
    if not b.get('deep_url'): warn.append('no deep_url: deep-dive links and button omitted')
    atts = []
    for ic in used:
        p = f'{ROOT}/icons/{ic}.png'
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        atts.append({'content': f'sha256:{h}:{p}', 'filename': f'{ic}.png', 'mimeType': 'image/png', 'inline': True})
    hh = hashlib.sha256(open(sys.argv[2], 'rb').read()).hexdigest()
    print(json.dumps({'htmlBody': f'sha256:{hh}:{os.path.abspath(sys.argv[2])}', 'attachments': atts, 'visible_chars': vis, 'html_chars': len(doc), 'warnings': warn}, ensure_ascii=False))
if __name__ == '__main__': main()
