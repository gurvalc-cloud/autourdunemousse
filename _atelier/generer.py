#!/usr/bin/env python3
"""Assemble les pages d'Autour d'une mousse, dans toutes les langues. Bibliothèque standard seulement.

    python3 _atelier/generer.py                 écrit toutes les pages, le plan du site et llms.txt
    python3 _atelier/generer.py manque mr       liste les phrases à traduire en marathi (numérotées)
    python3 _atelier/generer.py verse mr f.txt  verse des traductions, une par ligne : « numéro<tab>phrase »

Le français est la source : on écrit dans _atelier/pages/, jamais dans les pages à la racine. Les autres langues sont des
dictionnaires français -> traduction dans _atelier/langues/. Une page n'existe dans une langue que si toutes ses phrases
y sont traduites ; sinon son drapeau est grisé et mène à l'accueil de cette langue, comme sur gurval.com.
"""
import base64, hashlib, html, json, pathlib, re, sys
from html.parser import HTMLParser

import drapeaux, lettres

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parent
SITE = 'https://autourdunemousse.fr/'
CHAINE = 'https://www.youtube.com/channel/UC-pqu9MZR3GnC4624_7odCg'
MAJ = '2026-12-30'

lire = lambda nom: json.loads((ICI / nom).read_text('utf8'))
PHOTOS, DESSINS, OEUVRES, EPISODES = lire('photos.json'), lire('dessins.json'), lire('oeuvres.json'), lire('episodes.json')

# L'ordre des drapeaux ne change jamais.
LANGUES = {
    'fr': dict(dossier='', lang='fr', nom='Français', locale='fr_FR'),
    'qc': dict(dossier='qc/', lang='fr-CA', nom='Québécois', locale='fr_CA'),
    'en': dict(dossier='en/', lang='en', nom='English', locale='en_US'),
    'de': dict(dossier='de/', lang='de', nom='Deutsch', locale='de_DE'),
    'lb': dict(dossier='lb/', lang='lb', nom='Lëtzebuergesch', locale='lb_LU'),
    'vi': dict(dossier='vi/', lang='vi', nom='Tiếng Việt', locale='vi_VN'),
    'zh': dict(dossier='zh/', lang='zh-Hans', nom='中文', locale='zh_CN'),
    'mr': dict(dossier='mr/', lang='mr', nom='मराठी', locale='mr_IN'),
    'kok': dict(dossier='kok/', lang='kok', nom='कोंकणी', locale='kok_IN'),
    'fon': dict(dossier='fon/', lang='fon', nom='Fɔngbè', locale='fon_BJ'),
    'cu': dict(dossier='cu/', lang='es-CU', nom='Cubano', locale='es_CU'),
}


# Les chapitres du rouleau, dans l'ordre de lecture.
MENU = [('index', "L'ouverture"), ('episode-i', 'Installez-vous'), ('episode-ii', 'La nature transformée en culture'), ('episode-iii', 'À la source'),
        ('episode-iv', 'La deuxième vie'), ('le-script', 'Le script'), ('cabinet', 'Le cabinet'), ('constitution', 'La Constitution'), ('contact', 'Déposer une histoire')]
RANGS = {'episode-i': 'I', 'episode-ii': 'II', 'episode-iii': 'III', 'episode-iv': 'IV'}


# La seule ligne de script écrite dans la page. Son empreinte est inscrite dans la politique ci-dessous.
ANIME = "if(!matchMedia('(prefers-reduced-motion:reduce)').matches&&'IntersectionObserver'in window)document.documentElement.classList.add('anime')"

# Ce que le navigateur a le droit de charger, et rien d'autre. GitHub Pages ne laisse pas régler les en-têtes du serveur,
# la politique est donc dans la page. Google n'est joint qu'après accord, YouTube qu'après un clic.
POLITIQUE = '; '.join([
    "default-src 'none'", "base-uri 'none'", "form-action 'none'", "object-src 'none'", 'upgrade-insecure-requests',
    f"script-src 'self' 'sha256-{base64.b64encode(hashlib.sha256(ANIME.encode()).digest()).decode()}' https://www.googletagmanager.com",
    "style-src 'self' 'unsafe-inline'", "font-src 'self'", "manifest-src 'self'",
    "img-src 'self' data: https://www.googletagmanager.com https://*.google-analytics.com",
    "connect-src 'self' https://www.googletagmanager.com https://*.google-analytics.com https://*.google.com",
    'frame-src https://www.youtube-nocookie.com'])


def e(t):
    return html.escape(t, quote=True)


def empreinte(nom):
    return hashlib.sha1((RACINE / nom).read_bytes()).hexdigest()[:8]


# ---------- Les pièces ----------

def dessin(nom, r='', style=''):
    d = DESSINS[nom]
    x, y, l, h = d['v']
    n, sortie = len(d['t']), []
    for i, (gras, trace) in enumerate(d['t']):
        sortie.append(f'<path class="t" pathLength="1" stroke-width="{gras}" style="--d:{i / max(1, n) * 1.5:.2f}s;--l:{.5 + .5 * min(1, len(trace) / 900):.2f}s" d="{trace}"/>')
    for i, (gras, trace) in enumerate(d.get('h', [])):
        sortie.append(f'<path class="h" stroke-width="{gras}" style="--d:{1 + i * .2:.1f}s" d="{trace}"/>')
    lavis = f'<img class="lavis" src="{r}assets/dessins/{nom}.webp" alt="" width="{round(l)}" height="{round(h)}" loading="lazy" decoding="async">' if (RACINE / f'assets/dessins/{nom}.webp').exists() else ''
    return f'<span class="dessin" style="--a:{l}/{h}{";" + style if style else ""}">{lavis}<svg viewBox="{x} {y} {l} {h}" aria-hidden="true" focusable="false">{"".join(sortie)}</svg></span>'


def photo(nom, r='', tailles='(max-width:820px) 90vw, 40vw', classe='', legende=True, presse=False, lien=''):
    p = PHOTOS[nom]
    grand, petit = p['fichiers']
    charge = 'fetchpriority="high"' if presse else 'loading="lazy" decoding="async"'
    image = (f'<img src="{r}assets/photos/{grand[0]}" srcset="{r}assets/photos/{petit[0]} {petit[1]}w, {r}assets/photos/{grand[0]} {grand[1]}w" sizes="{tailles}" '
             f'width="{grand[1]}" height="{grand[2]}" alt="{e(p["alt"])}" {charge}>')
    cadre = f'<span class="peinte-cadre">{image}</span>'
    if lien:
        cadre = f'<a class="peinte-cadre" href="{lien}">{image}</a>'
    texte = ''
    if legende:
        ou = [f'<span>{p["lieu"]}</span>'] if p.get('lieu') else []
        if p.get('annee'):
            ou.append(f'<span translate="no">{p["annee"]}</span>')
        texte = f'<figcaption><b>{p["titre"]}</b><span class="mot">{p["mot"]}</span>' + (f'<span class="ou">{"<i>, </i>".join(ou)}</span>' if ou else '') + '</figcaption>'
    return f'<figure class="peinte{" " + classe if classe else ""}">{cadre}{texte}</figure>'


def duree(s):
    return f'{s // 60}:{s % 60:02d}'


def affiche(ep):
    """L'image d'attente d'une vidéo : une photo, ou une des toiles de l'accueil."""
    if ep['affiche'].startswith('toile/'):
        return f'assets/{ep["affiche"]}-1800.webp', 1800, 1013
    nom, l, h = PHOTOS[ep['affiche']]['fichiers'][0]
    return f'assets/photos/{nom}', l, h


def video(cle, r=''):
    ep = EPISODES[cle]
    image, l, h = affiche(ep)
    cadre = f' style="object-position:{ep["cadre"]}"' if ep.get('cadre') else ''
    adresse = f'https://www.youtube.com/watch?v={ep["video"]}'
    return (f'<div class="video" data-video="{ep["video"]}"><a href="{adresse}" target="_blank" rel="noopener"><img src="{r}{image}" width="{l}" height="{h}"{cadre} alt="" decoding="async">'
            f'<span>Lancer la vidéo, {round(ep["duree"] / 60)} minutes</span></a></div>'
            '<p class="petit sous-video">La vidéo vient de YouTube. Google ne reçoit rien avant ton clic. '
            f'<a href="{CHAINE}" target="_blank" rel="noopener">Voir toute la chaîne YouTube</a></p>')


def sommaire(cle, r=''):
    ep = EPISODES[cle]
    lignes = ''.join(f'<li><a href="https://www.youtube.com/watch?v={ep["video"]}&amp;t={s}s" data-a="{s}" target="_blank" rel="noopener" translate="no">{duree(s)}</a><span>{t}</span></li>' for s, t in ep['chapitres'])
    return f'<ol class="sommaire">{lignes}</ol>'


def quete(r=''):
    sortie = []
    for cle, ep in EPISODES.items():
        suite = '' if ep.get('video') else '<p class="frappe a-venir">La mousse fermente.</p>'
        sortie.append(f'<li class="etape" data-rang="{ep["rang"]}" data-age="{ep["age"]}"><p class="quand"><b translate="no">{ep["n"]}</b><span>{ep["epoque"]}</span></p>'
                      f'<div><h3><a href="{ep["page"]}">{ep["titre"]}</a></h3><p>{ep["resume"]}</p>{suite}</div>{dessin(ep["dessin"], r)}</li>')
    return f'<ol class="quete" data-quete>{"".join(sortie)}</ol>'


def accroches(francais):
    """Les photos du mur. « fr:nom » n'est accrochée que dans le cabinet français."""
    return [n.removeprefix('fr:') for n in lire('cabinet.json') if francais or not n.startswith('fr:')]


def mur(r=''):
    sortie = []
    for nom in accroches(not r):
        nom, _, classe = nom.partition(' ')
        tailles = {'large': '(max-width:820px) 90vw, 52vw', 'petite': '(max-width:820px) 44vw, 22vw', 'moitie': '(max-width:820px) 44vw, 38vw'}.get(classe, '(max-width:820px) 44vw, 30vw')
        sortie.append(f'<li{f" class={chr(34)}{classe}{chr(34)}" if classe else ""} id="{nom}">{photo(nom, r, tailles)}</li>')
    return f'<ul class="mur">{"".join(sortie)}</ul>'


def comptoirs(r=''):
    """Le symbole et l'arbre de chaque lieu dont le site parle la langue."""
    lignes = ''.join(f'<li><span class="embleme">{drapeaux.DRAPEAUX[k]}</span><h3>{lieu}</h3><p>{symbole}</p><p class="frappe">{arbre}</p></li>' for k, lieu, symbole, arbre in drapeaux.SYMBOLES)
    return f'<ul class="comptoirs">{lignes}</ul>'


def oeuvres(nom=''):
    """Les toiles de l'accueil, ou la seule qu'une page demande."""
    return [o for o in OEUVRES if (o['nom'] == nom if nom else not o.get('reservee'))]


def toile(r='', nom=''):
    o = oeuvres(nom)[0]
    fichiers = lambda n: (f'{r}assets/toile/{n}-1800.webp', f'{r}assets/toile/{n}-1000.webp 1000w, {r}assets/toile/{n}-1800.webp 1800w')
    donnees = [dict(o, src=fichiers(o['nom'])[0], srcset=fichiers(o['nom'])[1], traits=f'{r}assets/toile/{o["nom"]}.json') for o in oeuvres(nom)]
    s, ss = fichiers(o['nom'])
    f, g = o['foyer'], o['foyerHaut']
    return (f'<div class="toile" data-toile style="--foyer:{f[0]:.0%} {f[1]:.0%};--foyer-haut:{g[0]:.0%} {g[1]:.0%}"><img src="{s}" srcset="{ss}" sizes="(max-width:820px) 94vw, 62vw" width="1800" height="1013" alt="{e(o["alt"])}" fetchpriority="high">'
            '<canvas class="toile-encre" aria-hidden="true"></canvas><canvas class="toile-couleur" aria-hidden="true"></canvas></div>'
            f'<script type="application/json" id="oeuvres">{json.dumps(donnees, ensure_ascii=False, separators=(",", ":"))}</script>')


def verre():
    return ('<a class="verre" href="#haut" data-verre aria-label="Remplir le verre, retour en haut"><svg viewBox="0 0 34 52" aria-hidden="true" focusable="false"><g class="liquide"><path fill="#e2a33c" d="M6 9h22l-2.4 38.5H8.4z"/></g>'
            '<g class="col"><path fill="#fffdf6" stroke="#1b1714" stroke-width="1" d="M5.6 9.5c.2-3 3.4-3.4 4.6-2 1.2-2.6 5-2.8 6.4-.4 1.6-2.2 5.2-1.8 6 .6 2-1.4 5-.6 5.4 1.8z"/></g>'
            '<path fill="none" stroke="#1b1714" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" d="M4.6 3.2 8 48.4c.1 1 .8 1.6 1.8 1.6h14.4c1 0 1.700-.6 1.800-1.600L29.400 3.200"/></svg></a>')


def adresse(nom, L, k):
    """Le chemin d'une page vers sa sœur dans la langue k, ou vers l'accueil de cette langue."""
    chemin = ('../' if LANGUES[L]['dossier'] else '') + LANGUES[k]['dossier'] + (nom + '.html' if nom != 'index' and nom in PAGES_PAR_LANGUE[k] else '')
    return chemin or './'


def langues(nom, L):
    """Les drapeaux de gurval.com : la même page dans l'autre langue, grisée si elle n'existe pas encore."""
    sortie = []
    for k, l in LANGUES.items():
        if not PAGES_PAR_LANGUE.get(k):
            continue
        corps = f'<span class="hors-vue">{l["nom"]}</span>{drapeaux.DRAPEAUX[k]}'
        attributs = f'class="drapeau" lang="{l["lang"]}" title="{l["nom"]}" translate="no"'
        if k == L:
            sortie.append(f'<span {attributs} aria-current="true">{corps}</span>')
            continue
        if nom not in PAGES_PAR_LANGUE[k] and k not in SEULES:
            attributs = attributs.replace('class="drapeau"', 'class="drapeau absent"')
        sortie.append(f'<a {attributs} hreflang="{l["lang"]}" href="{adresse(nom, L, k)}">{corps}</a>')
    return f'<nav class="langues" aria-label="Langue">{"".join(sortie)}</nav>'


def ancres(p):
    """Le menu d'une version qui tient en une page : ses propres chapitres."""
    return [tuple(x.strip().split(' ', 1)) for x in p['menu'].split('|')]


def rouleau(nom, p):
    if p.get('menu'):
        lignes = ''.join(f'<li><span translate="no"></span><a href="#{a}">{t}</a></li>' for a, t in ancres(p))
        return f'<details class="rouleau" data-rouleau><summary>Chapitres</summary><ol>{lignes}</ol></details>'
    lignes = ''.join(f'<li><span translate="no">{RANGS.get(n, "")}</span><a href="{n}.html"{" aria-current=" + chr(34) + "page" + chr(34) if n == nom else ""}>{t}</a></li>' for n, t in MENU)
    return f'<details class="rouleau" data-rouleau><summary>Chapitres</summary><ol>{lignes}</ol></details>'


def pied(nom, L, r, p):
    liens = lambda L: ''.join(f'<li><a href="{a}"{" target=" + chr(34) + "_blank" + chr(34) + " rel=" + chr(34) + "noopener" + chr(34) if a.startswith("http") else ""}>{t}</a></li>' for a, t in L)
    mots = [f'<a href="{adresse(nom, L, k)}" lang="{l["lang"]}" hreflang="{l["lang"]}">{l["nom"]}</a>' if k != L else f'<span aria-current="true">{l["nom"]}</span>' for k, l in LANGUES.items() if PAGES_PAR_LANGUE.get(k)]
    if p.get('menu'):
        moitie = [(f'#{a}', t) for a, t in ancres(p)]
        colonnes = (f'<ul>{liens(moitie[:3])}</ul><ul>{liens(moitie[3:])}</ul>'
                    f'<ul>{liens([(CHAINE, "La chaîne YouTube, en français"), ("https://gurval.com/", "gurval.com"), ("mentions-legales.html", "Mentions, vie privée, cookies")])}<li><button type="button" data-gerer-cookies>Gérer les cookies</button></li></ul></div>')
        sante = "<p class=\"sante\">L'abus d'alcool est dangereux pour la santé, à consommer avec modération. Fumer tue.</p></footer>"
        return ('<footer class="pied"><div class="pied-grille"><div><strong translate="no">Autour d\'une mousse</strong><p>Pour celles et ceux qui pensent encore quand les réponses deviennent floues.</p></div>'
                f'{colonnes}<p class="langues-mots" translate="no">{" · ".join(mots)}</p>{sante}')
    return ('<footer class="pied"><div class="pied-grille">'
            '<div><strong translate="no">Autour d\'une mousse</strong><p>Pour celles et ceux qui pensent encore quand les réponses deviennent floues.</p></div>'
            f'<ul>{liens([("episode-i.html", "Épisode I"), ("episode-ii.html", "Épisode II"), ("episode-iii.html", "Épisode III"), ("episode-iv.html", "Épisode IV")])}</ul>'
            f'<ul>{liens([("le-script.html", "Le script"), ("cabinet.html", "Le cabinet"), ("constitution.html", "La Constitution"), ("contact.html", "Déposer une histoire")])}</ul>'
            f'<ul>{liens([(CHAINE, "La chaîne YouTube"), ("https://gurval.com/", "gurval.com"), ("mentions-legales.html", "Mentions, vie privée, cookies")])}<li><button type="button" data-gerer-cookies>Gérer les cookies</button></li></ul></div>'
            f'<p class="langues-mots" translate="no">{" · ".join(mots)}</p>'
            "<p class=\"sante\">L'abus d'alcool est dangereux pour la santé, à consommer avec modération.</p></footer>")


# ---------- La langue ----------

BLOCS = {'p', 'h1', 'h2', 'h3', 'li', 'dt', 'dd', 'figcaption', 'summary', 'button', 'title', 'pre', 'b', 'strong', 'span', 'a', 'footer', 'legend', 'label', 'em', 'i', 'br', 'time', 'cite'}
UNITES = {'p', 'h1', 'h2', 'h3', 'li', 'dt', 'dd', 'figcaption', 'summary', 'button', 'title', 'pre', 'footer', 'strong', 'b'}
FILS = {'em', 'i', 'a', 'span', 'br', 'time', 'cite', 'b', 'strong'}
VIDES = {'img', 'br', 'meta', 'link', 'input', 'hr', 'path', 'circle', 'rect', 'source'}
ATTRIBUTS = {'alt', 'title', 'aria-label', 'data-objet', 'data-phases', 'data-copie'}
MOTS = re.compile(r'[^\W\d_]{2,}')


SUITE_UN = re.compile(r'(<(?:a|span)\b[^>]*>)([^<]+)(</(?:a|span)>)')
SUITE = re.compile(f'(?:{SUITE_UN.pattern})+')


class Arbre(HTMLParser):
    """Un petit arbre HTML, juste assez pour trouver les phrases et les remettre à leur place."""

    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.racine = self.ici = ['', [], [], None]  # nom, attributs, enfants, parent
        self.feed(source)
        self.close()

    def _ajoute(self, x):
        self.ici[2].append(x)

    def handle_starttag(self, nom, a):
        n = [nom, a, [], self.ici]
        self._ajoute(n)
        if nom not in VIDES:
            self.ici = n

    def handle_startendtag(self, nom, a):
        self._ajoute([nom, a, [], self.ici])

    def handle_endtag(self, nom):
        n = self.ici
        while n[3] is not None and n[0] != nom:
            n = n[3]
        if n[3] is None:
            raise SystemExit(f'Balise fermée sans être ouverte : {nom}, ligne {self.getpos()[0]}')
        if n is not self.ici:
            raise SystemExit(f'Balise mal fermée : {self.ici[0]} fermée par {nom}, ligne {self.getpos()[0]}')
        self.ici = n[3]

    def handle_data(self, t): self._ajoute(t)
    def handle_entityref(self, n): self._ajoute(f'&{n};')
    def handle_charref(self, n): self._ajoute(f'&#{n};')
    def handle_comment(self, t): self._ajoute(f'<!--{t}-->')
    def handle_decl(self, t): self._ajoute(f'<!{t}>')


def ecrit(n):
    if isinstance(n, str):
        return n
    nom, a, enfants, _ = n
    dedans = ''.join(map(ecrit, enfants))
    if not nom:
        return dedans
    att = ''.join(f' {k}' if v is None else f' {k}="{e(v) if "&" in v or chr(34) in v or "<" in v else v}"' for k, v in a)
    if nom in ('path', 'circle', 'rect'):
        return f'<{nom}{att}/>'
    return f'<{nom}{att}>' if nom in VIDES else f'<{nom}{att}>{dedans}</{nom}>'


def feuille_de_texte(n):
    """Vrai si ce bloc ne contient que du texte et des balises de fil : c'est une phrase à traduire d'un seul tenant."""
    return all(isinstance(x, str) or (x[0] in FILS and not any(k == 'translate' for k, _ in x[1]) and x[0] not in ('b',) and feuille_de_texte(x)) for x in n[2])


def serre(t):
    return re.sub(r'\s+', ' ', t).strip()


def traduit(source, dico, manque):
    """Remplace chaque phrase française par sa traduction. Ce qui manque est noté, et laissé en français."""
    arbre = Arbre(source)

    def cherche(t):
        cle = serre(lettres.ferme(t))
        if not MOTS.search(re.sub(r'<[^>]+>|&\w+;', '', cle)):
            return t
        if cle in dico:
            return lettres.ouvre(dico[cle]) if 'class="blanc"' in t else dico[cle]
        if '&#x27;' in cle or '&quot;' in cle:  # la même phrase, écrite dans un attribut
            return e(cherche(html.unescape(cle)))
        if 'class="blanc"' not in t and SUITE.fullmatch(cle):  # des liens ou des bouts côte à côte, traduits un par un
            return SUITE_UN.sub(lambda m: m[1] + cherche(m[2]) + m[3], cle)
        manque.setdefault(cle, None)
        return t

    def visite(n):
        if isinstance(n, str) or n[0] in ('style', 'svg'):
            return
        nom, a = n[0], n[1]
        d = dict(a)
        if d.get('translate') == 'no':
            return
        for i, (k, v) in enumerate(a):
            if v and (k in ATTRIBUTS or (nom == 'meta' and k == 'content' and (d.get('name') in ('description', 'twitter:title', 'twitter:description') or d.get('property') in ('og:title', 'og:description', 'og:image:alt')))):
                a[i] = (k, cherche(v))
        if nom == 'script':
            if d.get('type') in ('application/json', 'application/ld+json'):
                n[2] = [json.dumps(donnees(json.loads(''.join(n[2]))), ensure_ascii=False, separators=(',', ':'))]
            return
        if (nom in UNITES or nom in FILS) and n[2] and feuille_de_texte(n):
            texte = ''.join(map(ecrit, n[2]))
            if nom == 'pre':
                cle = texte.strip()
                if cle in dico:
                    n[2] = [dico[cle]]
                else:
                    manque.setdefault(cle, None)
            else:
                n[2] = [cherche(texte)]
            return
        for x in n[2]:
            visite(x)

    def donnees(x, k=''):
        if isinstance(x, dict):
            return {q: donnees(v, q) for q, v in x.items()}
        if isinstance(x, list):
            return [donnees(v, k) for v in x]
        if isinstance(x, str) and k in ('name', 'description', 'caption', 'alt', 'phrase', 'headline', 'alternateName', 'jobTitle') and not x.startswith('http'):
            return html.unescape(cherche(e(x))) if x not in PROPRES else x
        return x

    visite(arbre.racine)
    return ecrit(arbre.racine)


PROPRES = {'Guru Bhai', 'Hale', "Autour d'une mousse", 'Alexperiences', 'YouTube'}


def typo(t, L):
    """L'apostrophe courbe partout, les espaces insécables en français. Au Québec, pas d'espace devant ; ! et ?"""
    morceaux = re.split(r'(<script.*?</script>|<style.*?</style>|<[^>]+>)', t, flags=re.S)
    for i, m in enumerate(morceaux):
        if m.startswith('<'):
            continue
        m = m.replace("'", '’')
        if L in ('fr', 'qc'):
            m = re.sub(r' ([?!;])', r'\1' if L == 'qc' else '\u00a0\\1', m)
            m = m.replace('« ', '«\u00a0').replace(' »', '\u00a0»').replace(' :', '\u00a0:')
        morceaux[i] = m
    return ''.join(morceaux)


# ---------- Les pages ----------

def charge_pages(dossier='pages'):
    pages = {}
    for f in sorted((ICI / dossier).glob('*.html')):
        entete, corps = f.read_text('utf8').split('\n---\n', 1)
        pages[f.stem] = dict(l.split(' = ', 1) for l in entete.strip().splitlines()) | {'corps': corps}
    return pages


# Ce qui n'existe que dans la page française, entre {{fr}} et {{/fr}} : rien à traduire ailleurs.
SEUL_FR = re.compile(r'\{\{fr\}\}(.*?)\{\{/fr\}\}', re.S)
PIECE = re.compile(r'\{\{(\w+)(?:\s+([^}]*))?\}\}')
OPTIONS = lambda mots: {k: {'non': False, 'oui': True}.get(v, v) for k, v in (m.split('=', 1) for m in mots)}


def pose(nom, corps, r):
    def une(m):
        quoi, reste = m[1], (m[2] or '').strip()
        mots = reste.split('|')
        if quoi == 'r': return r
        if quoi == 'chaine': return CHAINE
        if quoi == 'dessin': return dessin(mots[0], r, mots[1] if len(mots) > 1 else '')
        if quoi == 'photo': return photo(mots[0], r, **OPTIONS(mots[1:]))
        if quoi == 'lettre': return lettres.bloc(nom, reste)
        if quoi == 'video': return video(reste, r)
        if quoi == 'sommaire': return sommaire(reste, r)
        if quoi == 'toile': return toile(r, reste)
        if quoi in ('quete', 'mur', 'comptoirs'): return globals()[quoi](r)
        raise SystemExit(f'Pièce inconnue dans {nom} : {quoi}')
    return PIECE.sub(une, corps)


def donnees_structurees(nom, p, url, L):
    perso = {'@type': 'Person', '@id': SITE + '#guru-bhai', 'name': 'Guru Bhai', 'url': 'https://gurval.com/', 'sameAs': ['https://medium.com/@cgurval', 'https://www.linkedin.com/in/gurvalcorneille/']}
    hale = {'@type': 'Person', '@id': SITE + '#hale', 'name': 'Hale', 'sameAs': [CHAINE]}
    g = [{'@type': 'WebSite', '@id': SITE + '#site', 'url': SITE, 'name': "Autour d'une mousse", 'description': 'Un podcast filmé autour d\'une bière et d\'une question.', 'inLanguage': [l['lang'] for k, l in LANGUES.items() if PAGES_PAR_LANGUE.get(k)], 'publisher': {'@id': SITE + '#guru-bhai'}},
         perso, hale,
         {'@type': {'contact': 'ContactPage', 'cabinet': 'CollectionPage'}.get(nom, 'WebPage'), '@id': url + '#page', 'url': url, 'name': p['titre'], 'description': p['description'], 'inLanguage': LANGUES[L]['lang'], 'isPartOf': {'@id': SITE + '#site'}, 'dateModified': MAJ}]
    serie = {'@type': 'PodcastSeries', '@id': SITE + '#serie', 'name': "Autour d'une mousse", 'url': SITE, 'webFeed': None, 'author': [{'@id': SITE + '#guru-bhai'}, {'@id': SITE + '#hale'}], 'sameAs': [CHAINE], 'inLanguage': 'fr'}
    serie.pop('webFeed')
    if nom == 'index':
        g.append(serie)
    if nom != 'index':
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': "Autour d'une mousse", 'item': SITE + LANGUES[L]['dossier']}, {'@type': 'ListItem', 'position': 2, 'name': p['court'], 'item': url}]})
    cle = nom[8:] if nom.startswith('episode-') else ''
    if cle:
        ep = EPISODES[cle]
        debuts = [s for s, _ in ep['chapitres']] + [ep['duree']]
        g.append({'@type': 'VideoObject', '@id': url + '#video', 'name': ep['nomVideo'], 'description': ep['resume'], 'thumbnailUrl': [SITE + affiche(ep)[0]], 'uploadDate': ep['sortie'] + 'T12:00:00+01:00', 'duration': f'PT{ep["duree"] // 60}M{ep["duree"] % 60}S', 'inLanguage': 'fr',
                  'embedUrl': f'https://www.youtube.com/embed/{ep["video"]}', 'publisher': {'@id': SITE + '#hale'},
                  'hasPart': [{'@type': 'Clip', 'name': t, 'startOffset': s, 'endOffset': debuts[i + 1], 'url': f'https://www.youtube.com/watch?v={ep["video"]}&t={s}s'} for i, (s, t) in enumerate(ep['chapitres']) if debuts[i + 1] > s]})
        g.append(serie)
        g.append({'@type': 'PodcastEpisode', '@id': url + '#episode', 'name': ep['titre'], 'url': url, 'description': ep['resume'], 'datePublished': ep['sortie'], 'episodeNumber': ep['rang'], 'timeRequired': f'PT{round(ep["duree"] / 60)}M', 'associatedMedia': {'@id': url + '#video'}, 'partOfSeries': {'@id': SITE + '#serie'}, 'actor': [{'@id': SITE + '#guru-bhai'}, {'@id': SITE + '#hale'}]})
    vues = PIECE.findall(p['corps'])
    noms = [reste.split('|')[0].strip() for quoi, reste in vues if quoi == 'photo'] + ([x.split()[0] for x in accroches(L == 'fr')] if any(q == 'mur' for q, _ in vues) else [])
    for n in dict.fromkeys(noms):
        ph = PHOTOS[n]
        # Sur certaines photos, c'est lui qu'on voit : on ne le dit pas auteur de l'image tant qu'on ne sait pas qui l'a prise.
        droits = {'creditText': "Autour d'une mousse", 'copyrightNotice': "© Autour d'une mousse, tous droits réservés"} if ph.get('auteur') == 'à préciser' else {
            'creator': {'@id': SITE + '#guru-bhai'}, 'creditText': 'Guru Bhai, autourdunemousse.fr', 'copyrightNotice': '© Gurval C., tous droits réservés'}
        g.append({'@type': 'ImageObject', 'contentUrl': SITE + 'assets/photos/' + ph['fichiers'][0][0], 'name': ph['titre'], 'caption': ph['alt'], 'width': ph['fichiers'][0][1], 'height': ph['fichiers'][0][2], **droits, 'acquireLicensePage': SITE + 'mentions-legales.html', 'license': SITE + 'mentions-legales.html'})
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':'))


def compose(nom, L):
    """Une page entière en français, avec les chemins et les liens de la langue demandée."""
    p, l = dict(pages_de(L)[nom]), LANGUES[L]
    if L == 'fr' and p.get('titre-fr'):
        p['titre'] = p['titre-fr']
    r = '../' if l['dossier'] else ''
    fichier = '' if nom == 'index' else nom + '.html'
    url = SITE + l['dossier'] + fichier
    p['corps'] = SEUL_FR.sub(lambda m: m[1] if L == 'fr' else '', p['corps'])
    corps = pose(nom, p['corps'], r)
    ou = [k for k in LANGUES if nom in PAGES_PAR_LANGUE.get(k, ())]
    autres = ''.join(f'<link rel="alternate" hreflang="{LANGUES[k]["lang"]}" href="{SITE}{LANGUES[k]["dossier"]}{fichier}">' for k in ou if len(ou) > 1) + (f'<link rel="alternate" hreflang="x-default" href="{SITE}{fichier}">' if len(ou) > 1 else '')
    partage = SITE + 'assets/partage.jpg'
    peint = 'data-toile' in corps or 'class="peinte' in corps
    robots = '<meta name="robots" content="noindex">' if p.get('cache') else ''
    polices = ''.join(f'<link rel="preload" href="{r}assets/polices/{f}" as="font" type="font/woff2" crossorigin>' for f in POLICES[L])
    actif = lambda n: ' aria-current="page"' if n == nom else ''
    entete = (f'<header class="entete"><a class="enseigne" href="{"./" if nom != "index" else "#haut"}" translate="no">Autour d\'une mousse</a><nav aria-label="Pages principales">'
              + (''.join(f'<a href="#{a}">{t}</a>' for a, t in ancres(p) if a not in ('espuma', 'ceiba')) + '</nav></header>' if p.get('menu') else
              f'<a href="{"" if nom == "index" else "index.html"}#la-quete">La quête</a><a href="le-script.html"{actif("le-script")}>Le script</a><a href="cabinet.html"{actif("cabinet")}>Le cabinet</a><a href="constitution.html"{actif("constitution")}>La Constitution</a></nav></header>'))
    return (f'<!DOCTYPE html>\n<html lang="{l["lang"]}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<meta http-equiv="Content-Security-Policy" content="{POLITIQUE}">\n<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="tdm-reservation" content="1"><meta name="tdm-policy" content="{SITE}mentions-legales.html#droits">\n'
            f'<title>{p["titre"]}</title>\n<meta name="description" content="{e(p["description"])}">\n{robots}<link rel="canonical" href="{url}">\n{autres}\n'
            f'<meta property="og:type" content="{"article" if nom.startswith("episode") else "website"}"><meta property="og:site_name" content="Autour d\'une mousse"><meta property="og:locale" content="{l["locale"]}">'
            f'<meta property="og:title" content="{e(p["titre"])}"><meta property="og:description" content="{e(p["description"])}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{partage}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(oeuvres()[0]["alt"])}"><meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="color-scheme" content="light dark"><meta name="theme-color" content="#fdfdfb" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#1b1714" media="(prefers-color-scheme: dark)"><link rel="icon" href="{r}favicon.svg" type="image/svg+xml"><link rel="icon" href="{r}favicon.webp" type="image/webp" sizes="any"><link rel="apple-touch-icon" href="{r}assets/icone-180.png">\n'
            f'{polices}\n<link rel="stylesheet" href="{r}styles.css?v={empreinte("styles.css")}">\n'
            f'<script>{ANIME}</script>\n'
            f'<script type="application/ld+json">{donnees_structurees(nom, p, url, L)}</script>\n</head>\n<body id="haut" class="{p.get("classe", "")}">\n'
            f'<a class="saut" href="#contenu">Aller au texte</a>\n{entete}\n{langues(nom, L)}\n<main id="contenu">\n{corps.strip()}\n</main>\n{pied(nom, L, r, p)}\n{rouleau(nom, p)}\n{verre()}\n'
            f'<script src="{r}scripts.js?v={empreinte("scripts.js")}" defer></script>\n' + (f'<script src="{r}assets/toile.js?v={empreinte("assets/toile.js")}" defer></script>\n' if peint else '')
            + f'<script src="{r}consentement.js?v={empreinte("consentement.js")}" defer></script>\n</body>\n</html>\n')


POLICES = {
    **{k: ['grenze-gotisch.woff2', 'grenze-400.woff2', 'moretti-du-gendarme.woff2'] for k in ('fr', 'qc', 'en', 'de', 'lb')},
    'fon': ['livre-du-benin.woff2', 'grenze-gotisch.woff2', 'moretti-du-gendarme.woff2', 'moretti-du-gendarme-fon.woff2'],
    'mr': ['jaini-titres.woff2', 'tiro-devanagari.woff2', 'grenze-gotisch.woff2'], 'kok': ['jaini-titres.woff2', 'tiro-devanagari.woff2', 'grenze-gotisch.woff2'],
    'cu': ['grenze-gotisch.woff2', 'grenze-400.woff2', 'moretti-du-gendarme.woff2', 'moretti-du-gendarme-fon.woff2'],
    'vi': ['grenze-gotisch.woff2', 'grenze-gotisch-vi.woff2', 'grenze-400.woff2', 'grenze-vi.woff2', 'xanh-mono.woff2'], 'zh': ['ma-shan-zheng-titres.woff2', 'grenze-gotisch.woff2'],
}


# Le québécois part du français, son dictionnaire ne contient que ce qui change.
PARTIELLES = {'qc': None}

# Cuba tient en une seule page, écrite pour elle dans _atelier/pages/cu/. Son drapeau y mène depuis tout le site, jamais grisé.
SEULES = {'cu': charge_pages('pages/cu')}


def pages_de(L):
    return SEULES.get(L) or PAGES


def manques(L, noms=None):
    """Ce qui reste à traduire. Le québécois part du français, son dictionnaire ne contient que ce qui change."""
    if L in PARTIELLES:
        return [n for n in noms or PAGES if PARTIELLES[L] and n not in PARTIELLES[L]]
    dico, manque = DICOS[L], {}
    for nom in noms or pages_de(L):
        traduit(compose(nom, L), dico, manque)
    return list(manque)


def plan():
    lignes = []
    for nom, p in PAGES.items():
        if p.get('cache'):
            continue
        fichier = '' if nom == 'index' else nom + '.html'
        ou = [k for k in LANGUES if nom in PAGES_PAR_LANGUE.get(k, ())]
        vues = PIECE.findall(p['corps'])
        noms = [x.split('|')[0].strip() for q, x in vues if q == 'photo'] + ([x.split()[0] for x in accroches(True)] if any(q == 'mur' for q, _ in vues) else [])
        images = ''.join(f'<image:image><image:loc>{SITE}assets/photos/{PHOTOS[n]["fichiers"][0][0]}</image:loc></image:image>' for n in dict.fromkeys(noms))
        for k in ou:
            autres = ''.join(f'<xhtml:link rel="alternate" hreflang="{LANGUES[a]["lang"]}" href="{SITE}{LANGUES[a]["dossier"]}{fichier}"/>' for a in ou) if len(ou) > 1 else ''
            lignes.append(f'<url><loc>{SITE}{LANGUES[k]["dossier"]}{fichier}</loc><lastmod>{MAJ}</lastmod>{autres}{images if k == "fr" else ""}</url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + '\n'.join(lignes) + '\n</urlset>\n')


# Les adresses de l'ancien site, avant ce dépôt.
ANCIENNES = {'autour-dune-mousse-episode-ii': 'episode-ii', 'autour-dune-mousse-a-la-source-episode-3': 'episode-iii'}


def renvoi(vers):
    url = f'{SITE}{vers}.html'
    return f'<!DOCTYPE html>\n<html lang="fr"><head><meta charset="utf-8"><title>Autour d\'une mousse</title><link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0;url={vers}.html"></head><body><p><a href="{vers}.html">Cette page a changé d\'adresse.</a></p></body></html>\n'


def llms():
    """Le site en quelques lignes, pour une IA à qui un lecteur le demande."""
    lignes = ''.join(f'- [{p["titre"]}]({SITE}{"" if n == "index" else n + ".html"}): {p["description"]}\n' for n, p in ((n, PAGES[n]) for n, _ in MENU + [('mentions-legales', '')]))
    langues = ', '.join(f'{LANGUES[k]["nom"]} ({SITE}{LANGUES[k]["dossier"]})' for k in LANGUES if PAGES_PAR_LANGUE.get(k))
    return ("# Autour d'une mousse\n\n> Un podcast filmé autour d'une bière et d'une question, par Guru Bhai et Hale. Des brasseurs, des lieux, un script tapé à la machine à écrire, un cabinet de photos, et des histoires à transmettre.\n\n"
            f"Guru Bhai écrit aussi sur https://gurval.com/. Les épisodes sont sur la chaîne YouTube Alexperiences, {CHAINE}. Pour écrire, c@gurval.com. Le site se lit en {langues}.\n\n"
            "Les textes et les photos sont protégés. Les lire pour un lecteur, oui. Les reproduire ou s'entraîner dessus, non.\n\n## Pages\n" + lignes + '\n## Épisodes\n'
            + ''.join(f'- Épisode {ep["n"]}, {ep["titre"]}, mis en ligne le {ep["sortie"]}, {round(ep["duree"] / 60)} minutes, https://www.youtube.com/watch?v={ep["video"]}\n' for ep in EPISODES.values() if ep.get('video')))


PAGES = charge_pages()
DICOS = {k: (lire(f'langues/{k}.json') if (ICI / f'langues/{k}.json').exists() else {}) for k in LANGUES if k != 'fr'}
PAGES_PAR_LANGUE = {'fr': list(PAGES)}


def mesure_les_langues():
    """Une page existe dans une langue quand aucune phrase n'y manque."""
    for L, dico in DICOS.items():
        if dico:
            PAGES_PAR_LANGUE[L] = [n for n in pages_de(L) if not manques(L, [n])]


def liens_vers_le_francais(t, L):
    """Dans une langue, un lien vers une page qui n'y est pas encore traduite mène à la page française."""
    def une(m):
        nom = m[1]
        return m[0] if nom in PAGES_PAR_LANGUE[L] or nom not in PAGES else f'href="../{nom}.html{m[2]}" hreflang="fr"'
    return re.sub(r'href="([\w-]+)\.html([^"]*)"', une, t)


def depuis_la_racine(t):
    """GitHub sert la page 404 à l'adresse demandée, à n'importe quelle profondeur. Ses chemins partent donc tous de la racine."""
    return re.sub(r'\b(href|src)="(?!https?:|mailto:|data:|#|/)(?:\./)?([^"]*)"', r'\1="/\2"', t)


def main():
    if sys.argv[1:2] == ['manque']:
        noms = sys.argv[3:] or None
        for i, t in enumerate(manques(sys.argv[2], noms), 1):
            print(f'{i}\t{t!r}' if '\n' in t else f'{i}\t{t}')
        return
    if sys.argv[1:2] == ['verse']:
        L, f, noms = sys.argv[2], sys.argv[3], sys.argv[4:] or None
        attendues, dico = manques(L, noms), DICOS[L]
        for ligne in pathlib.Path(f).read_text('utf8').splitlines():
            if '\t' in ligne:
                n, t = ligne.split('\t', 1)
                dico[attendues[int(n) - 1]] = t.replace('\\n', '\n').strip()
        (ICI / f'langues/{L}.json').write_text(json.dumps(dico, ensure_ascii=False, indent=0), 'utf8')
        print(f'{L} : {len(dico)} phrases, il en manque {len(manques(L, noms))}')
        return
    mesure_les_langues()
    mesure_les_langues()
    for L, noms in PAGES_PAR_LANGUE.items():
        dossier = RACINE / LANGUES[L]['dossier']
        dossier.mkdir(exist_ok=True)
        for nom in noms:
            t = compose(nom, L)
            if L != 'fr':
                t = liens_vers_le_francais(traduit(t, DICOS[L], {}), L)
            else:
                Arbre(t)  # vérifie que toutes les balises se ferment
                if nom == '404':
                    t = depuis_la_racine(t)
            url = SITE + LANGUES[L]['dossier'] + ('' if nom == 'index' else nom + '.html')
            (dossier / f'{nom}.html').write_text(typo(lettres.remplit(t, url), L), 'utf8')
        print(f'{L:4}{len(noms)} pages')
    (RACINE / 'sitemap.xml').write_text(plan(), 'utf8')
    (RACINE / 'llms.txt').write_text(llms(), 'utf8')
    for ancienne, vers in ANCIENNES.items():
        (RACINE / f'{ancienne}.html').write_text(renvoi(vers), 'utf8')


if __name__ == '__main__':
    main()
