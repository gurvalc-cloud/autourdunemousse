# CLAUDE.md

Guide pour qui travaille sur ce dépôt. Site statique d'Autour d'une mousse, publié par GitHub Pages depuis `main` (`CNAME`, autourdunemousse.fr). Pousser sur `main`, c'est mettre en ligne.

## Où écrire

On écrit dans `_atelier/`, jamais dans les pages `.html` de la racine ni dans les dossiers de langue, qui sont générés.

```bash
python3 _atelier/generer.py               # écrit toutes les pages, sitemap.xml, llms.txt et les redirections
python3 _atelier/generer.py manque mr     # les phrases à traduire en marathi, numérotées
python3 _atelier/generer.py verse mr f.txt  # verse des traductions, une par ligne : numéro<tab>phrase
python3 server.py                         # serveur local, port 3000, rechargement automatique
```

Aucune dépendance, seulement la bibliothèque standard de Python.

| Fichier | Rôle |
|---|---|
| `_atelier/pages/*.html` | Le texte français de chaque page. En-tête `titre`, `court`, `classe`, `description`, puis `---`, puis le corps. |
| `_atelier/pages/cu/index.html` | La version cubaine, une seule page écrite pour elle. Le texte est en français ici, `langues/cu.json` le traduit. Son en-tête `menu` donne ses ancres. |
| `_atelier/lettres.py` | Une lettre à compléter par page, et la consigne donnée aux IA. Tout arrive à c@gurval.com. |
| `_atelier/episodes.json` | Vidéos, dates, chapitres. Ajouter un épisode, c'est ajouter une entrée et une page. |
| `_atelier/photos.json`, `cabinet.json` | Légendes, textes alternatifs, ordre du mur. |
| `_atelier/drapeaux.py` | Drapeaux et emblèmes, leur symbole, l'arbre du lieu. |
| `_atelier/langues/*.json` | Dictionnaires français vers chaque langue. |
| `_atelier/polices.py` | Réduit les polices marathi, konkani et chinoise aux signes employés. À relancer quand ces textes changent (demande fonttools et brotli). |
| `_atelier/moretti_fon.py` | Fabrique les lettres du fon (ɖ, ɛ, ɔ, les tons) et de l'espagnol (ñ, ¿, ¡, á, í, ó, ú) avec celles de la Moretti (demande fonttools, brotli et skia-pathops). |
| `styles.css`, `scripts.js`, `consentement.js`, `assets/toile.js` | Une feuille de style, les gestes de la page, la mesure d'audience, la toile qui se peint. Sur téléphone (`LEGER`), une peinture allégée, sinon Safari ferme la page. |

Dans une page : `{{photo nom}}`, `{{dessin nom}}`, `{{lettre}}`, `{{video i}}`, `{{sommaire i}}`, `{{quete}}`, `{{mur}}`, `{{comptoirs}}`, `{{toile}}` (ou `{{toile nom}}` pour une œuvre notée `reservee` dans `oeuvres.json`, qui ne passe jamais à l'accueil), `{{chaine}}`, `{{r}}` (chemin vers la racine). Ce qui est entre `{{fr}}` et `{{/fr}}`, un `titre-fr`, ou une photo notée `fr:nom` dans `cabinet.json` n'existe que dans la version française, sans rien à traduire.

## Les langues

Le français est la source. Une page n'existe dans une langue que si toutes ses phrases y sont traduites. Sinon son drapeau est grisé et mène à l'accueil de cette langue. L'ordre des drapeaux ne change jamais. Changer une phrase française demande de la retraduire partout, `manque` dit lesquelles.

Le québécois part du français, son dictionnaire ne contient que ce qui change (`PARTIELLES` dans `generer.py`). Le luxembourgeois, le konkani et le fon n'ont que l'accueil et la lettre. Le fon (28/12/2026) vient d'une machine, contrôlé par retraduction, à faire relire. Ses consignes pour l'IA et ses mentions légales restent en français.

Cuba (30/12/2026) n'est pas une traduction du site. C'est une page à part (`SEULES` dans `generer.py`), son drapeau n'est jamais grisé. La photo `mesa` reste sur cette page. À faire relire par un Cubain.

Ajouter une langue, c'est aussi ajouter son lieu dans `SYMBOLES` et changer les « Onze comptoirs » dans toutes les langues.

Les polices de chaque écriture sont dans `styles.css` (`:root:lang`) et `POLICES`.

## Le jour et la nuit

Fond blanc et encre noire le jour, l'inverse quand l'appareil est en mode sombre (31/12/2026). Les couleurs de nuit sont dans deux blocs `prefers-color-scheme:dark` de `styles.css`, les variables en haut, la gravure, les feuillets et les lavis à la fin. `toile.js` et `scripts.js` choisissent leur encre avec `matchMedia`. Une couleur nouvelle passe par une variable, jamais en dur. Ne pas retirer `color-scheme` (balise et `:root`), sinon Safari 27.3 noircit la page à sa façon et laisse le titre en noir.

## Sécurité

- La politique de sécurité (CSP) est dans chaque page, constante `POLITIQUE` de `generer.py`. Tout nouveau service extérieur doit y être ajouté, sinon le navigateur le refuse. Un script écrit dans la page doit y avoir son empreinte.
- Google Analytics ne se charge qu'après accord, YouTube qu'après un clic. Polices, scripts et images sont servis par le site.
- Photos : jamais de position GPS ni d'appareil. L'auteur et les droits sont écrits dans le fichier (XMP).
- `googlec93e8714d8d66e27.html` prouve à Google Search Console que le site est à nous. Ne pas le retirer.
- `robots.txt` et `.well-known/tdmrep.json` refusent l'entraînement des IA. Les moteurs de recherche et la lecture à la demande restent permis.
- `_config.yml` tient hors ligne les fichiers de travail.

## Règles d'écriture

Pas de tiret cadratin. Pas de phrase ni de titre coupé en deux par un deux-points. Ne rien inventer sur les personnes. Une note de marge a toujours sa source. Fond blanc le jour, pas de carte, pas de mouvement perpétuel, tout reste lisible sans JavaScript et sans animation.
