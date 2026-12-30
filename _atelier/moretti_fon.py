"""Les lettres du fon et de l'espagnol que la Moretti n'a pas, faites avec les siennes.

    python3 _atelier/moretti_fon.py      # écrit assets/polices/moretti-du-gendarme-fon.woff2

Le ɔ est un c retourné, le ɛ un 3 retourné, le ɖ reçoit la queue du j, le ton montant et descendant est un accent
circonflexe à l'envers. En espagnol, ¿ et ¡ sont le ? et le ! retournés, le tilde du ñ est une vague de la même encre. Demande fonttools, brotli et skia-pathops.
"""
import os
import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.transform import Transform
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(RACINE, 'assets/polices/moretti-du-gendarme.woff2')
SORTIE = os.path.join(RACINE, 'assets/polices/moretti-du-gendarme-fon.woff2')
CHASSE = 600

moretti = TTFont(SOURCE)
signes, table = moretti.getGlyphSet(), moretti.getBestCmap()


def lettre(c):
    p = pathops.Path()
    signes[table[ord(c)]].draw(p.getPen(glyphSet=signes))
    p.simplify()
    return p


def bouge(p, *t):
    q = pathops.Path()
    p.draw(TransformPen(q.getPen(), Transform(*t)))
    q.simplify()
    return q


def retourne(p):
    return bouge(p, -1, 0, 0, 1, CHASSE, 0)


def cadre(p, gauche, bas, droite, haut):
    """La lettre, posée dans un rectangle."""
    x0, y0, x1, y1 = p.bounds
    kx, ky = (droite - gauche) / (x1 - x0), (haut - bas) / (y1 - y0)
    return bouge(p, kx, 0, 0, ky, gauche - x0 * kx, bas - y0 * ky)


def rectangle(gauche, bas, droite, haut):
    p = pathops.Path()
    s = p.getPen()
    s.moveTo((gauche, bas)); s.lineTo((gauche, haut)); s.lineTo((droite, haut)); s.lineTo((droite, bas)); s.closePath()
    return p


def decoupe(p, *r):
    return pathops.op(p, rectangle(*r), pathops.PathOp.INTERSECTION)


def unit(*ps):
    q = ps[0]
    for p in ps[1:]:
        q = pathops.op(q, p, pathops.PathOp.UNION)
    return q


def accent(c):
    """L'accent seul, centré sur zéro, posé à zéro."""
    haut = decoupe(lettre(c), -200, 545, 900, 1200)
    x0, y0, x1, y1 = haut.bounds
    return bouge(haut, 1, 0, 0, 1, -(x0 + x1) / 2, -y0)


def vague(l=250, h=62, gras=62, n=24):
    """Le tilde : une vague, plus maigre à ses deux bouts, comme sous une frappe."""
    from math import cos, pi, sin
    haut, bas = [], []
    for i in range(n + 1):
        t = i / n
        x, y, g = (t - .5) * l, h * sin(2 * pi * t) * .5, gras * (.62 + .38 * sin(pi * t)) / 2
        haut.append((x, y + g)); bas.append((x, y - g))
    p = pathops.Path()
    s = p.getPen()
    s.moveTo(haut[0])
    for q in haut[1:] + bas[::-1]:
        s.lineTo(q)
    s.closePath()
    p.simplify()
    x0, y0, _, _ = p.bounds
    return bouge(p, 1, 0, 0, 1, 0, -y0)


def ecrit():
    base = {c: lettre(c) for c in 'aeiouAEIOUdDgn'}
    sans_point = decoupe(base['i'], -200, -300, 900, 540)
    base['ɔ'], base['Ɔ'] = retourne(lettre('c')), retourne(lettre('C'))
    trois = retourne(lettre('3'))
    base['ɛ'], base['Ɛ'] = cadre(trois, 105, 2, 500, 500), cadre(trois, 70, 20, 520, 680)
    d, j = base['d'], retourne(lettre('j'))
    base['ɖ'], base['Ɖ'] = d, base['D']
    x0, _, x1, _ = decoupe(d, 250, 540, 700, 600).bounds          # le fût du d
    queue = decoupe(j, -200, -300, 900, 120)
    q0, _, q1, _ = decoupe(j, -200, 60, 900, 120).bounds            # le fût du j
    base['ɖ'] = unit(d, bouge(queue, 1, 0, 0, 1, (x0 + x1) / 2 - (q0 + q1) / 2, 0))
    X0, _, X1, _ = decoupe(base['D'], -100, 330, 240, 390).bounds
    base['Ɖ'] = unit(base['D'], cadre(lettre('-'), X0 - 55, 330, X0 + 250, 395))

    tons = {'\u0301': accent('é'), '\u0300': accent('è'), '\u030c': bouge(accent('ê'), 1, 0, 0, -1, 0, 0)}
    h = tons['\u030c'].bounds[1]
    tons['\u030c'] = bouge(tons['\u030c'], 1, 0, 0, 1, 0, -h)

    glyphes, codes, regles = {'.notdef': rectangle(80, 0, 520, 600)}, {}, []
    for c in 'ɔƆɛƐɖƉ':
        glyphes['u%04X' % ord(c)] = base[c]
        codes[ord(c)] = 'u%04X' % ord(c)
    for t, p in tons.items():
        n = 'u%04X' % ord(t)
        glyphes[n], codes[ord(t)] = bouge(p, 1, 0, 0, 1, 300, 560), n
    import unicodedata
    for c in 'aeiouɛɔAEIOUƐƆ':
        for t, p in tons.items():
            fond = sans_point if c == 'i' else base[c]
            x0, _, x1, y1 = fond.bounds
            compose = unicodedata.normalize('NFC', c + t)
            seul = len(compose) == 1
            if seul and ord(compose) in table:
                continue
            nom = 'u%04X' % ord(compose) if seul else 'u%04X_%04X' % (ord(c), ord(t))
            glyphes[nom] = unit(fond, bouge(p, 1, 0, 0, 1, (x0 + x1) / 2, y1 + (62 if y1 < 560 else 45)))
            if seul:
                codes[ord(compose)] = nom
            else:
                regles.append(f'sub u{ord(c):04X} u{ord(t):04X} by {nom};')

    for c in 'nN':                                                       # ñ, Ñ
        x0, _, x1, y1 = lettre(c).bounds
        nom = unicodedata.normalize('NFC', c + '\u0303')
        glyphes['u%04X' % ord(nom)] = unit(lettre(c), bouge(vague(), 1, 0, 0, 1, (x0 + x1) / 2, y1 + 62))
        codes[ord(nom)] = 'u%04X' % ord(nom)
    for c, envers in (('?', '¿'), ('!', '¡')):                            # la touche tournée d'un demi-tour, un peu sous la ligne
        x0, y0, x1, y1 = lettre(c).bounds
        glyphes['u%04X' % ord(envers)] = bouge(lettre(c), -1, 0, 0, -1, x0 + x1, y0 + y1 - 170)
        codes[ord(envers)] = 'u%04X' % ord(envers)

    f = FontBuilder(1000, isTTF=True)
    f.setupGlyphOrder(list(glyphes))
    f.setupCharacterMap(codes)
    dessins = {}
    for n, p in glyphes.items():
        s = TTGlyphPen(None)
        p.draw(Cu2QuPen(s, 1.0, reverse_direction=False))
        dessins[n] = s.glyph()
    f.setupGlyf(dessins)
    f.setupHorizontalMetrics({n: (CHASSE, dessins[n].xMin if dessins[n].numberOfContours else 0) for n in glyphes})
    f.setupHorizontalHeader(ascent=moretti['hhea'].ascent, descent=moretti['hhea'].descent)
    f.setupNameTable({'copyright': "Dessinée d'après les pages tapées par Guru Bhai sur sa machine. Tous droits réservés.",
                      'familyName': 'Moretti du gendarme', 'styleName': 'Regular', 'psName': 'MorettiDuGendarme-Fon'})
    o = moretti['OS/2']
    f.setupOS2(sTypoAscender=o.sTypoAscender, sTypoDescender=o.sTypoDescender, sTypoLineGap=o.sTypoLineGap, usWinAscent=o.usWinAscent, usWinDescent=o.usWinDescent)
    f.setupPost(isFixedPitch=1)
    addOpenTypeFeaturesFromString(f.font, 'languagesystem DFLT dflt; languagesystem latn dflt;\nfeature ccmp {\n' + '\n'.join(regles) + '\n} ccmp;')
    f.font.flavor = 'woff2'
    f.save(SORTIE)
    print(os.path.relpath(SORTIE, RACINE), os.path.getsize(SORTIE), 'octets', len(codes), 'signes')
    return sorted(codes)


if __name__ == '__main__':
    c = ecrit()
    print(','.join('U+%04X' % x for x in c))
