#!/usr/bin/env python3
"""Inline-SVG chart helpers for the Deep Dive. Import and call; each function returns an <svg> string to put inside <div class="sc"> in a <figure>.
  import sys; sys.path.insert(0,'tools'); import charts
  charts.hbar([('ทะเล',50.32,'50.32% · 1.44 ล้านล้านบาท'),('ถนน',9.15,'9.15%')])                      # horizontal bars (label, value, text shown right of bar)
  charts.stacked([('B7 (43.54)',[(34.26,'blue','34.26'),(7.61,'accent','7.61'),(4.87,'muted','')])],'หมายเหตุใต้กราฟ')   # stacked bars (label, [(value, color, inside text)])
  charts.ranges([('<50 kW',490,590),('50-299 kW',590,690)],base_rows=[('ที่คลัง',423)])             # base value + extension to a higher value (e.g. Off-Peak -> Peak)
Colors are tokens: blue, accent, muted, ok, bad (mapped to CSS variables; never hard-code colors). All numbers must come from sources you read or be computed with python."""
def _v(c): return f'var(--{c})'
def hbar(rows, label_w=100, bar_max=380, vmax=None, row_h=32):
    vmax = vmax or max(r[1] for r in rows); o = ''; y = 12
    for r in rows:
        lab, v, txt = r[0], r[1], (r[2] if len(r) > 2 else '')
        col = _v(r[3]) if len(r) > 3 else 'var(--blue)'
        w = max(v / vmax * bar_max, 2)
        o += f'<text x="{label_w-8}" y="{y+17}" text-anchor="end">{lab}</text><rect x="{label_w}" y="{y}" width="{w:.0f}" height="24" fill="{col}"/><text x="{label_w+w+8:.0f}" y="{y+17}">{txt}</text>'
        y += row_h
    return f'<svg viewBox="0 0 560 {y+6}" role="img">{o}</svg>'
def stacked(rows, note='', label_w=100, scale=7.0):
    o = ''; y = 20
    for lab, parts in rows:
        o += f'<text x="{label_w-8}" y="{y+19}" text-anchor="end">{lab}</text>'; x = label_w
        for v, c, t in parts:
            o += f'<rect x="{x:.1f}" y="{y}" width="{v*scale:.1f}" height="28" fill="{_v(c)}"/>'
            if t: o += f'<text x="{x+6:.1f}" y="{y+19}" style="fill:#fff;font-weight:600">{t}</text>'
            x += v * scale
        y += 46
    if note: o += f'<text x="{label_w}" y="{y+4}" class="m">{note}</text>'
    return f'<svg viewBox="0 0 560 {y+14}" role="img">{o}</svg>'
def ranges(rows, base_rows=(), label_w=170, scale=0.37):
    o = ''; y = 14
    for lab, v in base_rows:
        o += f'<text x="{label_w-8}" y="{y+17}" text-anchor="end">{lab}</text><rect x="{label_w}" y="{y}" width="{v*scale:.0f}" height="24" fill="var(--ok)"/><text x="{label_w+6}" y="{y+17}" style="fill:#fff;font-weight:600">{v}</text>'; y += 34
    for lab, a, b in rows:
        o += (f'<text x="{label_w-8}" y="{y+17}" text-anchor="end">{lab}</text><rect x="{label_w}" y="{y}" width="{a*scale:.0f}" height="24" fill="var(--blue)"/>'
              f'<rect x="{label_w+a*scale:.0f}" y="{y}" width="{(b-a)*scale:.0f}" height="24" fill="var(--accent)" opacity=".7"/><text x="{label_w+6}" y="{y+17}" style="fill:#fff;font-weight:600">{a}</text>'
              f'<text x="{label_w+b*scale+6:.0f}" y="{y+17}" class="m">{b}</text>'); y += 34
    return f'<svg viewBox="0 0 560 {y+6}" role="img">{o}</svg>'
