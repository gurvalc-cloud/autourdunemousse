/* Ce qui bouge sur le site, page par page. Sans JavaScript, tout reste lisible et la lettre part quand même. */
(function () {
  'use strict';
  var doc = document, html = doc.documentElement, langue = html.lang || 'fr';
  var tous = function (s, d) { return [].slice.call((d || doc).querySelectorAll(s)); }, un = function (s, d) { return (d || doc).querySelector(s); };
  var calme = matchMedia('(prefers-reduced-motion: reduce)');
  function garde(cle, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(cle)); localStorage.setItem(cle, JSON.stringify(v)); } catch (e) { return null; } }

  /* Les dessins se tracent quand on arrive devant. */
  if (html.classList.contains('anime')) {
    var vue = new IntersectionObserver(function (x) { x.forEach(function (y) { if (y.isIntersecting) { y.target.classList.add('vu'); vue.unobserve(y.target); } }); }, { rootMargin: '0px 0px -10% 0px', threshold: .2 });
    tous('.dessin').forEach(function (d) { vue.observe(d); });
  }

  /* Le verre se vide avec la lecture, et se remplit en remontant. La barre du haut prend un fond dès qu'on descend. */
  var verre = un('[data-verre]'), attend = false;
  function niveau() {
    attend = false;
    html.classList.toggle('en-haut', scrollY < 8);
    html.classList.toggle('passe', scrollY > innerHeight * .7);
    if (!verre) return;
    var h = html.scrollHeight - innerHeight, p = h > 0 ? Math.min(1, scrollY / h) : 0;
    verre.style.setProperty('--reste', (1 - p * .97).toFixed(3));
    verre.classList.toggle('la', scrollY > innerHeight * .7);
  }
  addEventListener('scroll', function () { if (!attend) { attend = true; requestAnimationFrame(niveau); } }, { passive: true }); addEventListener('resize', niveau); niveau();

  /* Le rouleau se referme quand on choisit, quand on clique ailleurs, ou avec Échap. */
  var rouleau = un('[data-rouleau]');
  if (rouleau) {
    doc.addEventListener('click', function (e) { if (rouleau.open && (!rouleau.contains(e.target) || e.target.closest('a'))) rouleau.open = false; });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && rouleau.open) { rouleau.open = false; un('summary', rouleau).focus(); } });
  }

  /* L'heure du visiteur, face à celle du comptoir. */
  tous('[data-heure]').forEach(function (t) {
    function dit() { var s = new Intl.DateTimeFormat({ lb: 'de', fon: 'fr' }[langue] || langue, { hour: 'numeric', minute: '2-digit' }).format(new Date()); t.textContent = /^fr/.test(langue) ? s.replace(':', '\u00a0h\u00a0') : s; }
    dit(); setInterval(dit, 20000); t.closest('[hidden]') && (t.closest('[hidden]').hidden = false);
  });

  /* La quête, dans l'ordre des épisodes, des époques, ou comme un souvenir. */
  var quete = un('[data-quete]');
  if (quete) {
    var boutons = tous('[data-ordre]'), un_a_un = tous('.etape', quete);
    un('[data-rangement]').hidden = false;
    boutons.forEach(function (b) {
      b.addEventListener('click', function () {
        var o = b.dataset.ordre, L = un_a_un.slice();
        L.sort(o === 'episode' ? function (a, c) { return a.dataset.rang - c.dataset.rang; } : o === 'epoque' ? function (a, c) { return c.dataset.age - a.dataset.age; } : function () { return 0; });
        if (o === 'souvenir') for (var i = L.length - 1; i > 0; i--) { var j = Math.random() * (i + 1) | 0, x = L[i]; L[i] = L[j]; L[j] = x; }
        var avant = un_a_un.map(function (n) { return n.getBoundingClientRect().top; });
        L.forEach(function (n) { quete.appendChild(n); });
        if (!calme.matches && quete.animate) un_a_un.forEach(function (n, i) { var d = avant[i] - n.getBoundingClientRect().top; if (d) n.animate([{ transform: 'translateY(' + d + 'px)' }, { transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.2,.8,.2,1)' }); });
        boutons.forEach(function (c) { c.setAttribute('aria-pressed', c === b); });
      });
    });
  }

  /* La table ronde. Chaque visiteur y laisse le rond de son verre, et le rond s'efface en un mois. */
  var table = un('[data-table]');
  if (table) {
    var c = un('canvas', table), k = c.getContext('2d'), mots = un('[data-table-mots]'), MOIS = 30 * 864e5;
    var ronds = (garde('adm-table') || []).filter(function (r) { return Date.now() - r.t < MOIS; });
    var nuit = matchMedia('(prefers-color-scheme: dark)'), encre = function () { return nuit.matches ? '#fdfdfb' : '#1b1714'; }, biere = function () { return nuit.matches ? '#e2a33c' : '#a85f0a'; };
    var hasard = function (g) { return function () { g = (g * 16807) % 2147483647; return g / 2147483647; }; };
    var trait = function (x, y, rx, ry, g, a, large, coul, p) {
      var r = hasard(g + 7), n = 90, debut = r() * 6, w1 = r() * 6, w2 = r() * 6, i, t, e;
      k.strokeStyle = coul; k.lineCap = 'round';
      for (i = 0; i < n * p; i++) {
        t = debut + i / n * 6.45; e = 1 + .012 * Math.sin(t * 3 + w1) + .008 * Math.sin(t * 7 + w2);
        k.globalAlpha = a * (.55 + .45 * Math.sin(t * 2 + w2)); k.lineWidth = large * (.55 + .45 * Math.abs(Math.sin(t * 1.5 + w1)));
        k.beginPath(); k.ellipse(x, y, rx * e, ry * e, 0, t, t + .09); k.stroke();
      }
      k.globalAlpha = 1;
    };
    var pose = function (p, q) {
      var d = Math.min(devicePixelRatio || 1, 2), l = table.clientWidth, h = table.clientHeight, u = l / 100;
      c.width = l * d; c.height = h * d; k.setTransform(d, 0, 0, d, 0, 0);
      trait(l / 2, h / 2, l * .455, h * .42, 3, .9, 2.2, encre(), p); trait(l / 2, h / 2 + u * 1.500, l * .457, h * .422, 11, .5, 1.200, encre(), p);
      if (p < 1) return;
      [[.40, .42, 5, .5], [.585, .56, 9, .5]].forEach(function (r) { trait(l * r[0], h * r[1], u * 4.200, u * 2.200, r[2], r[3], u * .55, biere(), 1); });
      ronds.forEach(function (r, i) {
        var v = 1 - (Date.now() - r.t) / MOIS, dernier = i === ronds.length - 1 ? q : 1;
        trait(l * r.x, h * r.y, u * 4.200, u * 2.200, r.g, .25 + .55 * v, u * .6, biere(), dernier); trait(l * r.x, h * r.y, u * 3.700, u * 1.900, r.g + 5, .2 * v, u * .25, biere(), dernier);
      });
    };
    var compte = function () { if (ronds.length && mots) mots.textContent = mots.dataset.apres; };
    var joue = function (f, ms) { if (calme.matches) return f(1); var t0 = 0; requestAnimationFrame(function pas(t) { t0 = t0 || t; var p = Math.min(1, (t - t0) / ms); f(p); if (p < 1) requestAnimationFrame(pas); }); };
    table.addEventListener('click', function (e) {
      var b = table.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height, a = Math.random() * 6.28, m = .35 + Math.random() * .4;
      if (!e.clientX || Math.pow((x - .5) / .455, 2) + Math.pow((y - .5) / .42, 2) > .9) { x = .5 + Math.cos(a) * .455 * m; y = .5 + Math.sin(a) * .42 * m; }
      ronds.push({ x: +x.toFixed(3), y: +y.toFixed(3), t: Date.now(), g: 1 + Math.random() * 1e6 | 0 }); ronds = ronds.slice(-24); garde('adm-table', ronds); compte();
      joue(function (p) { pose(1, p); }, 520);
    });
    pose(calme.matches ? 1 : 0, 1); compte();
    if (!calme.matches) new IntersectionObserver(function (x, o) { if (x[0].isIntersecting) { o.disconnect(); joue(function (p) { pose(p, 1); }, 1500); } }, { threshold: .35 }).observe(table);
    if (nuit.addEventListener) nuit.addEventListener('change', function () { pose(1, 1); });
    var lt = table.clientWidth; addEventListener('resize', function () { if (table.clientWidth !== lt) { lt = table.clientWidth; pose(1, 1); } });
  }

  /* La lettre. Ce qu'on écrit dans les blancs suit dans le mail et dans le texte donné aux IA. */
  tous('[data-lettre]').forEach(function (L) {
    var blancs = tous('.blanc', L), mail = un('[data-mail]', L), copie = un('.copie-lettre', L), consigne = un('.consigne', L).textContent, note = un('.note-ia', L).textContent, code = encodeURIComponent;
    var vide = mail.href, ias = tous('a[data-ia]', L), base = ias.map(function (a) { return a.href.split('=')[0] + '='; });
    function texte() {
      return tous('.papier p', L).map(function (p) {
        var c = p.cloneNode(true); tous('.blanc', c).forEach(function (b) { b.textContent = b.textContent.trim() || '...'; }); return c.textContent.trim();
      }).join('\n\n');
    }
    function suit() {
      var t = texte(); copie.textContent = t;
      mail.href = vide.split('&body=')[0] + '&body=' + code((t + '\n\n\n' + note).replace(/\n/g, '\r\n'));
      ias.forEach(function (a, i) { a.href = base[i] + code(consigne + '\n\n' + t); });
    }
    blancs.forEach(function (b) {
      try { b.contentEditable = 'plaintext-only'; } catch (e) {}
      b.addEventListener('input', function () { if (!b.textContent.trim()) b.textContent = ''; suit(); });
      b.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); var i = blancs.indexOf(b); (blancs[i + 1] || mail).focus(); } });
    });
    /* Chrome sous Windows n'ouvre pas un mail de plus de 2 000 signes : on copie la lettre et on ouvre un mail vide. */
    mail.addEventListener('click', function (e) {
      if (mail.href.length < 2000 || !/Windows/.test(navigator.userAgent) || !navigator.clipboard) return;
      e.preventDefault(); navigator.clipboard.writeText(texte()).then(function () { location.href = vide.split('&body=')[0]; });
    });
    var autre = un('[data-ia=copie]', L);
    if (navigator.clipboard) {
      autre.hidden = false; var mot = autre.textContent;
      autre.addEventListener('click', function () { navigator.clipboard.writeText(consigne + '\n\n' + texte()).then(function () { autre.textContent = autre.dataset.copie; setTimeout(function () { autre.textContent = mot; }, 3500); }); });
    }
  });

  /* La vidéo ne se charge qu'au clic. Les chapitres sautent au bon moment. */
  tous('[data-video]').forEach(function (v) {
    function lance(s) {
      v.innerHTML = '<iframe allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen title="YouTube" src="https://www.youtube-nocookie.com/embed/' + v.dataset.video + '?autoplay=1&rel=0&start=' + (s || 0) + '&hl=' + langue.slice(0, 2) + '"></iframe>';
    }
    un('a', v).addEventListener('click', function (e) { e.preventDefault(); lance(0); });
    tous('[data-a]').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); lance(+a.dataset.a); v.scrollIntoView({ behavior: calme.matches ? 'auto' : 'smooth', block: 'center' }); }); });
  });
})();
