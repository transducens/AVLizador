"""revisio.py -- Pàgina HTML local per a revisar a mà la mostra.

Llig `dades/biaix_metriques/mostra_1000.jsonl` (de `prepara.py`) i escriu
`dades/biaix_metriques/revisio_mostra_1000.html` (fora de git): per a cada
frase, l'anglés i els dos parells català → valencià (referència i OPUS) amb
els trossos que canvia AVLizador ressaltats. Dalt, la taula dels canvis
(català → valencià) amb quantes vegades ix cadascun, per a revisar-los per
tipus.

Cada frase té una casella «error de conversió» i un camp de nota; les marques
es guarden en el navegador i el botó «Exporta» baixa
`revisio_mostra_1000.json` (`{id: {"error": true, "nota": "..."}}`).

Ús: python experiments/biaix_metriques/revisio.py [--mostra FITXER]
"""
from __future__ import annotations

import argparse
import collections
import difflib
import html
import json
import re
import sys
from pathlib import Path

ARREL = Path(__file__).resolve().parents[2]
DIR = ARREL / "dades" / "biaix_metriques"
_TOKEN = re.compile(r"\s+|[\w·]+|[^\w\s]", re.UNICODE)


def ressalta(abans: str, despres: str) -> tuple[str, str]:
    """HTML dels dos textos amb els trossos que canvien dins de `<mark>`.

    >>> ressalta("Aquesta és bona.", "Esta és bona.")
    ('<mark>Aquesta</mark> és bona.', '<mark>Esta</mark> és bona.')
    """
    a, b = _TOKEN.findall(abans), _TOKEN.findall(despres)
    ha, hb = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        ta, tb = html.escape("".join(a[i1:i2])), html.escape("".join(b[j1:j2]))
        if op == "equal":
            ha.append(ta); hb.append(tb)
        else:
            if ta: ha.append(f"<mark>{ta}</mark>")
            if tb: hb.append(f"<mark>{tb}</mark>")
    return "".join(ha), "".join(hb)


PLANTILLA = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Revisión de la muestra</title>
<style>
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#6b6b66;--line:#e2e1dc;--card:#fff;--mark:#ffe08a;--err:#fde2e2;--acc:#2f6f4f}
@media (prefers-color-scheme:dark){:root{--bg:#1a1a19;--fg:#ecebe6;--muted:#a3a29c;--line:#33332f;--card:#232321;--mark:#6b5a12;--err:#4a2323;--acc:#7fc4a0}}
body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:16px}
h1{font-size:1.4em}h2{font-size:1.1em;margin-top:2em}
mark{background:var(--mark);color:inherit;border-radius:3px;padding:0 2px}
.f{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:10px 0}
.f.err{background:var(--err)}
.id{color:var(--muted);font-size:.85em}
.en{color:var(--muted);font-style:italic;margin:4px 0}
table.p{border-collapse:collapse;width:100%;margin:6px 0}
table.p td{vertical-align:top;padding:3px 6px;border-top:1px solid var(--line);width:50%}
table.p th{text-align:left;font-weight:600;color:var(--muted);font-size:.85em;padding:3px 6px}
.ctl{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:6px}
.ctl input[type=text]{flex:1;min-width:200px;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:4px;padding:3px 6px}
#barra{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;flex-wrap:wrap;align-items:center;z-index:2}
button{background:var(--acc);color:#fff;border:0;border-radius:4px;padding:5px 12px;cursor:pointer}
#canvis{columns:3 260px;font-size:.9em}#canvis div{break-inside:avoid}
#canvis a{color:inherit}
</style></head><body>
<h1>Revisión de la muestra ({n} frases)</h1>
<p>Para cada frase: el inglés original y los dos pares catalán → valenciano (la referencia de AINA y la traducción de OPUS-MT). En amarillo, lo que cambia AVLizador. Marca «error de conversión» si el valenciano está mal (y añade una nota). Las marcas se guardan en este navegador; «Exportar» descarga el JSON.</p>
<div id="barra"><button id="exp">Exportar</button><span id="cnt"></span>
<label><input type="checkbox" id="soloerr"> solo las marcadas</label>
<label>Filtrar por cambio: <input type="text" id="filtre" placeholder="p. ej. aquest → este"></label></div>
<h2>Cambios de AVLizador en la muestra ({ncanvis} distintos; clic para filtrar)</h2>
<div id="canvis">{taula}</div>
<h2>Frases</h2>
{frases}
<script>
const K="revisio_mostra_biaix";let d={};try{d=JSON.parse(localStorage.getItem(K)||"{}")}catch(e){}
const desa=()=>{try{localStorage.setItem(K,JSON.stringify(d))}catch(e){};compta()};
function compta(){const n=Object.values(d).filter(x=>x.error).length;document.getElementById("cnt").textContent=n+" marcadas con error"}
document.querySelectorAll(".f").forEach(f=>{const id=f.dataset.id,c=f.querySelector("input[type=checkbox]"),t=f.querySelector("input[type=text]");
 if(d[id]){c.checked=!!d[id].error;t.value=d[id].nota||"";f.classList.toggle("err",c.checked)}
 c.onchange=()=>{d[id]={...(d[id]||{}),error:c.checked};f.classList.toggle("err",c.checked);desa()};
 t.oninput=()=>{d[id]={...(d[id]||{}),nota:t.value};desa()}});
document.getElementById("exp").onclick=()=>{const b=new Blob([JSON.stringify(d,null,1)],{type:"application/json"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="revisio_mostra_1000.json";a.click()};
function filtra(){const q=document.getElementById("filtre").value.trim().toLowerCase(),e=document.getElementById("soloerr").checked;
 document.querySelectorAll(".f").forEach(f=>{const ok=(!q||f.dataset.c.includes(q))&&(!e||f.classList.contains("err"));f.style.display=ok?"":"none"})}
document.getElementById("filtre").oninput=filtra;document.getElementById("soloerr").onchange=filtra;
document.querySelectorAll("#canvis a").forEach(a=>a.onclick=ev=>{ev.preventDefault();document.getElementById("filtre").value=a.dataset.q;filtra();document.querySelector("h2:last-of-type").scrollIntoView()});
compta();
</script></body></html>"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mostra", type=Path, default=DIR / "mostra_1000.jsonl")
    args = ap.parse_args(argv)
    frases = [json.loads(l) for l in args.mostra.read_text(encoding="utf-8").splitlines() if l.strip()]

    comptador = collections.Counter()
    blocs = []
    for f in frases:
        claus = [f"{c} → {v}".lower() for c, v in f["canvis_ref"] + f["canvis_OPUS"]]
        comptador.update(claus)
        r_ca, r_va = ressalta(f["ca"], f["va_ref"])
        o_ca, o_va = ressalta(f["ca_OPUS"], f["va_OPUS"])
        blocs.append(
            f'<div class="f" data-id="{f["id"]}" data-c="{html.escape(" | ".join(claus))}">'
            f'<div class="id">{f["id"]} · cambios: ref. {f["n_canvis_ref"]}, OPUS {f["n_canvis_OPUS"]}</div>'
            f'<div class="en">{html.escape(f["en"])}</div>'
            f'<table class="p"><tr><th>Catalán</th><th>Valenciano (AVLizador)</th></tr>'
            f'<tr><td><b>Ref.</b> {r_ca}</td><td>{r_va}</td></tr>'
            f'<tr><td><b>OPUS</b> {o_ca}</td><td>{o_va}</td></tr></table>'
            f'<div class="ctl"><label><input type="checkbox"> error de conversión</label>'
            f'<input type="text" placeholder="nota"></div></div>')
    taula = "".join(f'<div><a href="#" data-q="{html.escape(k)}">{html.escape(k)}</a> ({n})</div>'
                    for k, n in comptador.most_common())
    eix = args.mostra.with_name(args.mostra.stem.replace("mostra", "revisio_mostra") + ".html")
    eix.write_text(PLANTILLA.replace("{n}", str(len(frases))).replace("{ncanvis}", str(len(comptador)))
                   .replace("{taula}", taula).replace("{frases}", "\n".join(blocs)), encoding="utf-8")
    print(f"{eix} ({len(frases)} frases, {len(comptador)} canvis distints)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
