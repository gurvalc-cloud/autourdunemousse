/* La toile. Le trait, le tracé, l'œuvre, puis on efface et on recommence.
   Tout est dessiné à la main sur deux canvas, l'encre dessous et la couleur dessus. Aucune bibliothèque.
   - Hors JavaScript, ou si le visiteur demande moins d'animations, l'image s'affiche déjà peinte (masque CSS).
   - Sur l'accueil, une œuvre par ouverture. La touche rouge efface et redessine.
   - Ailleurs, chaque photo se peint quand elle entre à l'écran. */
(function () {
  'use strict';

  var CALME = matchMedia('(prefers-reduced-motion: reduce)');
  /* Téléphones et tablettes. Safari y ferme la page quand la peinture demande trop : une seule petite toile, aucun motif, et l'image finit le travail. */
  var LEGER = matchMedia('(pointer: coarse)').matches || matchMedia('(max-width: 820px)').matches;
  /* Si le navigateur a dû fermer la page pendant la peinture, on le sait au rechargement et l'image s'affiche déjà peinte. */
  var CHUTE = false;
  try {
    CHUTE = sessionStorage.getItem('adm-peint') !== null; sessionStorage.setItem('adm-peint', '1');
    var quitte = function () { if (!CHUTE) sessionStorage.removeItem('adm-peint'); };
    addEventListener('pagehide', quitte); document.addEventListener('visibilitychange', function () { if (document.hidden) quitte(); else sessionStorage.setItem('adm-peint', '1'); });
    addEventListener('pageshow', function (e) { if (e.persisted) sessionStorage.setItem('adm-peint', '1'); });
  } catch (e) {}
  /* De nuit, le trait passe en blanc, comme les lettres. */
  var NUIT = matchMedia('(prefers-color-scheme: dark)'), ENCRE, MINE;
  function encres() { ENCRE = NUIT.matches ? '253,253,251' : '27,23,20'; MINE = NUIT.matches ? '176,188,204' : '74,86,104'; }
  encres();
  /* Les mots des quatre temps viennent de la page, donc de sa langue. */
  var porte = document.querySelector('[data-phases]'), TEMPS = (porte ? porte.dataset.phases : '|||').split('|');

  /* Un hasard qu'on peut rejouer, pour qu'un redimensionnement redonne la même peinture. */
  function alea(g) {
    return function () {
      g = (g + 0x6D2B79F5) | 0;
      var t = Math.imul(g ^ (g >>> 15), 1 | g);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function adouci(p) { return p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; }
  function feuille(l, h) { var c = document.createElement('canvas'); c.width = Math.max(1, l | 0); c.height = Math.max(1, h | 0); return c; }

  /* ---------- Le pinceau ---------- */

  /* Un coup de pinceau : un chemin un peu courbe et des poils qui ne partent ni ne s'arrêtent ensemble. */
  function coup(r, x0, y0, x1, y1, large, poils, sec, courbe) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
    var b = (r() - .5) * 2 * courbe * L, b2 = (r() - .5) * courbe * L, n = Math.max(10, Math.round(L / 13)), P = [], B = [], i, t, o;
    for (i = 0; i <= n; i++) {
      t = i / n; o = b * Math.sin(Math.PI * t) + b2 * Math.sin(2 * Math.PI * t);
      P.push([x0 + dx * t + nx * o, y0 + dy * t + ny * o]);
    }
    for (i = 0; i < poils; i++) {
      var u = (i + r()) / poils * 2 - 1, bord = Math.abs(u);
      B.push({
        u: u * large / 2, l: large / poils * (1.5 + r() * 1.9), a: r() < .8 ? 1 : .55 + .4 * r(),
        d: r() * .05 + bord * bord * bord * .08 * r(), f: 1 - r() * r() * .22 - Math.pow(bord, 4) * .12 * r(),
        s: r() * 100, v: 1 + r() * 2.6, k: (r() * 4) | 0, m: r()
      });
    }
    return { P: P, B: B, n: n, nx: nx, ny: ny, sec: sec };
  }

  /* Peint le coup de pinceau entre deux moments (0 à 1). encre(poil) donne la couleur. */
  function peindre(c, k, p0, p1, encre) {
    var i0 = Math.floor(p0 * k.n), i1 = Math.floor(p1 * k.n), i, j, b, t, q, leve;
    if (i1 <= i0) return;
    i0 = Math.max(0, i0 - 1);
    for (j = 0; j < k.B.length; j++) {
      b = k.B[j]; c.strokeStyle = encre(b); c.lineWidth = b.l; c.globalAlpha = b.a; c.beginPath(); leve = true;
      for (i = i0; i <= i1; i++) {
        t = i / k.n;
        /* le poil se lève par endroits, surtout en fin de course : c'est la brosse sèche */
        if (t < b.d || t > b.f || Math.sin(b.s + t * b.v * 6) * .5 + .5 < k.sec * t * t * t * (.7 + b.m)) { leve = true; continue; }
        q = k.P[i];
        if (leve) c.moveTo(q[0] + k.nx * b.u, q[1] + k.ny * b.u); else c.lineTo(q[0] + k.nx * b.u, q[1] + k.ny * b.u);
        leve = false;
      }
      c.stroke();
    }
    c.globalAlpha = 1;
  }

  /* Les coups qui couvrent un rectangle : de grands gestes, puis des reprises. */
  function gestes(r, R, serre) {
    var G = [], H = [], n = serre ? 5 : 7, h = R.h / n, i, y, sens, g, d;
    for (i = 0; i < n; i++) {
      y = R.y + h * (i + .5) + (r() - .5) * h * .3; sens = i % 2;
      g = R.x - R.l * (r() * .055 - .012); d = R.x + R.l * (1 + r() * .05 - .02);
      G.push(coup(r, sens ? d : g, y, sens ? g : d, y + (r() - .5) * h * .5, h * (1.35 + r() * .35), serre ? 30 : 46, .5, .035));
    }
    var col = serre ? 4 : 6, lig = serre ? 4 : 5, a, L, cx, cy;
    for (i = 0; i < col * lig; i++) {
      cx = R.x + R.l * ((i % col) + .5 + (r() - .5) * .7) / col; cy = R.y + R.h * (((i / col) | 0) + .5 + (r() - .5) * .7) / lig;
      a = (r() - .5) * 1.1 + (r() < .22 ? 1.2 : 0); L = R.l * (.20 + r() * .16);
      H.push(coup(r, cx - Math.cos(a) * L / 2, cy - Math.sin(a) * L / 2, cx + Math.cos(a) * L / 2, cy + Math.sin(a) * L / 2, R.h * (.13 + r() * .10), serre ? 20 : 30, .42, .10));
    }
    H.sort(function (a, b) { return a.P[0][0] + a.P[0][1] * 1.6 - b.P[0][0] - b.P[0][1] * 1.6; });
    return { fond: G, reprises: H };
  }

  /* Prépare la photo, cadrée dans le rectangle, et sa version « palette » : la même en grandes taches. */
  function palette(c, img, R, foyer, l, h) {
    var iw = img.naturalWidth, ih = img.naturalHeight, e = Math.max(R.l / iw, R.h / ih), lw = iw * e, lh = ih * e;
    var ox = R.x - (lw - R.l) * foyer[0], oy = R.y - (lh - R.h) * foyer[1];
    var net = feuille(l, h), n = net.getContext('2d'); n.imageSmoothingQuality = 'high'; n.drawImage(img, ox, oy, lw, lh);
    var pl = 54, petit = feuille(pl, pl * lh / lw), p = petit.getContext('2d'); p.imageSmoothingQuality = 'high'; p.drawImage(img, 0, 0, petit.width, petit.height);
    var flou = feuille(l, h), f = flou.getContext('2d'); f.imageSmoothingQuality = 'high'; f.drawImage(petit, ox, oy, lw, lh);
    var motifs = [];
    for (var i = 0; i < 4; i++) {
      var m = c.createPattern(flou, 'no-repeat');
      if (m.setTransform && window.DOMMatrix) m.setTransform(new DOMMatrix().translate((i % 2 ? 1 : -1) * R.l * .012 * i, (i > 1 ? 1 : -1) * R.h * .012 * i));
      motifs.push(m);
    }
    return { ox: ox, oy: oy, e: e, lw: lw, lh: lh, net: net, motif: c.createPattern(net, 'no-repeat'), taches: motifs };
  }

  /* Sur téléphone, seulement le cadrage et une petite photo floue. */
  function cadre(img, R, foyer) {
    var iw = img.naturalWidth, ih = img.naturalHeight, e = Math.max(R.l / iw, R.h / ih), lw = iw * e, lh = ih * e;
    var petit = feuille(54, 54 * lh / lw), p = petit.getContext('2d'); p.imageSmoothingQuality = 'high'; p.drawImage(img, 0, 0, petit.width, petit.height);
    return { ox: R.x - (lw - R.l) * foyer[0], oy: R.y - (lh - R.h) * foyer[1], lw: lw, lh: lh, petit: petit };
  }

  /* Le cœur de l'œuvre : la photo nette au centre, fondue vers les bords où la peinture reste. */
  function coeur(net, R) {
    var m = feuille(48, 32), k = m.getContext('2d'), s = feuille(net.width, net.height), q = s.getContext('2d');
    k.fillRect(6, 4, 36, 24);
    q.imageSmoothingQuality = 'high'; q.drawImage(m, R.x, R.y, R.l, R.h);
    q.globalCompositeOperation = 'source-in'; q.drawImage(net, 0, 0);
    return s;
  }

  /* ---------- La partition : des gestes, chacun à son heure ---------- */

  function Partition() { this.t = 0; this.fin = 0; this.G = []; }
  Partition.prototype.ajoute = function (debut, duree, geste) { this.G.push({ d: debut, l: duree, g: geste, p: 0 }); this.fin = Math.max(this.fin, debut + duree); return this; };
  Partition.prototype.avance = function (dt) {
    this.t += dt;
    for (var i = 0; i < this.G.length; i++) {
      var g = this.G[i]; if (g.p >= 1 || this.t < g.d) continue;
      var p = Math.min(1, (this.t - g.d) / g.l); g.g(g.p, p); g.p = p;
    }
    return this.t >= this.fin;
  };
  Partition.prototype.finit = function () { this.t = this.fin; this.avance(0); };

  /* ---------- La grande toile de l'accueil ---------- */

  function Toile(boite, oeuvres) {
    this.b = boite; this.O = oeuvres; this.ce = boite.querySelector('.toile-encre'); this.cc = boite.querySelector('.toile-couleur');
    this.e = this.ce.getContext('2d'); this.c = this.cc.getContext('2d'); this.img = boite.querySelector('img');
    this.n = 0; this.tour = 0; this.enVue = true; this.pause = false; this.mem = {};
  }
  Toile.prototype.mesure = function () {
    var l = this.b.clientWidth, h = this.b.clientHeight, d = Math.min(window.devicePixelRatio || 1, 1.5), s = getComputedStyle(this.b), v = function (n) { return parseFloat(s.getPropertyValue(n)) / 100; };
    this.L = l; this.H = h;
    [this.ce, this.cc].forEach(function (c) { c.width = l * d; c.height = h * d; });
    [this.e, this.c].forEach(function (c) { c.setTransform(1, 0, 0, 1, 0, 0); c.lineCap = 'round'; c.lineJoin = 'round'; });
    /* l'emplacement de l'œuvre se règle dans la feuille de style (--gauche, --haut, --largeur, --hauteur) */
    this.R = { x: v('--gauche') * l * d, y: v('--haut') * h * d, l: v('--largeur') * l * d, h: v('--hauteur') * h * d }; this.d = d;
  };
  Toile.prototype.charge = function (i) {
    var o = this.O[i], T = this;
    if (this.mem[o.nom]) return this.mem[o.nom];
    return (this.mem[o.nom] = Promise.all([
      new Promise(function (ok, non) {
        var im = i === 0 && !LEGER ? T.img : new Image();
        if (LEGER) im.src = o.src.replace('-1800.', '-1000.');
        else if (i !== 0) { im.decoding = 'async'; im.srcset = o.srcset; im.sizes = T.img.sizes; im.src = o.src; }
        if (im.complete && im.naturalWidth) ok(im); else { im.onload = function () { ok(im); }; im.onerror = non; }
      }),
      fetch(o.traits).then(function (r) { return r.json(); }).catch(function () { return null; })
    ]));
  };
  /* Écrit la partition d'une œuvre : le trait, le tracé, puis la couleur. */
  Toile.prototype.compose = function (i, img, tr) {
    var T = this, o = this.O[i], R = this.R, e = this.e, c = this.c, d = this.d, r = alea(o.graine || 7 + i * 13), P = new Partition();
    var foyer = this.L > 900 ? o.foyer : (o.foyerHaut || o.foyer), m = LEGER ? cadre(img, R, foyer) : palette(c, img, R, foyer, this.cc.width, this.cc.height), E = m.lw;
    var X = function (u) { return m.ox + u * E; }, Y = function (v) { return m.oy + v * m.lh; };
    P.dit = [];

    /* 1. Le trait : l'horizon, les fuyantes, les cercles. Une mine grise qui déborde sur le blanc. */
    P.dit.push([0, TEMPS[0]]);
    o.construction.forEach(function (k, j) {
      var cercle = k.length === 3;
      P.ajoute(.15 + j * .13, .75, function (p0, p1) {
        e.strokeStyle = 'rgba(' + MINE + ',.42)'; e.lineWidth = .9 * d; e.beginPath();
        if (cercle) e.arc(X(k[0]), Y(k[1]), k[2] * E, -1.2 + adouci(p0) * 6.35, -1.2 + adouci(p1) * 6.35);
        else {
          var a = adouci(p0), b = adouci(p1), x = X(k[0]), y = Y(k[1]), u = X(k[2]) - x, w = Y(k[3]) - y;
          e.moveTo(x + u * a, y + w * a); e.lineTo(x + u * b, y + w * b);
        }
        e.stroke();
      });
    });

    /* 2. Le tracé : trois plumes, tirées de la photo elle-même. */
    var t1 = .8 + o.construction.length * .13, duree = 3.6;
    P.dit.push([t1, TEMPS[1]]);
    if (tr) {
      var q = E / tr.l, marge = R.l * .07;
      tr.plumes.forEach(function (plume, j) {
        var S = [], total = 0;
        plume.forEach(function (g) {
          var x = g[1], y = g[2], pts = [[m.ox + x * q, m.oy + y * q]], k;
          for (k = 3; k < g.length; k += 2) { x += g[k]; y += g[k + 1]; pts.push([m.ox + x * q, m.oy + y * q]); }
          var mil = pts[pts.length >> 1];
          if (mil[0] < R.x - marge || mil[0] > R.x + R.l + marge || mil[1] < R.y - marge * .5 || mil[1] > R.y + R.h + marge * .5) return;
          S.push({ g: g[0] / 10, p: pts, o: total }); total += pts.length + 1;
        });
        var s = 0;
        P.ajoute(t1 + j * .22, duree, function (p0, p1) {
          var b = p1 * total, a = p0 * total; e.strokeStyle = 'rgba(' + ENCRE + ',.88)';
          while (s < S.length && S[s].o < b) {
            var k = S[s], i0 = Math.max(0, Math.floor(a - k.o)), i1 = Math.min(k.p.length - 1, Math.floor(b - k.o)), z;
            for (z = i0; z < i1; z++) {
              e.lineWidth = Math.max(.6, k.g * (.55 + .75 * Math.sin(Math.PI * (z + .7) / k.p.length))) * d * (T.L > 900 ? .95 : .7);
              e.beginPath(); e.moveTo(k.p[z][0], k.p[z][1]); e.lineTo(k.p[z + 1][0], k.p[z + 1][1]); e.stroke();
            }
            if (k.o + k.p.length > b) break; s++;
          }
        });
      });
    } else duree = 0;

    /* 3. L'œuvre : les grandes taches, les reprises, puis la photo qui affleure. */
    var t2 = t1 + duree * .74, G = gestes(r, R), lent = .5;
    P.dit.push([t2 + .2, TEMPS[2]]);
    if (LEGER) {
      /* Trois temps sans rupture. De grands coups posent la photo floue, de petites touches y mettent la photo nette, puis l'image de la page affleure lentement. */
      var l = this.L, h = this.H, encre = function () { return '#000'; }, brosse = function () { var x = feuille(l, h).getContext('2d'); x.lineCap = x.lineJoin = 'round'; x.scale(1 / d, 1 / d); return x; };
      var F1 = brosse(), F2 = brosse(), M = feuille(l, h).getContext('2d'), N = feuille(l, h);
      N.getContext('2d').imageSmoothingQuality = c.imageSmoothingQuality = 'high'; N.getContext('2d').drawImage(img, m.ox / d, m.oy / d, m.lw / d, m.lh / d);
      var t3l = t2 + G.fond.length * .28 - .3, fond = G.fond.map(function (k, j) { return [k, t2 + j * .28, .55]; }), touches = G.reprises.map(function (k, j) { return [k, t3l + j * .085, .45]; });
      var fin = t3l + touches.length * .085 + .4, passe = function (f, L, a, b) {
        L.forEach(function (x) { var u = Math.max(0, Math.min(1, (a - x[1]) / x[2])), v = Math.max(0, Math.min(1, (b - x[1]) / x[2])); if (v > u) peindre(f, x[0], adouci(u), adouci(v), encre); });
      };
      this.prepare(o);
      P.ajoute(t2, fin - t2, function (p0, p1) {
        var a = t2 + p0 * (fin - t2), b = t2 + p1 * (fin - t2), W = T.cc.width, H = T.cc.height;
        passe(F1, fond, a, b); passe(F2, touches, a, b);
        c.globalCompositeOperation = 'copy'; c.drawImage(F1.canvas, 0, 0, W, H);
        c.globalCompositeOperation = 'source-in'; c.drawImage(m.petit, m.ox, m.oy, m.lw, m.lh);
        c.globalCompositeOperation = 'source-over';
        M.globalCompositeOperation = 'copy'; M.drawImage(F2.canvas, 0, 0); M.globalCompositeOperation = 'source-in'; M.drawImage(N, 0, 0);
        c.drawImage(M.canvas, 0, 0, W, H);
      });
      P.ajoute(fin - .7, .1, function () { T.montre(o); });
      P.ajoute(fin + .1, .1, function (a, b) { if (b >= 1) [F1.canvas, F2.canvas, M.canvas, N, m.petit].forEach(function (x) { x.width = x.height = 1; }); });
      return P;
    }
    G.fond.forEach(function (k, j) { P.ajoute(t2 + j * .3, lent, function (a, b) { peindre(c, k, adouci(a), adouci(b), function (x) { return m.taches[x.k]; }); }); });
    var t3 = t2 + G.fond.length * .3;
    G.reprises.forEach(function (k, j) { P.ajoute(t3 - .5 + j * .085, .36, function (a, b) { peindre(c, k, a, b, function (x) { return x.k ? m.motif : m.taches[x.k + 1]; }); }); });
    var t4 = t3 + G.reprises.length * .085 - .6, vif = null;
    P.ajoute(t4, 1.7, function (p0, p1) {
      vif = vif || coeur(m.net, R); c.globalAlpha = Math.min(1, (p1 - p0) * 3.2); c.drawImage(vif, 0, 0); c.globalAlpha = 1;
      if (p1 >= 1) { c.drawImage(vif, 0, 0); vif = null; }
    });
    return P;
  };
  /* Sur téléphone, l'image de la page finit la peinture, avec ses bords au pinceau (feuille de style). On la charge en avance, pour qu'elle monte en fondu et n'arrive pas d'un coup. */
  Toile.prototype.prepare = function (o) {
    if (this.vue === o.nom) return;
    this.vue = o.nom; this.img.srcset = o.srcset; this.img.src = o.src;
    this.img.style.objectPosition = (this.L > 900 ? o.foyer : (o.foyerHaut || o.foyer)).map(function (x) { return x * 100 + '%'; }).join(' ');
  };
  Toile.prototype.montre = function (o) {
    var T = this, jeton = this.jeton, va = function () { if (T.jeton === jeton && !T.efface) { T.img.style.transition = ''; T.b.classList.add('posee'); } };
    this.prepare(o); if (this.img.decode) this.img.decode().then(va, va); else va();
  };
  /* Efface comme on essuie un tableau : de larges passages, et un souvenir qui reste. */
  Toile.prototype.gomme = function () {
    this.efface = true; this.img.style.transition = 'opacity .9s'; this.b.classList.remove('posee');
    var T = this, R = this.R, r = alea(this.tour * 31 + 5), P = new Partition(), n = 5, h = this.cc.height / n, i;
    P.dit = [[0, TEMPS[3]]];
    for (i = 0; i < n; i++) (function (i) {
      var s = i % 2, x0 = -.04 * T.cc.width, x1 = 1.05 * T.cc.width, y = h * (i + .5), k = coup(r, s ? x1 : x0, y, s ? x0 : x1, y + (r() - .5) * h * .4, h * 1.7, 54, .12, .03);
      P.ajoute(i * .26, .62, function (a, b) {
        [T.e, T.c].forEach(function (c) { c.globalCompositeOperation = 'destination-out'; peindre(c, k, adouci(a), adouci(b), function () { return 'rgba(0,0,0,.93)'; }); c.globalCompositeOperation = 'source-over'; });
      });
    })(i);
    P.ajoute(n * .26, .9, function (a, b) {
      [T.e, T.c].forEach(function (c) { c.globalCompositeOperation = 'destination-out'; c.fillStyle = 'rgba(0,0,0,' + Math.min(1, (b - a) * 1.6) + ')'; c.fillRect(0, 0, T.cc.width, T.cc.height); c.globalCompositeOperation = 'source-over'; });
    });
    return P;
  };
  Toile.prototype.dit = function (mot) { if (this.phase !== mot) { this.phase = mot; this.b.dispatchEvent(new CustomEvent('phase', { detail: mot })); } };
  Toile.prototype.joue = function (P) {
    var T = this, avant = 0; this.P = P;
    return new Promise(function (ok) {
      function pas(m) {
        if (T.P !== P) return ok(false);
        var dt = avant ? Math.min(.05, (m - avant) / 1000) : .016; avant = m;
        if (T.pause || !T.enVue || document.hidden) { avant = 0; return requestAnimationFrame(pas); }
        for (var i = P.dit.length - 1; i >= 0; i--) if (P.t >= P.dit[i][0]) { T.dit(P.dit[i][1]); break; }
        if (P.avance(dt)) { T.dit(''); return ok(true); }
        requestAnimationFrame(pas);
      }
      requestAnimationFrame(pas);
    });
  };
  Toile.prototype.ouvre = function (i, vite) {
    var T = this, jeton = (this.jeton = {}); this.n = i; this.efface = false;
    return this.charge(i).then(function (x) {
      if (T.jeton !== jeton) return;
      T.b.dispatchEvent(new CustomEvent('oeuvre', { detail: T.O[i] }));
      T.b.classList.add('vivante');
      if (vite && LEGER) { T.P = null; T.montre(T.O[i]); T.dit(''); return true; }
      T.derniere = T.compose(i, x[0], x[1]);
      if (vite) { T.derniere.finit(); T.P = null; T.dit(''); return true; }
      return T.joue(T.derniere);
    });
  };
  Toile.prototype.suivante = function () {
    var T = this, i = (this.n + 1) % this.O.length; this.tour++;
    this.charge(i).catch(function () {});
    return this.joue(this.gomme()).then(function (fini) { if (fini) return T.ouvre(i); });
  };

  /* ---------- Les photos des pages, peintes à leur arrivée ---------- */

  function peinte(fig) {
    var img = fig.querySelector('img'), l = img.clientWidth, h = img.clientHeight, d = Math.min(window.devicePixelRatio || 1, 1.5);
    if (!l || !h) return;
    var t = feuille(l * d * 1.08, h * d * 1.08), c = t.getContext('2d'), R = { x: l * d * .04, y: h * d * .04, l: l * d, h: h * d };
    t.className = 'peinte-toile'; t.setAttribute('aria-hidden', 'true'); c.lineCap = c.lineJoin = 'round';
    var g = 0, s = img.currentSrc || img.src; for (var i = 0; i < s.length; i++) g = (g * 31 + s.charCodeAt(i)) | 0;
    var r = alea(g), m = palette(c, img, R, [.5, .5], t.width, t.height), G = gestes(r, { x: R.x + R.l * .03, y: R.y + R.h * .03, l: R.l * .94, h: R.h * .94 }, true), P = new Partition(), vif = null;
    G.fond.forEach(function (k, j) { P.ajoute(j * .16, .42, function (a, b) { peindre(c, k, adouci(a), adouci(b), function (x) { return m.taches[x.k]; }); }); });
    G.reprises.forEach(function (k, j) { P.ajoute(.55 + j * .06, .3, function (a, b) { peindre(c, k, a, b, function (x) { return x.k ? m.motif : m.taches[1]; }); }); });
    P.ajoute(.55 + G.reprises.length * .06, 1, function (a, b) {
      vif = vif || coeur(m.net, R); c.globalAlpha = Math.min(1, (b - a) * 3.4); c.drawImage(vif, 0, 0); c.globalAlpha = 1; if (b >= 1) { c.drawImage(vif, 0, 0); vif = m = null; }
    });
    fig.querySelector('.peinte-cadre').appendChild(t); fig.classList.add('vivante');
    var avant = 0;
    requestAnimationFrame(function pas(x) { var dt = avant ? Math.min(.05, (x - avant) / 1000) : .016; avant = x; if (!P.avance(dt)) requestAnimationFrame(pas); });
  }

  /* ---------- Mise en route ---------- */

  function grande() {
    var b = document.querySelector('[data-toile]'), src = document.getElementById('oeuvres');
    if (!b || !src || CHUTE || !b.querySelector('.toile-encre').getContext) return;
    var O = JSON.parse(src.textContent), T = new Toile(b, O), touche = document.querySelector('[data-effacer]'), dit = document.querySelector('[data-phase]'), leg = document.querySelector('[data-legende]');
    var calme = function () { return CALME.matches; }, repos = 0, suite;
    function garde(i) { try { localStorage.setItem('adm-oeuvre', i); } catch (e) {} }
    var vu = null; try { vu = localStorage.getItem('adm-oeuvre'); } catch (e) {}
    /* chaque ouverture amène une autre œuvre ; la première est toujours le comptoir */
    var i = vu === null ? 0 : (parseInt(vu, 10) + 1) % O.length || 0;
    b.addEventListener('phase', function (e) { if (dit) dit.textContent = e.detail; });
    b.addEventListener('oeuvre', function (e) {
      if (!leg) return; var o = e.detail; leg.innerHTML = '';
      var a = document.createElement('a'); a.href = o.lien; a.textContent = o.phrase; leg.appendChild(a);
    });
    function enchaine() {
      clearTimeout(suite); if (calme() || LEGER || repos >= 2) return;
      suite = setTimeout(function () { if (!T.enVue || T.pause || document.hidden) return enchaine(); repos++; T.suivante().then(function (ok) { if (ok) { garde(T.n); enchaine(); } }); }, 16000);
    }
    T.mesure();
    T.ouvre(i, calme()).then(function (ok) { garde(T.n); if (ok) enchaine(); }, function () { b.classList.remove('vivante'); });
    if (touche) {
      touche.hidden = false;
      touche.addEventListener('click', function () {
        clearTimeout(suite); repos = 0;
        if (calme()) { b.classList.remove('posee'); T.e.clearRect(0, 0, T.ce.width, T.ce.height); T.c.clearRect(0, 0, T.cc.width, T.cc.height); T.ouvre((T.n + 1) % O.length, true).then(function () { garde(T.n); }); return; }
        T.suivante().then(function (ok) { if (ok) { garde(T.n); enchaine(); } });
      });
    }
    var l0 = b.clientWidth, h0 = b.clientHeight, z;
    addEventListener('resize', function () {
      clearTimeout(z); z = setTimeout(function () {
        /* sur téléphone, la barre d'adresse qui glisse change la hauteur : on n'y touche pas */
        if (b.clientWidth === l0 && Math.abs(b.clientHeight - h0) < 140) return;
        l0 = b.clientWidth; h0 = b.clientHeight; T.P = null; T.mesure(); T.ouvre(T.n, true);
      }, 220);
    });
    /* le jour tombe ou se lève pendant la visite : on redessine avec la bonne encre */
    if (NUIT.addEventListener) NUIT.addEventListener('change', function () { encres(); T.P = null; T.mesure(); T.ouvre(T.n, true); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (x) { T.enVue = x[0].isIntersecting; }, { threshold: .15 }).observe(b);
    window.laToile = T;
  }

  function photos() {
    var F = [].slice.call(document.querySelectorAll('.peinte'));
    if (!F.length || LEGER || CHUTE || CALME.matches || !('IntersectionObserver' in window)) return;
    document.documentElement.classList.add('se-peint');
    var o = new IntersectionObserver(function (x) {
      x.forEach(function (y) {
        if (!y.isIntersecting) return; o.unobserve(y.target);
        var f = y.target, im = f.querySelector('img'), va = function () { try { peinte(f); } catch (e) { f.classList.add('posee'); } };
        if (im.complete && im.naturalWidth) va(); else { im.addEventListener('load', va, { once: true }); im.addEventListener('error', function () { f.classList.add('posee'); }, { once: true }); }
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: .12 });
    F.forEach(function (f) { o.observe(f); });
  }

  grande(); photos();
})();
