"""Audita pares de cores declarados em tokens locais; não verifica pixels ou WCAG completo."""
import argparse
import json
import re
from pathlib import Path

def luminance(color):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}",color): raise ValueError("Use cor sRGB opaca #RRGGBB.")
    c=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    c=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in c]
    return sum(x*w for x,w in zip(c,(.2126,.7152,.0722)))

def audit(tokens):
    colors=tokens["colors"]; fonts=tokens["fonts"]; pairs=tokens["contrastPairs"]
    if not colors or not fonts or not pairs: raise ValueError("Declare cores, fontes e pares reais.")
    for color in colors.values(): luminance(color)
    for f in fonts:
        if not all(str(f.get(k,"")).strip() for k in ("family","fallback","license","source")):
            raise ValueError("Fonte sem família/fallback/licença/origem.")
    rows=[]
    for p in pairs:
        kind=p["kind"]
        if kind not in ("normal-text","large-text","ui-component"): raise ValueError("Tipo de par desconhecido.")
        a,b=sorted([luminance(colors[p["foreground"]]),luminance(colors[p["background"]])])
        ratio=(b+.05)/(a+.05);minimum=4.5 if kind=="normal-text" else 3.0
        rows.append({"foreground":p["foreground"],"background":p["background"],"kind":kind,
                     "ratio":round(ratio,3),"minimum":minimum,"state":"PASS" if ratio>=minimum else "FAIL"})
    return {"state":"PASS_DECLARED_PAIRS" if all(r["state"]=="PASS" for r in rows) else "FAIL",
            "pairs":rows,"fontMetadataCount":len(fonts),
            "limits":"Somente pares declarados sRGB opacos; não confirma fonte instalada/licença real, tamanho, WCAG completo, pixels, gradientes, estados, IHM industrial ou screenshots. Revisão real obrigatória."}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("tokens",type=Path);a=p.parse_args()
    try:
        r=audit(json.loads(a.tokens.read_text(encoding="utf-8")))
        print(json.dumps(r,ensure_ascii=False,indent=2));return 0 if r["state"]=="PASS_DECLARED_PAIRS" else 1
    except (ValueError,TypeError,KeyError,OSError) as exc: p.error(str(exc))
if __name__=="__main__": raise SystemExit(main())
