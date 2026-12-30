"""Les drapeaux et les emblèmes du comptoir. Chacun porte un symbole, raconté dans SYMBOLES.

Dessinés à la main dans un cadre de 30 sur 20. On prend le drapeau du lieu quand il existe (Lorraine, Québec, Californie,
Bavière, Luxembourg au lion rouge, Vietnam, Bénin, Cuba), sinon l'emblème du territoire : la jonque et le magnolia de Shanghai, la lampe du
Maharashtra, la lampe-arbre de Goa. Ce sont des dessins libres, pas les sceaux officiels. Celui de Shanghai
(jonque, hélice, magnolia, 1990) est protégé par un règlement de la ville, qui interdit la publicité, on n'en garde que les symboles.
"""
from math import cos, pi, sin

rond = lambda n: f'{n:.2f}'.rstrip('0').rstrip('.')


def cadre(dedans):
    return f'<svg viewBox="0 0 30 20" width="24" height="16" preserveAspectRatio="none" aria-hidden="true" focusable="false">{dedans}</svg>'


def etoile(x, y, r, tourne=0.0):
    pts = [(x + r * sin(tourne + i * 4 * pi / 5), y - r * cos(tourne + i * 4 * pi / 5)) for i in range(5)]
    return 'M' + 'L'.join(f'{rond(a)} {rond(b)}' for a, b in pts) + 'z'


# Un oiseau vu de face, sans bec ni pattes.
ALERION = 'M0-3.4c.7 0 1 .55.9 1.15.9-.45 2.4-.3 3.2 1-.35.8-.35 1.7-1.3 2.5-.35-.7-.85-1.05-1.5-1.05-.1.9-.2 1.5.35 2.5-.55-.1-1.200.15-1.650.700-.450-.550-1.100-.800-1.650-.700.550-1 .450-1.600.350-2.500-.650 0-1.150.350-1.500 1.050C-3.750.450-3.750-.450-4.100-1.250c.800-1.300 2.300-1.450 3.200-1C-1-2.850-.7-3.400 0-3.400z'
LYS = 'M0-3.6c.85 1 1.300 1.950 1.300 2.900 0 .650-.200 1.150-.450 1.600h.600C1.550-.450 2.500-1.250 3.500-1.100c1.050.150 1.450 1.200.950 1.950-.400.600-1.150.550-1.300.050.350 0 .450-.500.100-.650-.500-.200-.900.250-.950.950h.600v.700H1.100c.100.850.500 1.300 1.100 1.600-.600.400-1.250.400-1.650.050-.100.400-.300.750-.550 1.150-.250-.400-.450-.750-.550-1.150-.400.350-1.050.350-1.650-.050.600-.300 1-.750 1.100-1.600h-1.800v-.700h.600c-.050-.700-.450-1.150-.950-.950-.350.150-.250.650.100.650-.150.500-.900.550-1.300-.050-.500-.750-.100-1.800.950-1.950 1-.150 1.950.650 2.050 1.950h.600c-.250-.450-.450-.950-.450-1.600C-1.300-1.650-.850-2.600 0-3.600z'
LION = ('<g fill="none" stroke="#e2231a" stroke-linecap="round" stroke-linejoin="round"><path stroke-width="3.300" d="M12.900 7.800c1 1.700 2.900 2.900 4.500 5.100"/><path stroke-width="1.250" d="M12.700 7.300 9.200 6.100M13.300 9.300l-3.900 1.100M16.700 13l-3.200.5-1.500 2.600M17.700 13.400l.4 2.500-1.700 1.900"/>'
        '<path stroke-width=".9" d="M18.300 12.300c3.300-.5.700-3.600 2.500-5.900.8-.9 1.900-.3 1.500.7"/></g><path fill="#e2231a" d="M9.900 5.300c.4-1.700 1.700-2.700 3.200-2.400 1.600.3 2.300 1.700 2.100 3.200-.2 1.300-1 2.300-2.300 2.300-1.100 0-1.500-.9-1.500-1.700z"/><path fill="#fcd116" d="m11.200 2.700.3-1.500.8.800.700-1.100.600 1.100.900-.600-.100 1.500z"/>')


def losanges(l=2.6, h=3.5):
    """Un losange sur deux est bleu, et tous penchent un peu."""
    return ''.join(f'M{rond(2 * l * i - .22 * 2 * h * j)} {rond(2 * h * j - h + 3)}l{rond(l - .22 * h)} {rond(h)}-{rond(l + .22 * h)} {rond(h)}-{rond(l - .22 * h)}-{rond(h)}z' for j in range(-1, 4) for i in range(-1, 9))


def couronne(n, trace, rayon=0):
    """Le même pétale, répété en rond autour du centre."""
    return ''.join(f'<path transform="translate(15 10) rotate({rond(360 * i / n)}) translate(0 {-rayon})" d="{trace}"/>' for i in range(n))


FLAMME = 'c-.75.95-.75 1.700 0 1.950.75-.25.75-1 0-1.950z'
LAMPE = f'<path fill="#f57c00" d="M15 3.700{FLAMME}"/><path fill="#8a4b12" d="M11.600 6.300c.9.5 2.100.6 3.400.6s2.500-.1 3.400-.6c-.3 1.200-1.300 1.900-2.600 2.100v1l.8.6-.8.6v2.200l1.900 1.500h-5.400l1.900-1.500v-2.200l-.8-.6.8-.6v-1c-1.300-.2-2.300-.9-2.600-2.100z"/>'
LAMPE_ARBRE = ('<path fill="none" stroke="#8a4b12" stroke-width="1" stroke-linecap="round" d="M15 5v11"/><path fill="#8a4b12" d="M12.700 5.500h4.600c-.4.8-1.200 1.100-2.300 1.100s-1.900-.3-2.300-1.100zM11.300 9h7.400c-.6 1-2 1.300-3.700 1.300S11.900 10 11.300 9zM9.900 12.600h10.200c-.8 1.200-2.700 1.500-5.100 1.500s-4.300-.3-5.100-1.500zM11.800 17c.7-1.200 1.900-1.600 3.200-1.600s2.500.4 3.200 1.600z"/>'
               f'<path fill="#f57c00" d="M15 2.900{FLAMME}M12.200 6.400{FLAMME}M17.800 6.400{FLAMME}M10.900 10{FLAMME}M19.100 10{FLAMME}"/>')
OURS = 'M3.9 9.9c.2-.9 1-1.500 1.900-2 .5-.9 1.100-1.500 1.700-1.700.3.1.5.4.6.8 1.300-.2 2.400-.9 3.700-1.600 1.500-.8 2.900-.7 4.300-.2 1.300.5 2.500.5 3.900.5 2.200 0 3.800 1.100 4.500 2.900.4 1.100.4 2 .9 3.200.3.800.8 1.500 1.300 2.100.3.500.2.900-.3.900h-2.500c-.5 0-.8-.3-.9-.8l-.5-1.900-1 .9c.1.500.5.800.9 1.100.4.300.2.700-.2.700h-2.500c-.5 0-.8-.3-.9-.8l-.4-2.100c-1.500.5-3.200.6-4.800.3l-.4 1.9c.4.100.6.300.6.600 0 .200-.2.400-.5.400h-2.400c-.5 0-.8-.3-.7-.8l.3-2-1.200-.5-1.200 1.9c.4.100.5.300.5.500 0 .200-.2.400-.5.400H5.700c-.5 0-.7-.4-.5-.8l1.500-3c-.2-.4-.3-.7-.3-1.100-.7.200-1.300.4-1.900.4-.5 0-.7-.2-.6-.6z'

JONQUE = ('<g fill="#c8362b" stroke="#fff" stroke-width=".45"><path d="M13.200 4.800c2.600.3 4.500 1.700 5.300 4.200l.3 4.200h-5.600zM8.600 7.600c1.700.2 3 1.200 3.500 2.800l.2 2.800H8.600zM19.800 8c1.500.2 2.500 1.100 3 2.500l.2 2.700h-3.200z"/>'
          '<path fill="#7a2e1d" d="M5.200 13.600h20.300c-.5 2.200-1.700 3.700-3.600 4.200H9.200c-2-.5-3.400-2-4-4.200z"/></g>')


def petale(a, l, w):
    """Un pétale du magnolia, derrière la jonque."""
    return f'<path transform="translate(15 13.6) rotate({a})" d="M0 0C{-w} {-l * .3:.2f} {-w * .9:.2f} {-l * .8:.2f} 0 {-l} {w * .9:.2f} {-l * .8:.2f} {w} {-l * .3:.2f} 0 0z"/>'


# Sur un fond profond, le laiton prend la lumière.
OR = lambda lampe: lampe.replace('#8a4b12', '#f2c14e').replace('#f57c00', '#ffe9a8')

DRAPEAUX = {
    'fr': cadre('<path fill="#ffd200" d="M0 0h30v20H0z"/><path fill="#d8232a" d="M0 0h7.500L30 15v5h-7.500L0 5z"/><g fill="#fff">' + ''.join(f'<path transform="translate({x} {y}) rotate(33) scale(.62)" d="{ALERION}"/>' for x, y in ((6.6, 4.4), (15, 10), (23.4, 15.6))) + '</g>'),
    'qc': cadre('<path fill="#039" d="M0 0h30v20H0z"/><path fill="#fff" d="M12.900 0h4.200v20h-4.200zM0 7.900h30v4.200H0z"/><g fill="#fff">' + ''.join(f'<path transform="translate({x} {y}) scale(.84)" d="{LYS}"/>' for x, y in ((6.45, 3.95), (23.55, 3.95), (6.45, 16.05), (23.55, 16.05))) + '</g>'),
    'en': cadre(f'<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#b71234" d="M0 16.800h30V20H0z{etoile(4.4, 4, 3)}"/><path fill="#5e8c3a" d="M4.200 14.500c3-.7 19-.7 22.600 0v1.100H4.200z"/><path fill="#6b3f1f" d="{OURS}"/>'),
    'de': cadre(f'<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#0098d4" d="{losanges()}"/>'),
    'lb': cadre('<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#00a3e0" d="M0 2h30v2H0zM0 6h30v2H0zM0 10h30v2H0zM0 14h30v2H0zM0 18h30v2H0z"/>' + LION),
    'vi': cadre(f'<path fill="#da251d" d="M0 0h30v20H0z"/><path fill="#ff0" d="{etoile(15, 10.4, 6)}"/>'),
    'zh': cadre('<path fill="#14596b" d="M0 0h30v20H0z"/><g fill="#fff" stroke="#14596b" stroke-width=".4">' + ''.join(petale(*x) for x in ((-72, 11.5, 3.4), (72, 11.5, 3.4), (-40, 12.4, 3.8), (40, 12.4, 3.8), (0, 12.6, 4))) + '</g>' + JONQUE),
    'mr': cadre('<path fill="#4b1d3f" d="M0 0h30v20H0z"/><g fill="#f3a6b8">' + couronne(16, 'M0 0c-1-.7-1.200-1.700 0-2.700 1.200 1 1 2 0 2.700z', 7) + '</g>' + OR(LAMPE)),
    'kok': cadre('<path fill="#0b5f66" d="M0 0h30v20H0z"/><g fill="#9fd6a5">' + ''.join(f'<path transform="translate(15 10.500) rotate({a})" d="M0-7.200c-.9-1.600-.7-3.600 0-5.600.7 2 .9 4 0 5.600z"/>' for a in range(-150, 151, 25)) + '</g>' + OR(LAMPE_ARBRE)),
    'fon': cadre('<path fill="#008751" d="M0 0h12v20H0z"/><path fill="#fcd116" d="M12 0h18v10H12z"/><path fill="#e8112d" d="M12 10h18v10H12z"/>'),
    'cu': cadre(f'<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#002590" d="M0 0h30v4H0zM0 8h30v4H0zM0 16h30v4H0z"/><path fill="#cc0d0d" d="M0 0v20l17.32-10z"/><path fill="#fff" d="{etoile(5.77, 10, 3.33)}"/>'),
}

# Ce que chaque symbole raconte, avec sa source : drapeaux du monde (FOTW), gouvernements du Québec, de Goa et de Shanghai,
# parc historique de Sonoma, Historisches Lexikon Bayerns, loi luxembourgeoise du 23 juin 1972, La Nouvelle Tribune (Bénin),
# Wikipedia, Flag of Cuba (dessin de Miguel Teurbe Tolón et Narciso López, hissé le 20 mai 1902).
# Puis l'arbre du lieu : quebec.ca, Big Orange Landmarks, Craft Beer & Brewing, gfn.lu, seasia.co, CGTN, toit.in, Vikidia, OnCuba.
SYMBOLES = [
    ('fr', 'Lorraine', "Trois alérions, des oiseaux sans bec ni pattes. La légende dit qu'une seule flèche en traversa trois, au siège de Jérusalem.",
     "Le mirabellier. De l'or jaune, vendu au pied d'une brasserie de cuivre."),
    ('qc', 'Québec', "Quatre lys autour d'une croix. Le fleurdelisé est monté sur le parlement le 21 janvier 1948.",
     "Le bouleau jaune, l'arbre officiel, choisi pour dire ce que les gens d'ici doivent à leur forêt."),
    ('en', 'Los Angeles', "L'ours, peint en 1846 sur un bout de toile brune, à Sonoma. La république qu'il annonçait a tenu moins d'un mois.",
     "L'arbre corail, officiel depuis 1966. Il fleurit rouge, l'ombre vient après."),
    ('de', 'Bavière', "Des losanges reçus en héritage en 1242, avec les terres des comtes de Bogen.",
     "Le marronnier. On le plantait sur les caves, pour garder la bière au frais. Puis quelqu'un a posé une table dessous."),
    ('lb', 'Luxembourg', "Le lion rouge. Les comtes le portaient au treizième siècle. Dans la rue, c'est encore lui qu'on sort.",
     "Le chêne de l'Éislek. On prenait son écorce pour tanner le cuir, et il repoussait."),
    ('vi', 'Vietnam', "Une étoile, cinq branches.",
     "Le banian du village, à côté du puits. On s'y repose en rentrant des rizières, on y échange les nouvelles."),
    ('zh', 'Shanghai', "Une jonque devant un magnolia blanc, comme sur l'emblème de la ville. La fleur s'ouvre avant ses feuilles.",
     "Le platane, que la ville appelle français. On l'aurait planté contre le mal du pays."),
    ('mr', 'Pune', "La samai, la lampe du Maharashtra, au milieu de seize lotus.",
     "Le banian. Ses racines descendent des branches, et l'on sert la bière dessous."),
    ('kok', 'Goa', "La lampe-arbre. Elle éclaire par la connaissance.",
     "Le cocotier. Ses feuilles entourent déjà la lampe."),
    ('fon', 'Bénin', "Vert, jaune, rouge. Et la jarre trouée du roi Guézo, qui ne garde l'eau que si toutes les mains viennent boucher les trous.",
     "Le baobab. Les anciens y racontent, les enfants y écoutent."),
    ('cu', 'Cuba', "Une étoile seule. Un poète l'a dessinée en 1849 à New York, loin de l'île. Il a fallu plus de cinquante ans pour la hisser.",
     "La ceiba. À La Havane, un jour par an, on en fait trois fois le tour en silence."),
]
