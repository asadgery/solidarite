# -*- coding: utf-8 -*-
"""Génère le graphe des marqueurs IGF-1 / GH et l'injecte dans le site.

    python3 marie-noelle/outils/graphe-marqueurs.py

Le script réécrit le bloc <figure class="marqueurs-figure"> dans
index.html et sprint-2.html. Pour ajouter un résultat d'analyse, il
suffit d'ajouter la ligne (date, valeur) dans IGF et/ou GH ci-dessous,
puis de relancer le script : les coordonnées sont recalculées, l'axe des
dates reste proportionnel au temps réel.

Les valeurs ne sont JAMAIS écrites sur les tracés — c'est voulu. Elles ne
servent qu'au calcul des coordonnées. Les échelles sont sans graduation
et les seuils sont rendus par la bande verte « zone normale ».

Titres, légende et note sont en HTML, pas dans le SVG : les y laisser
obligeait à grossir leur police sur téléphone sans que l'interligne —
exprimé en unités du viewBox — suive, et titre et sous-titre finissaient
l'un sur l'autre.
"""
import io
from datetime import date

W, HS = 1200, 490          # hauteur d'un panneau seul
LEFT, RIGHT = 95, 70
PW = W - LEFT - RIGHT
TOP, BOT = 40, 440         # zone de tracé

VERT, ROUGE, LIGNE = '#56ab2f', '#f5576c', '#4a5568'

D0, FIN = date(2025, 12, 8), date(2026, 12, 12)
SPAN = (FIN - D0).days
x = lambda d: LEFT + (d - D0).days / SPAN * PW

# Valeurs réelles, relevées sur les comptes rendus de laboratoire.
IGF = [(date(2025,12,8), 1069.10), (date(2026,3,18), 593.30),
       (date(2026,6,13), 624.90), (date(2026,8,20), 674.70),
       (date(2026,12,12), 553.70)]
GH  = [(date(2026,6,13), 47.43), (date(2026,8,20), 61.10),
       (date(2026,12,12), 45.13)]
# Intervalles de référence du laboratoire (femme de 31 à 35 ans pour
# l'IGF-1, en ng/ml ; GH en mUI/L).
NORME_IGF, NORME_GH = (73.1, 243.0), (0.40, 29.60)
PIC, MEILLEUR, REPRISE = date(2026,8,20), date(2026,12,12), date(2026,9,30)
DATES = [(date(2025,12,8), 'Déc. 2025'), (date(2026,3,18), 'Mars 2026'),
         (date(2026,6,13), 'Juin 2026'), (date(2026,8,20), 'Août 2026'),
         (date(2026,12,12), 'Déc. 2026')]


def trace(vmax, serie, norme, off_best, alt):
    s = []
    y = lambda v: BOT - v / vmax * (BOT - TOP)

    yh, yb = y(norme[1]), y(norme[0])
    s.append(f'<rect x="{LEFT}" y="{yh:.1f}" width="{PW}" height="{(yb-yh):.1f}" fill="{VERT}" opacity="0.13"/>')
    s.append(f'<line x1="{LEFT}" y1="{yh:.1f}" x2="{LEFT+PW}" y2="{yh:.1f}" stroke="{VERT}" stroke-width="2.5" stroke-dasharray="9 6"/>')
    s.append(f'<text x="{LEFT+14}" y="{(yh+yb)/2+6:.1f}" class="mq-zn">ZONE NORMALE</text>')

    s.append(f'<line x1="{LEFT}" y1="{TOP-8}" x2="{LEFT}" y2="{BOT}" stroke="#d6dbe3" stroke-width="2"/>')
    s.append(f'<line x1="{LEFT}" y1="{BOT}" x2="{LEFT+PW}" y2="{BOT}" stroke="#d6dbe3" stroke-width="2"/>')

    xr = x(REPRISE)
    s.append(f'<line x1="{xr:.1f}" y1="{TOP-8}" x2="{xr:.1f}" y2="{BOT}" stroke="{VERT}" stroke-width="2" stroke-dasharray="4 7" opacity="0.55"/>')

    pts = ' '.join(f'{x(d):.1f},{y(v):.1f}' for d, v in serie)
    s.append(f'<polyline points="{pts}" fill="none" stroke="{LIGNE}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>')
    for d, v in serie:
        c, r = (ROUGE, 11) if d == PIC else ((VERT, 11) if d == MEILLEUR else (LIGNE, 7))
        s.append(f'<circle cx="{x(d):.1f}" cy="{y(v):.1f}" r="{r}" fill="white" stroke="{c}" stroke-width="4.5"/>')

    xp, yp = x(PIC), y(dict(serie)[PIC])
    s.append(f'<line x1="{xp:.1f}" y1="{yp-18:.1f}" x2="{xp:.1f}" y2="{yp-44:.1f}" stroke="{ROUGE}" stroke-width="2.5"/>')
    s.append(f'<text x="{xp:.1f}" y="{yp-58:.1f}" class="mq-an" fill="{ROUGE}" text-anchor="middle">PIC DE LA RECHUTE</text>')

    xm, ym = x(MEILLEUR), y(dict(serie)[MEILLEUR])
    s.append(f'<text x="{xm+12:.1f}" y="{ym+off_best:.1f}" class="mq-an" fill="{VERT}" text-anchor="end">MEILLEUR RÉSULTAT</text>')

    for d, lab in DATES:
        anc = 'start' if d == D0 else ('end' if d == FIN else 'middle')
        dx = -4 if anc == 'start' else (6 if anc == 'end' else 0)
        # Mars et juin disparaissent sur téléphone : à la taille qu'exige
        # la lecture, les cinq libellés se chevauchent.
        mid = ' mq-ax-mid' if d not in (D0, FIN, PIC) else ''
        s.append(f'<text x="{x(d)+dx:.1f}" y="{BOT+32}" class="mq-ax{mid}" text-anchor="{anc}">{lab}</text>')

    return (f'<svg viewBox="0 0 {W} {HS}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="{alt}">\n' + '\n'.join(s) + '\n</svg>')


CSS = """
    .marqueurs-figure{margin:30px 0 0;padding:24px 22px 20px;background:#fff;
      border:2px solid #e6eaf0;border-radius:18px;}
    .marqueurs-figure svg{display:block;width:100%;height:auto;}
    .mq-titre{font:800 1.15rem 'Poppins',sans-serif;color:#2d3748;
      letter-spacing:.3px;margin:0;text-align:left;line-height:1.3;}
    .mq-sous{font:500 .85rem 'Poppins',sans-serif;color:#8a94a6;
      margin:3px 0 6px;text-align:left;line-height:1.4;}
    .mq-legende{display:flex;align-items:center;gap:10px;margin:14px 0 26px;
      font:500 .85rem 'Poppins',sans-serif;color:#8a94a6;text-align:left;
      line-height:1.4;}
    .mq-legende b{color:#3d7c1f;font-weight:700;}
    .mq-legende i{flex:0 0 32px;height:0;border-top:3px dashed #56ab2f;}
    .marqueurs-figure figcaption{margin-top:18px;font-size:13.5px;
      line-height:1.55;color:#8a94a6;text-align:left;font-weight:400;}
    .mq-zn{font:700 16px 'Poppins',sans-serif;fill:#3d7c1f;letter-spacing:1.6px}
    .mq-an{font:800 21px 'Poppins',sans-serif;letter-spacing:.8px}
    .mq-ax{font:600 18px 'Poppins',sans-serif;fill:#8a94a6}
    /* Le SVG se réduit avec la colonne : sans ce rattrapage, les libellés
       tomberaient sous 6 px sur un téléphone. */
    @media (max-width:760px){
      /* Marges négatives : la figure déborde du rembourrage du bloc qui
         la contient et récupère une soixantaine de pixels de largeur. */
      .marqueurs-figure{margin-left:-30px;margin-right:-30px;padding:18px 8px 14px;}
      .marqueurs-figure figcaption{font-size:12.5px;}
      .mq-zn{font-size:36px}  .mq-an{font-size:44px}
      .mq-ax{font-size:38px}  .mq-ax-mid{display:none}
    }"""

ALT1 = ("Courbe de l'IGF-1 de décembre 2025 à décembre 2026 : forte baisse "
        "jusqu'en mars, remontée jusqu'au pic d'août pendant l'interruption "
        "du traitement, puis baisse jusqu'au meilleur niveau atteint en "
        "décembre, encore au-dessus de la zone normale.")
ALT2 = ("Courbe de l'hormone de croissance de juin à décembre 2026 : montée "
        "jusqu'au pic d'août, puis baisse après la reprise du traitement "
        "jusqu'au meilleur niveau atteint en décembre, encore au-dessus de "
        "la zone normale.")
LEGENDE = ("Échelles volontairement sans graduation : les valeurs chiffrées ne sont "
           "pas reportées sur les tracés. La bande verte figure l'intervalle de "
           "référence du laboratoire pour chaque marqueur, l'objectif du traitement "
           "étant d'y ramener les deux courbes. Le GH n'a été dosé qu'à partir de "
           "juin 2026 : son tracé commence donc à cette date.")

bloc = f'''<figure class="marqueurs-figure">
<svg width="0" height="0" style="position:absolute"><style>{CSS}
</style></svg>
<div class="mq-titre">IGF-1</div>
<div class="mq-sous">Marqueur principal · mesuré depuis décembre 2025</div>
{trace(1150.0, IGF, NORME_IGF, 66, ALT1)}
<div class="mq-legende"><i></i><span><b>Reprise du traitement</b> · 30 septembre 2026, doses à l'heure</span></div>
<div class="mq-titre">HORMONE DE CROISSANCE (GH)</div>
<div class="mq-sous">Second marqueur · mesuré depuis juin 2026</div>
{trace(75.0, GH, NORME_GH, 58, ALT2)}
<figcaption>{LEGENDE}</figcaption>
</figure>'''

import os, re

racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
motif = re.compile(r'[ \t]*<figure class="marqueurs-figure">.*?</figure>\n', re.S)

for nom, indent in [('index.html', 20), ('sprint-2.html', 16)]:
    chemin = os.path.join(racine, nom)
    page = io.open(chemin, encoding='utf-8').read()
    if len(motif.findall(page)) != 1:
        raise SystemExit('bloc <figure class="marqueurs-figure"> introuvable '
                         'ou en double dans ' + nom)
    corps = '\n'.join((' ' * indent + l if l.strip() else l)
                      for l in bloc.split('\n'))
    io.open(chemin, 'w', encoding='utf-8').write(motif.sub(lambda m: corps + '\n', page, 1))
    print('mis à jour :', nom)
