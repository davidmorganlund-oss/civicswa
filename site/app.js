/* CivicsWA calendar page. Reads data/events.json and data/status.json,
   which the nightly pipeline writes. Everything runs in the browser. */
(function () {
  'use strict';

  // Language: the page's <html lang> picks the strings. Pages in a language
  // folder (es/) set data-base="../" so data and guide links still resolve.
  var LANG = (document.documentElement.lang || 'en').slice(0, 2);
  var BASE = document.documentElement.getAttribute('data-base') || '';
  var LOCALE = LANG === 'es' ? 'es-US' : 'en-US';
  var ES = {
    'All': 'Todo', 'Councils and commissions': 'Concejos y comisiones', 'Public hearings': 'Audiencias públicas',
    'State Legislature': 'Legislatura estatal', 'School boards': 'Juntas escolares', 'Libraries': 'Bibliotecas', 'Other': 'Otro',
    'Time not listed': 'Hora no indicada', 'Cancelled': 'Cancelada', 'Regular schedule: confirm first': 'Horario habitual: confirme antes',
    'On the agenda': 'En la agenda', 'Read the agenda': 'Ver la agenda', 'Details from the host': 'Detalles del organizador',
    'Add to my calendar': 'Agregar a mi calendario', 'Testify or sign in': 'Testificar o registrar su opinión (en inglés)',
    'How to take part': 'Cómo participar', 'Copy link': 'Copiar enlace', 'Link copied': 'Enlace copiado',
    'Pacific': 'Pacífico', 'Usually meets': 'Reunión habitual', 'Report a problem': 'Reportar un problema',
    'CivicsWA: problem with a meeting listing': 'CivicsWA: problema con una reunión',
    'What looks wrong (time moved, cancelled, wrong place, something else)?': '¿Qué está mal (cambió la hora, se canceló, lugar equivocado, otra cosa)?',
    'Copy this link:': 'Copie este enlace:', 'Open link': 'Abrir enlace', 'Meeting link': 'Enlace de la reunión', 'Hide cancelled meetings': 'Ocultar reuniones canceladas',
    'Subscribe to State Legislature committee meetings': 'Suscribirse a las reuniones de comités de la Legislatura',
    'Pick your county above to subscribe to its meetings. Or follow the Legislature’s committee meetings in your own calendar app.':
      'Elija su condado arriba para suscribirse a sus reuniones. O siga las reuniones de comités de la Legislatura en su propia aplicación de calendario.',
    'Nothing of this type is listed for these dates. Try another filter or show more weeks.':
      'No hay nada de este tipo para estas fechas. Pruebe otro filtro o muestre más semanas.',
    'No events are loaded yet. The calendar fills in after its first nightly run.': 'Todavía no hay reuniones cargadas.',
    'All of Washington': 'Todo Washington', 'Pick your county': 'Elija su condado', 'Choose a county first': 'Primero elija un condado',
    'The county posts its meetings and agendas on its own website. Until we can add them here, that’s the place to check.':
      'El condado publica sus reuniones y agendas en su propio sitio web. Hasta que podamos agregarlas aquí, consulte ese sitio.',
    'See what the calendar covers': 'Vea qué cubre el calendario',
    'The calendar could not be loaded. Please try again later.': 'No se pudo cargar el calendario. Inténtelo más tarde.',
    'No committee agenda lists bills right now. Bill hearings show up here once the Legislature schedules them, mostly during the session that starts each January.':
      'Ninguna agenda de comité incluye proyectos de ley en este momento. Las audiencias aparecerán aquí cuando la Legislatura las programe, sobre todo durante la sesión que comienza cada enero.',
    'Look up any bill on the Legislature’s site': 'Busque cualquier proyecto de ley en el sitio de la Legislatura (en inglés)',
    'bill': 'proyecto de ley', 'bills': 'proyectos de ley', 'on this agenda': 'en esta agenda',
    'Closed to the public': 'Cerrada al público', 'Includes a closed session': 'Incluye una sesión cerrada',
    'An executive session: the board meets in private on matters the law allows, such as personnel or legal advice. Any final decision has to be made in an open meeting.':
      'Sesión ejecutiva: la junta se reúne en privado sobre los asuntos que la ley permite, como personal o asesoría legal. Cualquier decisión final tiene que tomarse en una reunión abierta.',
    'Part of this meeting is a closed executive session. The rest is open as usual, and any final decision has to be made in open session.':
      'Parte de esta reunión es una sesión ejecutiva cerrada. El resto está abierto como siempre, y cualquier decisión final tiene que tomarse en sesión abierta.',
    'Agenda not posted here yet. Check back closer to the date.': 'La agenda todavía no está publicada aquí. Vuelva a revisar cerca de la fecha.',
    'This week across Washington': 'Esta semana en todo Washington',
    'A few meetings worth knowing about across Washington this week. Pick your county above to see everything near you.':
      'Algunas reuniones que vale la pena conocer en Washington esta semana. Elija su condado arriba para ver todo lo que hay cerca de usted.',
    'See every meeting across Washington': 'Ver todas las reuniones de Washington',
    'These post their meetings and agendas only on their own sites, which ask automated readers like ours not to copy them. Check there:':
      'Estos publican sus reuniones y agendas solo en sus propios sitios, que piden a lectores automáticos como el nuestro que no las copien. Consulte ahí (en inglés):',
    'This one posts its meetings and agendas only on its own site, which asks automated readers like ours not to copy them. Check there:':
      'Este publica sus reuniones y agendas solo en su propio sitio, que pide a lectores automáticos como el nuestro que no las copien. Consulte ahí (en inglés):'
  };
  function T(s) { return LANG === 'es' && ES[s] ? ES[s] : s; }
  // Spanish pages link to the Spanish guides in es/guides/.
  function guide(name) { return (LANG === 'es' ? '' : BASE) + 'guides/' + name + '.html'; }

  var CATEGORIES = [
    { id: 'all', label: 'All' },
    { id: 'council', label: 'Councils and commissions' },
    { id: 'hearing', label: 'Public hearings' },
    { id: 'legislature', label: 'State Legislature' },
    { id: 'school', label: 'School boards' },
    { id: 'library', label: 'Libraries' },
    { id: 'other', label: 'Other' }
  ];
  var LABELS = { legislature: 'State Legislature', council: 'Councils and commissions', hearing: 'Public hearings', school: 'School boards', library: 'Libraries', other: 'Other' };

  // The visitor's county and city, shared with the Engage guides' "Near you"
  // boxes and the representatives lookup. Kept in this browser only.
  var KEY = 'civicswa.place';
  function loadPlace() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function savePlace(p) { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) { /* private mode */ } }
  function slug(c) { return c.toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, ''); }

  var state = { events: [], sources: [], local: {}, connected: null, cat: 'all', county: '', city: '', extra: 0, full: false, q: '', focus: '', showCancelled: false };
  var $ = function (id) { return document.getElementById(id); };

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }
  function safeUrl(url) { return /^https?:\/\//i.test(url || '') ? url : ''; }
  // Links the page builds itself: web, email, calendar download, or a page on this site.
  function safeHref(url) { url = String(url || ''); return /^(https?:\/\/|mailto:|data:text\/calendar[;,])/i.test(url) || !/^[a-z][a-z0-9+.-]*:/i.test(url) ? url : ''; }

  // Event times arrive as local Pacific wall-clock ISO strings; read the parts
  // directly so the page shows Olympia time wherever the visitor is.
  function parts(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(iso);
    return { y: +m[1], mo: +m[2], d: +m[3], h: +m[4], mi: +m[5], key: m[1] + '-' + m[2] + '-' + m[3] };
  }
  function clock(p) {
    var h = p.h % 12 || 12;
    return h + (p.mi ? ':' + String(p.mi).padStart(2, '0') : '') + (p.h < 12 ? ' AM' : ' PM');
  }
  function dayLabel(p) {
    return new Date(p.y, p.mo - 1, p.d).toLocaleDateString(LOCALE, { weekday: 'long', month: 'long', day: 'numeric' });
  }
  function todayKey() {
    var s = new Date().toLocaleDateString('en-CA', { timeZone: 'America/Los_Angeles' });
    return s.slice(0, 10);
  }
  function addDays(key, n) {
    var d = new Date(key + 'T12:00:00Z');
    d.setUTCDate(d.getUTCDate() + n);
    return d.toISOString().slice(0, 10);
  }

  // A county view opens on this week; the statewide list on two weeks.
  // "Show more" adds two weeks at a time.
  function span() { return (state.county ? 7 : 14) + state.extra; }
  // Executive sessions are closed to the public. A title that is only an
  // executive session is closed; one that adds it to a regular meeting is partly closed.
  var EXEC = /\bexecutive sessions?\b/i;
  function closedKind(e) {
    if (!EXEC.test(e.title || '')) return '';
    return /^\s*executive sessions?\b/i.test(e.title) || !/\b(meeting|with|followed by|regular|work session|public hearing)\b/i.test(e.title) ? 'closed' : 'part';
  }

  // Cancelled meetings and recesses stay out of the list unless someone asks
  // for them: a week of "Cancelled" cards buries the meetings that happen.
  function visible(cat, keepCancelled) {
    var from = todayKey(), to = addDays(from, span());
    cat = cat || state.cat;
    return state.events.filter(function (e) {
      var key = e.start.slice(0, 10);
      if (key < from || key > to) return false;
      if (cat !== 'all' && e.category !== cat) return false;
      if (state.q && !matches(e, state.q)) return false;
      if (e.cancelled && !state.showCancelled && !keepCancelled) return false;
      // Legislature meetings belong to everyone: they show statewide, and in a
      // county view when the "State Legislature" filter is on.
      if (e.county === 'Statewide') return !state.county || cat === 'legislature';
      if (state.county && e.county !== state.county) return false;
      if (state.city && e.area !== 'countywide' && e.area !== state.city) return false;
      return true;
    });
  }

  // Search looks at the meeting name, the host, the place and agenda items.
  function matches(e, q) {
    var bills = (e.bills || []).map(function (b) { return b.id + ' ' + b.id.replace(/\s+/g, '') + ' ' + b.about; }).join(' ');
    var hay = [e.title, e.host, e.location, (e.highlights || []).join(' '), e.agenda_text || '', e.area, bills].join(' ').toLowerCase();
    return q.toLowerCase().split(/\s+/).filter(Boolean).every(function (w) { return hay.indexOf(w) !== -1; });
  }
  var SCHEDULE_PREFIX = 'From the regular meeting schedule';

  // "HB 1001", "sb5002", "ESSB 5187", "HJR 4200": a search for one bill.
  function looksLikeBill(q) { return /^(?:[a-z]{0,3}[hs]b|[hs]j[rm]|[hs]cr)\s*\d{3,4}$/i.test(q.trim()); }
  // Between sessions no agenda carries bills, so a bill search can't match.
  // Say that plainly instead of "no meetings match".
  function noBillsYet() {
    var p = el('p', 'empty', T('No committee agenda lists bills right now. Bill hearings show up here once the Legislature schedules them, mostly during the session that starts each January.') + ' ');
    var a = el('a', null, T('Look up any bill on the Legislature’s site'));
    a.href = 'https://leg.wa.gov/bills-meetings-and-session/bills'; a.rel = 'noopener';
    p.appendChild(a);
    p.appendChild(document.createTextNode('.'));
    return p;
  }

  // Keep the place, filter and search in the address bar so the view can be
  // shared or bookmarked ("?county=King&city=Seattle"). Nothing is sent
  // anywhere: the address only changes in this browser.
  function syncUrl() {
    if (!window.history || !history.replaceState) return;
    var qs = [];
    var add = function (k, v) { if (v) qs.push(k + '=' + encodeURIComponent(v).replace(/%20/g, '+')); };
    add('county', state.county); add('city', state.city);
    add('cat', state.cat !== 'all' ? state.cat : ''); add('q', state.q);
    try { history.replaceState(null, '', location.pathname + (qs.length ? '?' + qs.join('&') : '')); } catch (e) { /* file: pages */ }
  }
  function param(name) {
    var m = new RegExp('[?&]' + name + '=([^&#]*)').exec(location.search);
    if (!m) return null;
    try { return decodeURIComponent(m[1].replace(/\+/g, ' ')).trim().slice(0, 80); } catch (e) { return null; }
  }

  function icsLink(e) {
    var p = parts(e.start);
    var stamp = function (q) { return '' + q.y + String(q.mo).padStart(2, '0') + String(q.d).padStart(2, '0'); };
    var esc = function (s) { return String(s || '').replace(/([\\;,])/g, '\\$1').replace(/\n/g, '\\n'); };
    var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//CivicsWA//EN', 'BEGIN:VEVENT', 'UID:' + e.id + '@civicswa'];
    if (e.all_day) {
      lines.push('DTSTART;VALUE=DATE:' + stamp(p));
    } else {
      var t = function (q) { return stamp(q) + 'T' + String(q.h).padStart(2, '0') + String(q.mi).padStart(2, '0') + '00'; };
      lines.push('DTSTART;TZID=America/Los_Angeles:' + t(p));
      if (e.end) lines.push('DTEND;TZID=America/Los_Angeles:' + t(parts(e.end)));
    }
    lines.push('SUMMARY:' + esc(e.title + ' (' + e.host + ')'), 'LOCATION:' + esc(e.location), 'URL:' + (safeUrl(e.url) || ''), 'END:VEVENT', 'END:VCALENDAR');
    return 'data:text/calendar;charset=utf-8,' + encodeURIComponent(lines.join('\r\n'));
  }

  // Hosts often paste a raw web address into the note ("Register to Attend:
  // https://us02web.zoom.us/..."). Show it as a short link so it can't spill
  // across the card, and keep long notes to a couple of lines.
  function noteNode(note) {
    var p = el('p', 'note');
    var budget = 220;
    note.split(/(https?:\/\/[^\s<>"']+)/).forEach(function (part) {
      if (!part) return;
      if (/^https?:\/\//.test(part)) {
        var url = part.replace(/[.,;:)\]]+$/, '');
        var host = '';
        try { host = new URL(url).hostname.replace(/^www\./, ''); } catch (err) { return; }
        // A shortened address (bit.ly and the like) says nothing about where it goes.
        var short = /^(bit\.ly|tinyurl\.com|t\.co|ow\.ly|buff\.ly|rb\.gy|is\.gd|goo\.gl|shorturl\.at|tiny\.cc)$/.test(host);
        var a = el('a', null, short ? T('Meeting link') : T('Open link') + ' (' + host + ')');
        a.href = url;
        a.rel = 'noopener';
        p.appendChild(a);
        return;
      }
      if (budget <= 0) return;
      part = part.replace(/\*+/g, '');
      var text = part.length > budget ? part.slice(0, budget - 1) + '…' : part;
      budget -= text.length;
      p.appendChild(document.createTextNode(text));
    });
    return p;
  }

  // Bills on a Legislature agenda, each linked to its summary page. Searching
  // for a bill number opens this list so the match is visible.
  function billList(e) {
    var year = e.start.slice(0, 4);
    var box = el('details', 'bills');
    var n = e.bills.length;
    box.appendChild(el('summary', null, n + ' ' + T(n === 1 ? 'bill' : 'bills') + ' ' + T('on this agenda')));
    if (state.q && /\d/.test(state.q)) box.open = true;
    var ul = el('ul');
    e.bills.forEach(function (b) {
      var li = el('li');
      var a = el('a', null, b.id);
      a.href = 'https://app.leg.wa.gov/billsummary?BillNumber=' + encodeURIComponent(b.id.replace(/^\D+\s*/, '')) + '&Year=' + year;
      a.rel = 'noopener';
      li.appendChild(a);
      li.appendChild(document.createTextNode((b.kind ? ' · ' + b.kind : '') + (b.about ? ': ' + b.about : '')));
      ul.appendChild(li);
    });
    box.appendChild(ul);
    return box;
  }

  function card(e) {
    var p = parts(e.start);
    var closed = closedKind(e);
    var art = el('article', 'event' + (e.cancelled ? ' is-cancelled' : '') + (closed === 'closed' ? ' is-closed' : '') + (state.focus === e.id ? ' is-focus' : ''));
    art.id = 'm-' + e.id;
    // The time, with its zone under it as on CivicsID and CivicsOR (all of
    // Washington is on Pacific time).
    var when = el('div', 'when', e.all_day ? T('Time not listed') : clock(p));
    if (!e.all_day) when.appendChild(el('small', null, T('Pacific')));
    art.appendChild(when);

    var what = el('div', 'what');
    what.appendChild(el('span', 'tag' + (e.cancelled ? ' cancelled' : ''), e.cancelled ? T('Cancelled') : T(LABELS[e.category] || 'Other')));
    if (!e.cancelled && closed) what.appendChild(el('span', 'tag closed', T(closed === 'closed' ? 'Closed to the public' : 'Includes a closed session')));
    var scheduled = e.regular || (e.note || '').indexOf(SCHEDULE_PREFIX) === 0;
    if (!e.cancelled && scheduled) what.appendChild(el('span', 'tag schedule', T('Usually meets')));
    what.appendChild(el('h3', null, e.title));
    what.appendChild(el('p', 'meta', e.host + (e.location ? ' · ' + e.location : '')));
    if (e.highlights && e.highlights.length) {
      var box = el('div', 'agenda');
      box.appendChild(el('p', 'agenda-label', T('On the agenda')));
      var ul = el('ul');
      e.highlights.forEach(function (h) { ul.appendChild(el('li', null, h)); });
      if (e.highlights_more) ul.appendChild(el('li', 'more-items', LANG === 'es' ? ('y ' + e.highlights_more + ' ' + (e.highlights_more === 1 ? 'punto más' : 'puntos más')) : ('and ' + e.highlights_more + ' more ' + (e.highlights_more === 1 ? 'item' : 'items'))));
      box.appendChild(ul);
      what.appendChild(box);
    }
    if (e.bills && e.bills.length) what.appendChild(billList(e));
    if (closed && !e.cancelled) what.appendChild(el('p', 'note quiet-note', T(closed === 'closed'
      ? 'An executive session: the board meets in private on matters the law allows, such as personnel or legal advice. Any final decision has to be made in an open meeting.'
      : 'Part of this meeting is a closed executive session. The rest is open as usual, and any final decision has to be made in open session.')));
    if (e.note) what.appendChild(noteNode(e.note));
    // Meetings that take decisions post an agenda first. Say so when we don't
    // have one yet, so a missing link reads as "not yet", not as broken.
    var hasItems = (e.highlights && e.highlights.length) || (e.bills && e.bills.length);
    if (!e.cancelled && !closed && !scheduled && !hasItems && !safeUrl(e.agenda_url) && e.category !== 'library' && e.category !== 'other') {
      what.appendChild(el('p', 'note quiet-note', T('Agenda not posted here yet. Check back closer to the date.')));
    }

    // The links sit on one row under the text; "Copy link" and "Report a
    // problem" are the small ones at the end.
    var actions = el('p', 'actions');
    var link = function (href, text, download, cls) {
      var a = el('a', cls || null, text);
      a.href = safeHref(href);
      a.setAttribute('aria-label', text + ': ' + e.title + ', ' + dayLabel(p));
      if (download) a.download = download; else a.rel = 'noopener';
      actions.appendChild(a);
    };
    // When the agenda lives on the meeting's own page, one link is enough.
    if (safeUrl(e.agenda_url)) link(safeUrl(e.agenda_url), T('Read the agenda'));
    if (safeUrl(e.url) && e.url !== e.agenda_url) link(safeUrl(e.url), T('Details from the host'));
    if (!e.cancelled && closed !== 'closed') link(icsLink(e), T('Add to my calendar'), 'civicswa-event.ics');
    if (!e.cancelled && e.category === 'legislature' && /public hearing/i.test(e.note || '')) link('https://app.leg.wa.gov/csi', T('Testify or sign in'));
    if (!e.cancelled && closed !== 'closed') link(guide(e.category === 'legislature' ? 'weigh-in-on-a-state-bill' : 'speak-at-a-public-meeting'), T('How to take part'));
    var share = el('button', 'share', T('Copy link'));
    share.type = 'button';
    share.setAttribute('aria-label', T('Copy link') + ': ' + e.title + ', ' + dayLabel(p));
    share.addEventListener('click', function () {
      var url = location.origin + location.pathname + '?m=' + encodeURIComponent(e.id);
      var done = function () { share.textContent = T('Link copied'); setTimeout(function () { share.textContent = T('Copy link'); }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { prompt(T('Copy this link:'), url); });
      else prompt(T('Copy this link:'), url);
    });
    actions.appendChild(share);
    // A prefilled email to BarNone, so clerks and residents can flag a change.
    var body = T('What looks wrong (time moved, cancelled, wrong place, something else)?') + '\n\n\n----\n' + e.title + '\n' + dayLabel(p) +
      (e.all_day ? '' : ', ' + clock(p)) + '\n' + (e.host || '') + '\nSource: ' + (e.source || '') + (safeUrl(e.url) ? '\n' + e.url : '');
    link('mailto:admin@barnoneinc.org?subject=' + encodeURIComponent(T('CivicsWA: problem with a meeting listing')) + '&body=' + encodeURIComponent(body), T('Report a problem'), null, 'report');
    what.appendChild(actions);
    art.appendChild(what);
    return art;
  }

  // With no county picked and nothing searched, the list opens on a handful of
  // this week's meetings from across the state instead of all of them: ones
  // with agenda items, bills or public hearings first, no more than one per host.
  function picks() {
    var from = todayKey(), to = addDays(from, 7), now = Date.now();
    var score = function (e) {
      return (e.highlights && e.highlights.length ? 4 : 0) + (e.bills && e.bills.length ? 4 : 0) + (e.category === 'hearing' ? 3 : 0) +
        (safeUrl(e.agenda_url) ? 1 : 0) + (e.category === 'council' || e.category === 'school' || e.category === 'legislature' ? 1 : 0) -
        ((e.note || '').indexOf(SCHEDULE_PREFIX) === 0 ? 2 : 0) - (e.all_day ? 1 : 0);
    };
    var pool = state.events.filter(function (e) {
      var key = e.start.slice(0, 10);
      return key >= from && key <= to && (e.all_day || !(Date.parse(e.start) < now)) && !e.cancelled && !closedKind(e) && e.category !== 'library' && e.category !== 'other';
    }).sort(function (a, b) { return score(b) - score(a) || (a.start < b.start ? -1 : 1); });
    // Spread the picks across the week: no more than two from any one day,
    // unless the week is too thin to fill six that way.
    var hosts = {}, counties = {}, days = {}, out = [];
    [2, 7].forEach(function (perDay) {
      pool.forEach(function (e) {
        var day = e.start.slice(0, 10);
        if (out.length >= 6 || hosts[e.host] || (counties[e.county] || 0) >= 2 || (days[day] || 0) >= perDay) return;
        hosts[e.host] = true; counties[e.county] = (counties[e.county] || 0) + 1; days[day] = (days[day] || 0) + 1;
        out.push(e);
      });
    });
    return out;
  }
  function showingPicks() { return !state.county && !state.q && state.cat === 'all' && !state.full && !state.focus; }

  // The line above the highlights, with the way to the full statewide list.
  function viewNote(on) {
    var box = $('view-note');
    if (!box) {
      box = el('div', 'view-note');
      box.id = 'view-note';
      box.appendChild(el('p', null, T('A few meetings worth knowing about across Washington this week. Pick your county above to see everything near you.')));
      var all = el('button', 'more', T('See every meeting across Washington'));
      all.type = 'button';
      all.addEventListener('click', function () {
        state.full = true; render();
        var h = $('heading'); h.setAttribute('tabindex', '-1'); h.focus();
      });
      box.appendChild(all);
      $('list').parentNode.insertBefore(box, $('list'));
    }
    box.hidden = !on;
  }

  // Before a county is picked, the county menu asks for one. Once a county
  // is picked, the same first choice reads as the way back to the whole state.
  function labelAll() {
    var o = $('county') && $('county').options[0];
    if (o && o.value === '') o.text = state.county ? T('All of Washington') : T('Pick your county');
  }

  function render() {
    labelAll();
    var list = $('list');
    list.textContent = '';
    var highlightsOnly = showingPicks(), chosen = highlightsOnly ? picks() : null;
    // Too few to be worth a highlights view: show the full list instead.
    if (chosen && chosen.length < 3) { highlightsOnly = false; chosen = null; }
    var rows = chosen ? chosen.sort(function (a, b) { return a.start < b.start ? -1 : a.start > b.start ? 1 : 0; }) : visible();
    var from = todayKey(), to = addDays(from, highlightsOnly ? 7 : span());
    var week = state.county && !state.q && !state.extra;
    var fmt = function (k) { return new Date(k + 'T12:00:00').toLocaleDateString(LOCALE, { month: 'short', day: 'numeric' }); };
    if (LANG === 'es') {
      $('range').textContent = highlightsOnly ? 'Algunas reuniones destacadas, del ' + fmt(from) + ' al ' + fmt(to)
        : fmt(from) + ' a ' + fmt(to) + ' · ' + rows.length + (rows.length === 1 ? ' reunión' : ' reuniones');
      $('heading').textContent = highlightsOnly ? T('This week across Washington')
        : (week ? 'Esta semana ' : 'Próximamente ') + (state.city ? 'en ' + state.city + ' y alrededores' : state.county ? 'en el condado de ' + state.county : 'en todo Washington');
    } else {
      $('range').textContent = highlightsOnly ? 'A few highlights, ' + fmt(from) + ' to ' + fmt(to)
        : fmt(from) + ' to ' + fmt(to) + ' · ' + rows.length + (rows.length === 1 ? ' event' : ' events');
      $('heading').textContent = highlightsOnly ? 'This week across Washington'
        : (week ? 'This week ' : 'Coming up ') + (state.city ? 'in and around ' + state.city : state.county ? 'in ' + state.county + ' County' : 'across Washington');
    }
    viewNote(highlightsOnly);
    // One county is the useful subscription. With no county picked, offer the
    // Legislature, which matters to everyone.
    var sub = $('subscribe'), connected = state.county && (!state.connected || state.connected[state.county]);
    sub.href = BASE + 'data/ics/' + encodeURIComponent(connected ? slug(state.county) : 'statewide') + '.ics';
    if ($('feed')) $('feed').href = BASE + 'data/feeds/' + encodeURIComponent(connected ? slug(state.county) : 'statewide') + '.xml';
    sub.textContent = connected ? (LANG === 'es' ? 'Suscribirse a las reuniones del condado de ' + state.county : 'Subscribe to ' + state.county + ' County meetings') : T('Subscribe to State Legislature committee meetings');
    $('subscribe-text').textContent = connected
      ? (LANG === 'es' ? 'Suscríbase una vez y las reuniones del condado de ' + state.county + ' aparecerán en la aplicación de calendario que ya usa.'
        : 'Subscribe once and ' + state.county + ' County meetings show up in the calendar app you already use.')
      : T('Pick your county above to subscribe to its meetings. Or follow the Legislature’s committee meetings in your own calendar app.');
    renderStatus();

    if (state.county && state.connected && !state.connected[state.county]) {
      list.appendChild(notConnected());
    } else if (!rows.length && state.q && looksLikeBill(state.q) && state.events.length &&
               !state.events.some(function (e) { return e.bills && e.bills.length; })) {
      list.appendChild(noBillsYet());
    } else if (!rows.length) {
      list.appendChild(el('p', 'empty', state.events.length
        ? (state.q ? (LANG === 'es' ? 'Ninguna reunión coincide con “' + state.q + '” en estas fechas. Pruebe otra palabra, un área más amplia o más semanas.'
          : 'No meetings match “' + state.q + '” for these dates. Try another word, a wider area or more weeks.')
          : T('Nothing of this type is listed for these dates. Try another filter or show more weeks.'))
        : T('No events are loaded yet. The calendar fills in after its first nightly run.')));
    }
    var lastDay = '';
    rows.forEach(function (e) {
      var p = parts(e.start);
      if (p.key !== lastDay) { list.appendChild(el('h3', 'day', dayLabel(p))); lastDay = p.key; }
      list.appendChild(card(e));
    });

    // How many cancelled meetings are being left out, with a way to see them.
    if (!highlightsOnly) {
      var off = visible(null, true).filter(function (e) { return e.cancelled; }).length;
      if (off) {
        var tog = el('button', 'more cancelled-toggle', state.showCancelled ? T('Hide cancelled meetings')
          : (LANG === 'es' ? 'Mostrar ' + off + (off === 1 ? ' reunión cancelada' : ' reuniones canceladas')
            : 'Show ' + off + ' cancelled ' + (off === 1 ? 'meeting' : 'meetings')));
        tog.type = 'button';
        tog.addEventListener('click', function () { state.showCancelled = !state.showCancelled; render(); });
        list.appendChild(tog);
      }
    }

    // A banner about one part of the state (data-counties) steps aside once
    // someone picks a county it doesn't cover.
    document.querySelectorAll('[data-counties]').forEach(function (b) {
      b.hidden = !!state.county && b.getAttribute('data-counties').split(',').indexOf(state.county) === -1;
    });

    var links = state.county && !highlightsOnly ? portals() : [];
    if (links.length) list.appendChild(portalsCard(links));

    structuredData((highlightsOnly ? visible() : rows).slice(0, 40));

    var lastKey = state.events.length ? state.events[state.events.length - 1].start.slice(0, 10) : from;
    $('more').hidden = highlightsOnly || to >= lastKey;
    // Only offer filters that have meetings for this place right now.
    Array.prototype.forEach.call($('chips').children, function (b) {
      var c = b.dataset.cat;
      b.hidden = c !== 'all' && c !== state.cat && !visible(c).length;
      b.setAttribute('aria-pressed', String(c === state.cat));
    });
  }

  // Event markup for search engines, for the meetings on screen.
  function structuredData(rows) {
    var old = document.getElementById('ld-events');
    if (old) old.remove();
    if (!rows.length) return;
    var tag = document.createElement('script');
    tag.type = 'application/ld+json';
    tag.id = 'ld-events';
    tag.textContent = JSON.stringify(rows.map(function (e) {
      return {
        '@context': 'https://schema.org', '@type': 'Event', name: e.title + ' (' + e.host + ')',
        startDate: e.start, endDate: e.end || undefined,
        eventStatus: 'https://schema.org/' + (e.cancelled ? 'EventCancelled' : 'EventScheduled'),
        eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
        location: { '@type': 'Place', name: e.location || e.host, address: (e.area !== 'countywide' ? e.area + ', ' : '') + (e.county !== 'Statewide' ? e.county + ' County, ' : '') + 'WA' },
        organizer: { '@type': 'GovernmentOrganization', name: e.host, url: safeUrl(e.url) || undefined },
        isAccessibleForFree: true, url: location.origin + location.pathname + '?m=' + encodeURIComponent(e.id)
      };
    }));
    document.head.appendChild(tag);
  }

  // data/calendar.json leaves out fields at their default value, and an end
  // time equal to the start (pipeline/build.py, slim_events). Fill them back in.
  function unpack(e) {
    var defaults = { agenda_url: '', note: '', location: '', url: '', cancelled: false, all_day: false };
    Object.keys(defaults).forEach(function (k) { if (!(k in e)) e[k] = defaults[k]; });
    if (!('end' in e)) e.end = e.start;
    return e;
  }
  // The trimmed calendar file, or the full events.json until the nightly build has written it.
  function loadEvents(base) {
    return fetch(base + 'data/calendar.json').then(function (r) {
      if (!r.ok) throw new Error('no calendar.json');
      return r.json();
    }).catch(function () {
      return fetch(base + 'data/events.json').then(function (r) { return r.json(); });
    }).then(function (data) {
      data.events = (data.events || []).map(unpack);
      return data;
    });
  }

  // The search box filters as you type, so pressing Enter shouldn't reload the page.
  var searchForm = $('search');
  if (searchForm) searchForm.addEventListener('submit', function (ev) { ev.preventDefault(); });

  function setup() {
    var q = $('q'), timer;
    q.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () { state.q = q.value.trim(); syncUrl(); render(); }, 200);
    });
    CATEGORIES.forEach(function (c) {
      var b = el('button', 'chip', T(c.label));
      b.type = 'button';
      b.dataset.cat = c.id;
      b.addEventListener('click', function () { state.cat = c.id; syncUrl(); render(); });
      $('chips').appendChild(b);
    });
    $('more').addEventListener('click', function () { state.extra += 14; render(); });
    $('county').addEventListener('change', function () {
      state.county = $('county').value; state.city = ''; state.extra = 0;
      savePlace({ county: state.county }); fillCities(); syncUrl(); render();
    });
    $('city').addEventListener('change', function () {
      state.city = $('city').value;
      savePlace({ county: state.county, city: state.city }); syncUrl(); render();
    });
  }

  // Counties and cities come from the sources we read, so the lists only
  // offer places that have meetings here.
  function fillCounties() {
    var counties = {};
    state.sources.forEach(function (s) { if (s.county !== 'Statewide' && s.state !== 'link') counties[s.county || 'Thurston'] = true; });
    var all = Object.keys(state.local.counties || {});
    if (!all.length) all = Object.keys(counties);
    var sel = $('county');
    sel.textContent = '';
    sel.appendChild(new Option(T('All of Washington'), ''));
    labelAll();
    all.sort().forEach(function (c) {
      sel.appendChild(new Option((LANG === 'es' ? 'Condado de ' + c + (counties[c] ? '' : ' (solo enlaces)') : c + ' County' + (counties[c] ? '' : ' (links only)')), c, false, c === state.county));
    });
    if (all.indexOf(state.county) === -1) state.county = '';
    sel.value = state.county;
    state.connected = counties;
    var n = Object.keys(counties).length;
    $('coverage').textContent = n >= 39
      ? (LANG === 'es' ? 'Reuniones de los 39 condados de Washington.' : 'Meetings from all 39 Washington counties.')
      : (LANG === 'es' ? 'Reuniones de ' + n + ' de los 39 condados de Washington hasta ahora, y enlaces para el resto.'
        : 'Meetings from ' + n + ' of Washington’s 39 counties so far, and links for the rest.');
  }

  // For a county whose calendar we can't read yet, point to its own page.
  function notConnected() {
    var c = state.county, info = (state.local.counties || {})[c] || {};
    var box = el('div', 'card notice-card');
    box.appendChild(el('h3', null, LANG === 'es' ? 'Todavía no podemos leer el calendario de reuniones del condado de ' + c : 'We can’t read ' + c + ' County’s meeting calendar yet'));
    box.appendChild(el('p', null, T('The county posts its meetings and agendas on its own website. Until we can add them here, that’s the place to check.')));
    var href = safeUrl(info.meetings) || safeUrl(info.site);
    if (href) {
      var a = el('a', 'link', LANG === 'es' ? 'Reuniones y agendas del condado de ' + c : c + ' County meetings and agendas');
      a.href = href; a.rel = 'noopener';
      box.appendChild(a);
    }
    var cov = el('a', 'link', T('See what the calendar covers'));
    cov.href = (LANG === 'es' ? '' : BASE) + 'coverage.html';
    box.appendChild(cov);
    return box;
  }
  // Places whose sites ask automated readers to stay out: their meetings
  // aren't copied here, so point to their own agenda pages instead.
  function portals() {
    return state.sources.filter(function (s) {
      return s.state === 'link' && s.homepage && s.county === state.county &&
        (!state.city || !s.area || s.area.toLowerCase() === state.city.toLowerCase());
    }).sort(function (a, b) { return a.name.localeCompare(b.name); });
  }
  function portalsCard(rows) {
    var box = el('div', 'card notice-card portals');
    var where = state.city || (LANG === 'es' ? 'el condado de ' + state.county : state.county + ' County');
    box.appendChild(el('h3', null, (LANG === 'es' ? 'Más reuniones en ' : 'More meetings in ') + where));
    box.appendChild(el('p', null, T(rows.length === 1
      ? 'This one posts its meetings and agendas only on its own site, which asks automated readers like ours not to copy them. Check there:'
      : 'These post their meetings and agendas only on their own sites, which ask automated readers like ours not to copy them. Check there:')));
    var ul = el('ul', 'portal-links');
    rows.forEach(function (s) {
      var a = el('a', 'link', s.name);
      a.href = s.homepage; a.rel = 'noopener';
      if (LANG === 'es') a.hreflang = 'en';
      var li = el('li'); li.appendChild(a); ul.appendChild(li);
    });
    box.appendChild(ul);
    return box;
  }
  function fillCities() {
    var cities = {};
    state.events.forEach(function (e) { if (e.county === state.county && e.area !== 'countywide') cities[e.area] = true; });
    var sel = $('city');
    sel.textContent = '';
    sel.appendChild(new Option(state.county ? (LANG === 'es' ? 'Cualquier lugar del condado de ' + state.county : 'Anywhere in ' + state.county + ' County') : T('Choose a county first'), ''));
    Object.keys(cities).sort().forEach(function (c) { sel.appendChild(new Option(c, c, false, c === state.city)); });
    if (!cities[state.city]) state.city = '';
    sel.value = state.city;
    sel.disabled = !state.county;
  }

  function renderStatus() {
    var status = state.status;
    if (!status) return;
    var when = new Date(status.generated);
    if (!isNaN(when)) $('updated').textContent = (LANG === 'es' ? 'Actualizado el ' : 'Last refreshed ') + when.toLocaleDateString(LOCALE, { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'America/Los_Angeles' }) + '.';
  }

  var place = loadPlace();
  var wanted = (location.search.match(/[?&]cat=([a-z]+)/) || [])[1];
  if (wanted && CATEGORIES.some(function (c) { return c.id === wanted; })) state.cat = wanted;
  state.county = place.county || '';
  state.city = place.city || '';
  // A shared link names its own place and search; it wins over what this
  // browser had saved, without replacing the saved place.
  var linkCounty = param('county'), linkCity = param('city'), linkQ = param('q');
  if (linkCounty !== null) { state.county = linkCounty; state.city = linkCity || ''; }
  if (linkQ) { state.q = linkQ; $('q').value = linkQ; }
  setup();
  Promise.all([
    loadEvents(BASE),
    fetch(BASE + 'data/status.json').then(function (r) { return r.json(); }).catch(function () { return { sources: [] }; }),
    fetch(BASE + 'data/local.json').then(function (r) { return r.json(); }).catch(function () { return {}; })
  ]).then(function (res) {
    state.local = res[2] || {};
    state.events = (res[0].events || []).map(function (e) { e.county = e.county || 'Thurston'; return e; });
    state.status = res[1];
    state.sources = res[1].sources || [];
    // Links are forgiving about capitals: "?county=king" finds King.
    var same = function (a, b) { return String(a).toLowerCase() === String(b).toLowerCase(); };
    if (linkCounty) {
      Object.keys(state.local.counties || {}).forEach(function (c) { if (same(c, state.county.replace(/\s+county$/i, ''))) state.county = c; });
      state.events.some(function (e) { if (e.county === state.county && same(e.area, state.city)) { state.city = e.area; return true; } return false; });
    }
    fillCounties();
    // A shared link to one meeting: show it, whatever place or filter this
    // browser had saved, and bring it into view.
    var m = (location.search.match(/[?&]m=([A-Za-z0-9_-]+)/) || [])[1];
    var hit = m && state.events.filter(function (e) { return e.id === m; })[0];
    if (hit) {
      state.focus = hit.id; state.cat = 'all';
      state.county = hit.county === 'Statewide' ? '' : hit.county;
      state.city = hit.area !== 'countywide' ? hit.area : '';
      var ahead = Math.ceil((new Date(hit.start.slice(0, 10) + 'T12:00:00Z') - new Date(todayKey() + 'T12:00:00Z')) / 864e5);
      if (ahead > span()) state.extra = ahead - span() + state.extra;
      $('county').value = state.county;
    }
    fillCities();
    if (!hit) syncUrl();   // a link to one meeting keeps its own address
    render();
    if (hit) {
      var node = document.getElementById('m-' + hit.id);
      if (node) { node.scrollIntoView({ block: 'center' }); node.setAttribute('tabindex', '-1'); node.focus({ preventScroll: true }); }
    }
  }).catch(function () {
    $('list').textContent = '';
    $('list').appendChild(el('p', 'empty', T('The calendar could not be loaded. Please try again later.')));
  });
})();
