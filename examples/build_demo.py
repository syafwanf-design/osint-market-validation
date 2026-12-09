"""Build the synthetic demo dossiers (docs/demo/*.html) from examples/demo_areas.json.

Every value is invented. The map is a schematic drawing, not a real location.
Area-score weights here are illustrative for the demo.
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from osint_mv import Point, recommend, area_geo_residential  # noqa: E402

OUT = ROOT / "docs" / "demo"
REPO_URL = sys.argv[1] if len(sys.argv) > 1 else "../../"
POINT_FIELDS = {"point_id", "buildings_100m", "businesses_300m", "photo", "active_isps",
                "nearby_landuse", "visual_class", "field_survey"}


def esc(s):
    return html.escape(str(s))


def area_score(area, pts, results):
    geo = area_geo_residential(pts)
    verified = sum(1 for p in pts if p.photo != "none" or p.field_survey) / len(pts)
    photo = round(25 * verified, 1)
    mean_biz = sum(p.businesses_300m for p in pts if not p.field_survey) / max(1, sum(1 for p in pts if not p.field_survey))
    socio = round(20 * min(1, mean_biz / 20), 1)
    active = sum(1 for v in area["isps"].values() if v.startswith(("present", "possible")))
    isp = max(6.0 if active >= 5 else 0.0, 20 - 3 * active)
    lum = round(area["night_lights"], 1)
    total = round(geo + photo + socio + isp + lum)
    grade = "A" if total >= 80 else "B" if total >= 65 else "C" if total >= 50 else "D"
    conf = "High" if verified >= .8 else "Medium" if verified >= .5 else "Low"
    return dict(components=[("Geo & residential", geo, 25), ("Photo & data freshness", photo, 25),
                            ("Socio-economic", socio, 20), ("ISP competition", isp, 20),
                            ("Night lights", lum, 10)],
                total=total, grade=grade, confidence=conf, verified=round(100 * verified))


def photo_svg(kind, pid):
    if kind == "none":
        return ('<div class="nophoto">No photo available<br><small>no recent panorama within 45 m '
                'and no usable place photo within 120 m</small></div>')
    sky = "#cfe3f5" if kind == "panorama" else "#e9e2d6"
    return f'''<svg viewBox="0 0 400 220" class="ph" role="img" aria-label="placeholder">
<rect width="400" height="220" fill="{sky}"/><rect y="150" width="400" height="70" fill="#9aa3ab"/>
<rect x="30" y="80" width="90" height="70" fill="#e7c9a2"/><polygon points="25,80 75,45 125,80" fill="#b5523b"/>
<rect x="150" y="95" width="70" height="55" fill="#f0e6c8"/><polygon points="145,95 185,65 225,95" fill="#8a3d2f"/>
<rect x="250" y="70" width="110" height="80" fill="#d9d4cc"/><rect x="265" y="90" width="25" height="25" fill="#7aa0bf"/>
<rect x="315" y="90" width="25" height="25" fill="#7aa0bf"/><line x1="0" y1="185" x2="400" y2="185" stroke="#fff" stroke-dasharray="18 12" stroke-width="3"/>
<text x="200" y="210" text-anchor="middle" font-size="11" fill="#fff">Synthetic placeholder · {pid} · real dossier embeds the verified photo</text></svg>'''


def build(area):
    raw = area["points"]
    pts = [Point(**{k: v for k, v in r.items() if k in POINT_FIELDS}) for r in raw]
    results = [recommend(p) for p in pts]
    sc = area_score(area, pts, results)
    n_ok = sum(r[0] for r in results)
    comp_line = " · ".join(f"{k}: {v}" for k, v in area["isps"].items())

    rows = []
    for r, p, (ok, reason, score) in zip(raw, pts, results):
        rows.append(dict(id=p.point_id, x=r["xy"][0], y=r["xy"][1], ok=ok, reason=reason,
                         score=score, field=bool(p.field_survey), photo=p.photo,
                         cap=r["photo_cap"], occ=r["occupancy"], places=r["places"],
                         biz=p.businesses_300m, svg=photo_svg(p.photo, p.point_id)))

    boundary = " ".join(f"{x},{y}" for x, y in area["boundary"])
    streets = "".join(f'<polyline points="{" ".join(f"{x},{y}" for x, y in s)}" class="st"/>' for s in area["streets"])
    fields = "".join(f'<polygon points="{" ".join(f"{x},{y}" for x, y in f)}" class="fld"/>' for f in area.get("fields", []))
    pins = "".join(
        f'<g class="pin" data-i="{i}" tabindex="0"><circle cx="{d["x"]}" cy="{d["y"]}" r="20" class="{"ok" if d["ok"] else "no"}{" fs" if d["field"] else ""}"/>'
        f'<text x="{d["x"]}" y="{d["y"]+6}">{d["id"][1:]}</text></g>' for i, d in enumerate(rows))

    comps = "".join(f'<tr><th>{esc(k)}</th><td><div class="bar"><span style="width:{100*v/m:.0f}%"></span></div></td><td>{v}/{m}</td></tr>'
                    for k, v, m in sc["components"])
    table = "".join(
        f'<tr data-i="{i}"><td>{d["id"]}</td><td>{"Field survey" if d["field"] else "OSINT"}</td>'
        f'<td><span class="tag {"ok" if d["ok"] else "no"}">{"Recommended" if d["ok"] else "Not recommended"}</span></td>'
        f'<td>{d["score"] if d["score"] is not None else "–"}</td><td>{esc(d["reason"])}</td>'
        f'<td class="dec">–</td></tr>' for i, d in enumerate(rows))

    data_js = json.dumps([{k: v for k, v in d.items()} for d in rows])
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo dossier · {esc(area["name"])}</title>
<style>
:root{{--ink:#1f2933;--mut:#5f6b76;--line:#dde3e8;--acc:#0f766e;--ok:#15803d;--no:#c2410c;--bg:#f4f6f8}}
*{{box-sizing:border-box}}body{{margin:0;font:14px/1.45 system-ui,Segoe UI,Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}}
.wrap{{max-width:1180px;margin:0 auto;padding:20px}}
.banner{{background:#fff7e6;border:1px solid #f5c26b;padding:8px 12px;border-radius:8px;font-size:13px;margin-bottom:14px}}
header h1{{margin:0;font-size:24px}}header p{{margin:2px 0 0;color:var(--mut)}}
.grid{{display:grid;grid-template-columns:1.1fr .9fr;gap:16px;margin-top:16px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.card h2{{font-size:15px;margin:0 0 10px;color:var(--acc);text-transform:uppercase;letter-spacing:.04em}}
.kv{{width:100%;border-collapse:collapse}}.kv th{{text-align:left;color:var(--mut);font-weight:500;width:42%;padding:4px 0;vertical-align:top}}.kv td{{padding:4px 0}}
.score{{display:flex;align-items:center;gap:16px;margin-bottom:8px}}.big{{font-size:44px;font-weight:700}}.grade{{font-size:20px;font-weight:700;background:var(--acc);color:#fff;border-radius:8px;padding:4px 12px}}
.sc{{width:100%;border-collapse:collapse}}.sc th{{text-align:left;font-weight:500;padding:3px 0;width:42%}}.sc td{{padding:3px 4px}}
.bar{{background:#e6ecef;border-radius:4px;height:9px}}.bar span{{display:block;height:9px;border-radius:4px;background:var(--acc)}}
svg.map{{width:100%;height:auto;background:#eef3ea;border-radius:8px}}
.bd{{fill:rgba(15,118,110,.06);stroke:var(--acc);stroke-width:3;stroke-dasharray:10 6}}.st{{fill:none;stroke:#fff;stroke-width:16;stroke-linecap:round}}
.fld{{fill:#d9e8b8;stroke:#b7cc8a}}.pin{{cursor:pointer}}.pin circle{{stroke:#fff;stroke-width:3}}.pin circle.ok{{fill:var(--ok)}}.pin circle.no{{fill:var(--no)}}.pin circle.fs{{stroke:#1d4ed8;stroke-width:4}}
.pin text{{fill:#fff;font-size:17px;font-weight:700;text-anchor:middle;pointer-events:none}}.pin.sel circle{{r:25}}.pin.rm circle{{opacity:.6}}
.legend{{font-size:12px;color:var(--mut);margin-top:6px}}.legend b{{display:inline-block;width:10px;height:10px;border-radius:50%;margin:0 4px 0 10px}}
.ph{{width:100%;border-radius:8px}}.nophoto{{background:#eceff1;border-radius:8px;padding:40px 10px;text-align:center;color:var(--mut)}}
.cap{{font-size:12px;color:var(--mut);margin:6px 0 10px}}
.tag{{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;color:#fff}}.tag.ok{{background:var(--ok)}}.tag.no{{background:var(--no)}}
.btns button{{border:1px solid var(--line);background:#fff;border-radius:6px;padding:6px 14px;margin-right:6px;cursor:pointer;font-weight:600}}
.btns button.on.take{{background:var(--ok);color:#fff}}.btns button.on.remove{{background:var(--no);color:#fff}}
table.pts{{width:100%;border-collapse:collapse;font-size:13px}}table.pts th,table.pts td{{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left}}table.pts tr{{cursor:pointer}}table.pts tr.sel{{background:#eef7f6}}
.review label{{display:block;margin:4px 0}}textarea{{width:100%;min-height:60px;border:1px solid var(--line);border-radius:6px;padding:6px}}
.review button{{background:var(--acc);color:#fff;border:0;border-radius:6px;padding:8px 16px;font-weight:600;cursor:pointer;margin-top:8px}}
footer{{color:var(--mut);font-size:12px;margin-top:18px}}a{{color:var(--acc)}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<div class="banner"><b>Synthetic demo.</b> All names, numbers, ISPs and the map are invented to show the dossier format. Real dossiers use a satellite/OSM basemap and embedded, verified photos. <a href="index.html">All demos</a></div>
<header><h1>Area dossier · {esc(area["name"])}</h1><p>{esc(area["subtitle"])}</p></header>
<div class="grid">
 <div class="card"><h2>Map</h2>
  <svg class="map" viewBox="0 0 1000 700">{fields}<polygon points="{boundary}" class="bd"/>{streets}{pins}</svg>
  <div class="legend">Click a point.<b style="background:var(--ok)"></b>Recommended<b style="background:var(--no)"></b>Not recommended<b style="background:#fff;border:3px solid #1d4ed8"></b>Field survey point (kept as is)</div>
 </div>
 <div class="card" id="panel"><h2>Point detail</h2><p style="color:var(--mut)">Select a point on the map or in the table.</p></div>
 <div class="card"><h2>Area score</h2>
  <div class="score"><span class="big">{sc["total"]}</span><span class="grade">Grade {sc["grade"]}</span><span>Confidence: <b>{sc["confidence"]}</b> ({sc["verified"]}% of points verified)</span></div>
  <table class="sc">{comps}</table>
  <p class="cap">Component weights are illustrative for this demo.</p>
 </div>
 <div class="card"><h2>Area facts</h2><table class="kv">
  <tr><th>Planned homes</th><td>{area["planned_homes"]}</td></tr>
  <tr><th>Points</th><td>{len(rows)} ({n_ok} recommended, {len(rows)-n_ok} not recommended)</td></tr>
  <tr><th>Affordability</th><td>{esc(area["wage_note"])}</td></tr>
  <tr><th>Competitors</th><td>{esc(comp_line)}</td></tr>
  <tr><th>Competitor prices (social)</th><td>{esc(area["social_price"])}</td></tr>
  <tr><th>Night-light index</th><td>{area["night_lights"]} / 10</td></tr></table></div>
</div>
<div class="card" style="margin-top:16px"><h2>Decision per point</h2>
<table class="pts"><thead><tr><th>Point</th><th>Source</th><th>Agent label</th><th>Commercial score</th><th>Reason</th><th>Reviewer</th></tr></thead><tbody>{table}</tbody></table></div>
<div class="card review" style="margin-top:16px"><h2>Area review</h2>
 <p id="prog" class="cap"></p>
 <label><input type="radio" name="ap" value="approve"> Approve area</label>
 <label><input type="radio" name="ap" value="reject"> Do not approve</label>
 <textarea id="note" placeholder="Reviewer note"></textarea>
 <button id="exp">Download decision (JSON)</button>
</div>
<footer>Built with <a href="{REPO_URL}">osint-market-validation</a> demo generator · synthetic data only.</footer>
</div>
<script>
const D={data_js};const dec={{}};
D.forEach((d,i)=>{{dec[i]=d.ok?'take':'remove'}});
const $=s=>document.querySelector(s),$$=s=>document.querySelectorAll(s);
function prog(){{const t=Object.values(dec).filter(v=>v==='take').length;$('#prog').textContent=`Reviewer decisions: ${{t}} take, ${{D.length-t}} remove (pre-filled from agent labels, change per point).`;
 $$('table.pts tbody tr').forEach(tr=>{{tr.querySelector('.dec').textContent=dec[tr.dataset.i]==='take'?'Take':'Remove'}});
 $$('.pin').forEach(g=>g.classList.toggle('rm',dec[g.dataset.i]==='remove'))}}
function show(i){{const d=D[i];$$('.pin').forEach(g=>g.classList.toggle('sel',g.dataset.i==i));$$('table.pts tbody tr').forEach(r=>r.classList.toggle('sel',r.dataset.i==i));
 $('#panel').innerHTML=`<h2>Point ${{d.id}}</h2>${{d.svg}}<div class="cap">${{d.cap}}</div>
 <span class="tag ${{d.ok?'ok':'no'}}">${{d.ok?'Recommended':'Not recommended'}}</span> <span class="cap">${{d.reason}}</span>
 <table class="kv"><tr><th>Source</th><td>${{d.field?'Field survey (not changed by agents)':'OSINT agents'}}</td></tr>
 <tr><th>Occupancy</th><td>${{d.occ}}</td></tr><tr><th>Places of interest</th><td>${{d.places}}</td></tr>
 ${{d.field?'':`<tr><th>Businesses within 300 m</th><td>${{d.biz}}</td></tr><tr><th>Commercial score</th><td>${{d.score}} / 100</td></tr>`}}
 <tr><th>Links</th><td><span class="cap">Real dossier: Street View panorama + map coordinates (removed in demo)</span></td></tr></table>
 <div class="btns"><button class="take ${{dec[i]==='take'?'on':''}}" data-v="take">Take</button><button class="remove ${{dec[i]==='remove'?'on':''}}" data-v="remove">Remove</button></div>`;
 $$('#panel .btns button').forEach(b=>b.onclick=()=>{{dec[i]=b.dataset.v;prog();show(i)}})}}
$$('.pin').forEach(g=>{{g.onclick=()=>show(+g.dataset.i);g.onkeydown=e=>{{if(e.key==='Enter')show(+g.dataset.i)}}}});
$$('table.pts tbody tr').forEach(r=>r.onclick=()=>show(+r.dataset.i));
$('#exp').onclick=()=>{{const ap=(document.querySelector('input[name=ap]:checked')||{{}}).value||null;
 const out={{area:{json.dumps(area["name"])},approval:ap,note:$('#note').value,points:D.map((d,i)=>({{point:d.id,agent_label:d.ok?'recommended':'not_recommended',reviewer:dec[i]}}))}};
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,2)],{{type:'application/json'}}));a.download='decision_'+{json.dumps(area["id"])}+'.json';a.click()}};
prog();show(0);
</script></body></html>'''


def index(areas):
    items = "".join(f'<li><a href="{a["id"]}.html">{esc(a["name"])}</a> · {esc(a["subtitle"])}</li>' for a in areas)
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OSINT market validation · demo dossiers</title><style>body{{font:15px/1.5 system-ui,Segoe UI,Roboto,Arial,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;color:#1f2933}}a{{color:#0f766e}}</style></head>
<body><h1>Demo area dossiers</h1><p>Synthetic examples of the per-area HTML dossier produced by the OSINT market-validation method. All data is invented; the maps are schematics.</p>
<ul>{items}</ul><p><a href="{REPO_URL}">Back to the repository</a></p></body></html>'''


def main():
    data = json.loads((ROOT / "examples" / "demo_areas.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    for a in data["areas"]:
        (OUT / f'{a["id"]}.html').write_text(build(a), encoding="utf-8")
    (OUT / "index.html").write_text(index(data["areas"]), encoding="utf-8")
    print("wrote", ", ".join(sorted(p.name for p in OUT.glob("*.html"))))


if __name__ == "__main__":
    main()
