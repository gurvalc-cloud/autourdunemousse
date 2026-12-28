"""Taille les polices des autres écritures à ce que le site emploie. À relancer si un texte chinois, marathi ou konkani change.

    npm pack @fontsource/ma-shan-zheng @fontsource/jaini @fontsource/tiro-devanagari-marathi @fontsource/mukta   (décompresser chacun dans un dossier du même nom)
    python3 _atelier/polices.py dossier

Seul outil du dépôt qui demande une dépendance : pip install fonttools brotli. Toutes ces polices sont sous licence OFL.
Un caractère oublié ne casse rien, le navigateur prend alors une police du système.
"""
import io
import json
import pathlib
import re
import sys

from fontTools import merge, subset
from fontTools.ttLib import TTFont

ICI = pathlib.Path(__file__).resolve().parent
SORTIE = ICI.parent / 'assets/polices'
TITRES = re.compile(r'<(h[123]|b|strong|dt)\b[^>]*>(.*?)</\1>|<(p|div|blockquote|a|span)\b[^>]*class="[^"]*(?:grand|question|chute|enseigne)[^"]*"[^>]*>(.*?)</\3>|<nav class="passage.*?</nav>', re.S)


def lettres(*langues):
    return set(''.join(''.join(json.loads((ICI / f'langues/{L}.json').read_text('utf8')).values()) for L in langues))


def titres(dossier):
    """Les caractères des titres seulement, une police chinoise entière pèserait trop."""
    return {c for f in (ICI.parent / dossier).glob('*.html') for m in TITRES.finditer(f.read_text('utf8')) for c in re.sub(r'<[^>]+>', '', m[0]) if ord(c) > 0x2E7F}


def taille(source, caracteres):
    police = TTFont(source)
    voulus = {ord(c) for c in caracteres} & set(police.getBestCmap())
    if not voulus:
        return None
    o = subset.Options(layout_features=['*'], notdef_outline=True, hinting=False)
    s = subset.Subsetter(o)
    s.populate(unicodes=voulus)
    s.subset(police)
    police.flavor = None
    return police


def main(sources):
    deva = {c for c in lettres('mr', 'kok') if '\u0900' <= c <= '\u097f'} | set('०१२३४५६७८९\u200c\u200d\u25cc')
    for nom, fichier in (('jaini-titres', 'jaini/files/jaini-devanagari-400-normal.woff2'), ('tiro-devanagari', 'tiro-devanagari-marathi/files/tiro-devanagari-marathi-devanagari-400-normal.woff2'),
                         ('mukta-frappe', 'mukta/files/mukta-devanagari-400-normal.woff2')):
        p = taille(sources / fichier, deva)
        p.flavor = 'woff2'
        p.save(SORTIE / f'{nom}.woff2')
    morceaux, voulus = [], titres('zh')
    for f in sorted((sources / 'ma-shan-zheng/files').glob('*chinese-simplified*.woff2')) + sorted((sources / 'ma-shan-zheng/files').glob('ma-shan-zheng-[0-9]*-400-normal.woff2')):
        p = taille(f, voulus)
        if p:
            tampon = io.BytesIO()
            p.save(tampon)
            tampon.seek(0)
            morceaux.append(tampon)
            voulus -= {chr(c) for c in p.getBestCmap()}
    p = merge.Merger().merge(morceaux)
    p.flavor = 'woff2'
    p.save(SORTIE / 'ma-shan-zheng-titres.woff2')
    print('chinois, sans dessin :', ''.join(sorted(voulus)))


if __name__ == '__main__':
    main(pathlib.Path(sys.argv[1]))
