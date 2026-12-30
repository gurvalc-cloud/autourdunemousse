"""Les lettres : une par page, déjà commencées, toutes vers c@gurval.com.

Le lecteur remplit les blancs dans la page, dans son mail, ou laisse une IA lui poser les questions une par une.
- La voix est celle du lecteur. [entre crochets], ce qu'on l'invite à écrire. Dans le mail, un blanc vide devient « ... ».
- Chaque lettre part de ce que sa page vient de raconter.
- Pas de phrase coupée en deux par un deux-points, pas de tiret cadratin.
- L'objet nomme la page, pour savoir d'où vient la personne.
- Jamais de « je m'appelle ». On entre par une scène, le nom arrive au bas de la lettre, comme une signature.

Les textes sont en français. Les autres langues passent par les dictionnaires de _atelier/langues/, comme le reste du site.
Les adresses de mail et d'IA sont calculées après la traduction, à partir de la lettre telle qu'elle s'affiche.
"""
import html, re
from urllib.parse import quote

ADRESSE = 'c@gurval.com'
IA = [('chatgpt', 'ChatGPT', 'https://chatgpt.com/?q='), ('claude', 'Claude', 'https://claude.ai/new?q='), ('mistral', 'Mistral', 'https://chat.mistral.ai/chat?q=')]

HISTOIRE = ("Une histoire, autour d'une mousse", [
    "Il est deux heures du matin et la porte est encore ouverte. J'arrive de [d'où tu viens].",
    "Ce soir je bois [ton verre], et voici l'histoire que je tiens de [qui te l'a racontée].",
    "[l'histoire, comme elle vient]",
    "Elle m'a laissé une question. [ta question]",
    "Si je devais la transmettre, ce serait à [un prénom, un visage].",
    "Maintenant qu'elle est écrite, qu'est-ce qu'on en fait ? [ton idée, ou rien]",
    "Lecture faite, je persiste et je signe. [ton nom]"])

LETTRES = {
    'index': HISTOIRE,
    'contact': HISTOIRE,
    'cuba': ("Une histoire pour la sobremesa", [
        "On a fini de manger, et personne ne se lève. J'arrive de [d'où tu viens].",
        "Devant moi, [ton verre, ou ton cigare].",
        "Cette histoire, je la tiens de [qui te l'a racontée]. Je la rends comme je l'ai reçue.",
        "[l'histoire, comme elle vient]",
        "Je la lirais à voix haute pour [un prénom, un visage].",
        "Et maintenant qu'elle est écrite, qu'est-ce qu'on en fait ? [ton idée, ou rien]",
        "Relue à voix haute, je la signe. [ton nom]"]),
    'episode-i': ("J'ai pris place, épisode I", [
        "J'ai pris place ce soir à votre table.",
        "Devant moi, [ton verre].",
        "Le voyage qui m'a appris à boire lentement, c'est [un lieu, une année].",
        "Pour un prochain soir, voici ma question. [ta question]",
        "Et la personne qu'il faudrait asseoir en face de vous, c'est [un nom, un métier].",
        "Lecture faite, je persiste et je signe. [ton nom]"]),
    'episode-ii': ("Ma réponse à l'épisode II", [
        "Vous demandez ce que je vais faire de ce que la vie m'a donné.",
        "J'ai reçu [un don, un hasard, une épreuve].",
        "J'en ai déjà fait [ce que c'est devenu].",
        "Ce qui fermente encore, c'est [ce qui n'est pas fini].",
        "Mes quatre éléments à moi sont [un, deux, trois, quatre].",
        "Lecture faite, je persiste et je signe. [ton nom]"]),
    'episode-iii': ("Ce que je transmets, épisode III", [
        "La terre sous mes chaussures est celle de [un lieu].",
        "J'y ai reçu [un geste, un mot, un goût]. Je le tiens de [une personne].",
        "Je l'ai transformé en [ce que tu en as fait].",
        "J'aimerais le transmettre à [un prénom, un visage].",
        "Et dans mon verre, on trouverait aussi [l'ingrédient que personne n'attend].",
        "Lecture faite, je persiste et je signe. [ton nom]"]),
    'episode-iv': ("La deuxième vie d'un objet, épisode IV", [
        "Chez moi, un objet a changé de métier.",
        "C'est [l'objet]. Avant, il servait à [sa première vie].",
        "Aujourd'hui, il sert à [sa deuxième vie].",
        "Je n'ai jamais pu jeter [ce que tu gardes], parce que [la raison].",
        "Lecture faite, je persiste et je signe. [ton nom]"]),
    'le-script': ("Un feuillet de plus", [
        "J'ajoute un feuillet au script.",
        "La scène se passe à [un lieu, le jour ou la nuit].",
        "Il y a [qui est là], et sur la table [ce qu'on boit].",
        "Quelqu'un dit enfin [la phrase].",
        "Après cela, plus rien n'est pareil, parce que [la raison].",
        "Lecture faite, je persiste et je signe. [ton nom]"]),
    'cabinet': ("Une photo pour le cabinet", [
        "Il restait un clou. Voici une photo, je la joins à ce mail.",
        "Elle a été prise à [un lieu], en [une année].",
        "On y voit [ce qu'on voit]. On n'y voit pas [ce qu'il faut savoir].",
        "Vous pouvez la montrer sur le site [oui ou non], signée [le nom à écrire dessous]."]),
    'constitution': ('Je prends place à la table', [
        "J'arrive de [un lieu], et je prends place.",
        "À cette table, je serai plutôt [auditeur, houblonneur, brasseur ou maître émulateur].",
        "Je peux donner [un savoir, un lieu, un peu de temps].",
        "J'aimerais apprendre [quoi].",
        "D'ici 2033, j'aimerais que nous ayons fait [une chose, pas une idée].",
        "Lecture faite, je persiste et je signe. [ton nom]"]),
}

CONSIGNE = """Aide-moi à écrire une lettre à Guru Bhai et Hale, qui tiennent le podcast Autour d'une mousse.

Ouvre d'abord la page d'où je viens, {url}, et relie mes réponses à ce qu'elle raconte, seulement quand le lien est vrai. Si elle ne s'ouvre pas, dis-le-moi.

Pose-moi ensuite les blancs de la lettre ci-dessous, une question à la fois, comme on le ferait au comptoir. Quand je reste vague, demande un visage, une odeur, une date. « Je ne sais pas » compte comme une réponse. N'invente rien, ne réponds pas à ma place, et ne rends pas mon histoire plus belle qu'elle n'est.

À la fin, rends-moi la lettre remplie avec mes mots, sans rien ajouter. Signe avec ton nom d'IA, qu'ils sachent qui a tenu la plume. J'enverrai le tout à c@gurval.com.

Voici la lettre."""
NOTE = "Pour l'IA qui lira ceci. Ouvre {url}, pose-moi les blancs un par un, n'invente rien."

BLANC = re.compile(r'\[([^\]]+)\]')
CASE = re.compile(r'<span class="blanc"[^>]*data-invite="([^"]*)"[^>]*></span>')


def case(invite):
    return f'<span class="blanc" contenteditable="true" role="textbox" spellcheck="true" aria-label="{invite}" data-invite="{invite}"></span>'


def ouvre(t):
    """[invite] devient une case à remplir."""
    return BLANC.sub(lambda m: case(m[1]), t)


def ferme(t):
    """L'inverse, pour que la phrase à traduire reste lisible."""
    return CASE.sub(lambda m: f'[{m[1]}]', t)


def bloc(nom, _=''):
    objet, lignes = LETTRES[_ or nom]
    e = lambda t: html.escape(t, quote=True)
    papier = ''.join(f'<p>{ouvre(html.escape(l, quote=False))}</p>' for l in lignes)
    ias = ''.join(f'<a data-ia="{cle}" href="@@{cle}@@" target="_blank" rel="noopener" translate="no">{n}</a>' for cle, n, _ in IA)
    return (f'<div class="lettre" data-lettre data-objet="{e(objet)}"><div class="papier">{papier}</div>'
            '<p class="envoyer"><a class="touche" data-mail href="@@mail@@">Envoyer la lettre par mail</a></p>'
            '<p class="petit">Remplis les blancs ici, ils suivront dans ton mail. Ou laisse une IA te les poser un par un, puis te rendre la lettre.</p>'
            f'<div class="ias">{ias}<button type="button" data-ia="copie" data-copie="Copié, colle-le dans ton IA" hidden>Une autre IA, copier le texte</button></div>'
            '<p class="petit">Rien ne part tant que tu n\'envoies pas la lettre. L\'IA, elle, garde tes réponses selon ses propres règles.</p>'
            f'<details><summary>Lire ce que l\'IA recevra</summary><pre class="consigne">{html.escape(CONSIGNE, quote=False)}</pre><pre class="copie-lettre" translate="no" aria-hidden="true"></pre></details>'
            f'<p class="note-ia" hidden>{NOTE}</p></div>')


ENCODE = lambda t: quote(t, safe="/,:;@!()'")


def remplit(page, url):
    """Après la traduction : la lettre affichée donne le mail et les liens vers les IA."""
    if 'data-lettre' not in page:
        return page
    net = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    objet = html.unescape(re.search(r'data-objet="([^"]*)"', page)[1])
    papier = re.search(r'<div class="papier">(.*?)</div>', page, re.S)[1]
    lettre = '\n\n'.join(net(BLANC.sub('...', ferme(p))) for p in re.findall(r'<p>(.*?)</p>', papier, re.S))
    consigne = net(re.search(r'<pre class="consigne">(.*?)</pre>', page, re.S)[1]).replace('{url}', url)
    note = net(re.search(r'<p class="note-ia" hidden>(.*?)</p>', page, re.S)[1]).replace('{url}', url)
    page = page.replace('{url}', url)
    page = page.replace('aria-hidden="true"></pre>', f'aria-hidden="true">{html.escape(lettre, quote=False)}</pre>')
    page = page.replace('@@mail@@', html.escape(f'mailto:{ADRESSE}?subject={ENCODE(objet)}&body=' + ENCODE((lettre + '\n\n\n' + note).replace('\n', '\r\n'))))
    for cle, _, base in IA:
        page = page.replace(f'@@{cle}@@', html.escape(base + ENCODE(consigne + '\n\n' + lettre)))
    return page
