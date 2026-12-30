/* Consentement à la mesure d'audience (Google Analytics). Le même principe que sur gurval.com.
   Rien n'est chargé ni déposé tant que le visiteur n'a pas accepté. Le choix est gardé six mois dans le navigateur.
   Après accord seulement, un clic vers le mail ou vers une IA est compté, avec la page d'où il part. */
(function () {
  'use strict';
  var ID = 'G-3V4VSWT7JV', CLE = 'adm-consentement', DUREE = 182 * 24 * 3600 * 1000;
  var TEXTES = {
    fr: ['Avec ton accord, je compte les visites avec Google Analytics. Rien d’autre.', 'En savoir plus', 'Refuser', 'Accepter'],
    'fr-ca': ['Si t’es d’accord, je compte les visites avec Google Analytics. Rien d’autre.', 'En savoir plus', 'Refuser', 'Accepter'],
    en: ['With your OK, I count visits with Google Analytics. Nothing else.', 'Learn more', 'Decline', 'Accept'],
    de: ['Mit deinem Einverständnis zähle ich die Besuche mit Google Analytics. Sonst nichts.', 'Mehr erfahren', 'Ablehnen', 'Zustimmen'],
    lb: ['Wann s du averstane bass, zielen ech d’Visitte mat Google Analytics. Soss näischt.', 'Méi gewuer ginn', 'Refuséieren', 'Acceptéieren'],
    vi: ['Nếu bạn đồng ý, tôi đếm lượt truy cập bằng Google Analytics. Ngoài ra không gì khác.', 'Tìm hiểu thêm', 'Từ chối', 'Đồng ý'],
    zh: ['如果你同意，我会用 Google Analytics 统计访问量，仅此而已。', '了解更多', '拒绝', '同意'],
    mr: ['तुझी संमती असेल, तर मी Google Analytics ने भेटी मोजतो. बाकी काहीही नाही.', 'अधिक जाणून घे', 'नकार', 'स्वीकार'],
    kok: ['तुजी मान्यताय आसल्यार हांव Google Analytics वरवीं भेटी मेजतां. दुसरें कांयच ना.', 'चड जाणून घे', 'न्हयकार', 'मान्य'],
    es: ['Si estás de acuerdo, cuento las visitas con Google Analytics. Nada más.', 'Saber más', 'Rechazar', 'Aceptar'],
    fon: ['Avec ton accord, je compte les visites avec Google Analytics. Rien d’autre.', 'En savoir plus', 'Refuser', 'Accepter']
  };
  var l = (document.documentElement.lang || 'fr').toLowerCase(), t = TEXTES[l] || TEXTES[l.split('-')[0]] || TEXTES.fr;

  function lire() { try { var v = JSON.parse(localStorage.getItem(CLE)); if (v && Date.now() - v.date < DUREE) return v.choix; } catch (e) {} return null; }
  function ecrire(c) { try { localStorage.setItem(CLE, JSON.stringify({ choix: c, date: Date.now() })); } catch (e) {} }
  function charge() {
    if (window.gtag) return;
    var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID; document.head.appendChild(s);
    window.dataLayer = window.dataLayer || []; window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date()); window.gtag('config', ID, { cookie_expires: 34128000 }); /* 13 mois, recommandation CNIL */
  }
  function efface() {
    document.cookie.split(';').forEach(function (c) {
      var nom = c.split('=')[0].trim();
      if (/^_ga/.test(nom)) ['', '; domain=.autourdunemousse.fr', '; domain=autourdunemousse.fr'].forEach(function (d) { document.cookie = nom + '=; Max-Age=0; path=/' + d; });
    });
  }
  function el(nom, a, texte) { var n = document.createElement(nom); for (var k in a) n.setAttribute(k, a[k]); if (texte) n.textContent = texte; return n; }
  function bandeau() {
    if (document.getElementById('consentement')) return;
    var b = el('div', { id: 'consentement', 'class': 'consentement', role: 'dialog', 'aria-label': 'Cookies' }), p = el('p', {}, t[0] + ' '), d = el('div', { 'class': 'consentement-boutons' });
    var plus = document.querySelector('.pied a[href*="mentions-legales"]');
    p.appendChild(el('a', { href: (plus ? plus.getAttribute('href') : 'mentions-legales.html') + '#cookies' }, t[1]));
    d.appendChild(el('button', { type: 'button', 'data-choix': 'refus' }, t[2])); d.appendChild(el('button', { type: 'button', 'data-choix': 'accord' }, t[3]));
    b.appendChild(p); b.appendChild(d); document.body.appendChild(b);
    b.addEventListener('click', function (e) {
      var c = e.target.getAttribute('data-choix'); if (!c) return;
      ecrire(c); b.remove(); if (c === 'accord') charge(); else { efface(); if (window.gtag) location.reload(); }
    });
  }
  var c = lire(); if (c === 'accord') charge(); else if (!c) bandeau();
  document.addEventListener('click', function (e) {
    if (!e.target.closest) return;
    if (e.target.closest('[data-gerer-cookies]')) { e.preventDefault(); try { localStorage.removeItem(CLE); } catch (x) {} bandeau(); }
    var x = window.gtag && e.target.closest('a[href^="mailto:"], [data-ia]');
    if (x) window.gtag('event', x.dataset.ia ? 'contact_ia_' + x.dataset.ia : 'contact_mail');
  });
})();
