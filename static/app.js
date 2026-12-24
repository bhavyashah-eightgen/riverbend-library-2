(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function toast(msg) { var t = $('#toast'); if (t) t.textContent = msg; }

  // Tabs
  $$('.tabs').forEach(function (g) {
    var grp = g.getAttribute('data-group');
    $$('.tab', g).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.tab', g).forEach(function (x) { x.setAttribute('aria-selected', x === b ? 'true' : 'false'); });
        $$('.panel', g).forEach(function (p) { p.hidden = p.id !== grp + '-' + b.getAttribute('data-tab'); });
      });
    });
  });

  // List filter + sort
  var list = $('[data-list]');
  if (list) {
    var tbody = $('tbody', list), rows = $$('tr', tbody);
    var q = $('#q'), sort = $('#sort');
    var fl = { cat: $('#f-cat'), branch: $('#f-branch'), status: $('#f-status'), avail: $('#f-avail') };
    var apply = function () {
      var n = 0, term = q.value.trim().toLowerCase();
      var idx = parseInt(sort.value, 10);
      rows.sort(function (a, b) {
        var x = a.children[idx].textContent.trim(), y = b.children[idx].textContent.trim();
        var nx = parseFloat(x), ny = parseFloat(y);
        return (isNaN(nx) || isNaN(ny)) ? x.localeCompare(y) : nx - ny;
      }).forEach(function (r) { tbody.appendChild(r); });
      rows.forEach(function (r) {
        var ok = (!term || r.dataset.text.indexOf(term) >= 0) &&
          (!fl.cat || !fl.cat.value || r.dataset.cat === fl.cat.value) &&
          (!fl.branch || !fl.branch.value || r.dataset.branch === fl.branch.value) &&
          (!fl.status || !fl.status.value || r.dataset.status === fl.status.value) &&
          (!fl.avail || !fl.avail.checked || r.dataset.avail === '1');
        r.hidden = !ok; if (ok) n++;
      });
      $('#count').textContent = 'Showing ' + n + ' of ' + rows.length;
      $('#none').hidden = n > 0; list.querySelector('table').hidden = n === 0;
    };
    $$('.filters input, .filters select').forEach(function (c) { c.addEventListener('input', apply); c.addEventListener('change', apply); });
    apply();
  }

  // Modal dialog
  $$('[data-open]').forEach(function (b) {
    b.addEventListener('click', function () { var d = document.getElementById(b.getAttribute('data-open')); if (d && d.showModal) d.showModal(); });
  });
  $$('dialog').forEach(function (d) {
    d.addEventListener('close', function () { if (d.returnValue === 'ok') toast('Hold requested (demo: not saved).'); });
  });

  // Confirm before action
  $$('[data-confirm]').forEach(function (b) {
    b.addEventListener('click', function () { if (window.confirm(b.getAttribute('data-confirm'))) toast('Done (demo: nothing was saved).'); });
  });

  // Add-title form
  var form = $('#new-title');
  if (form) {
    var submit = $('#submit'), touched = {};
    var check = function () {
      var all = true;
      $$('input[required]:not([type=checkbox]), select[required]', form).forEach(function (el) {
        var ok = el.checkValidity() && el.value.trim() !== '';
        if (!ok) all = false;
        var m = $('.err[data-for="' + el.name + '"]'); if (m) m.hidden = ok || !touched[el.name];
      });
      if (!form.agree.checked) all = false;
      submit.disabled = !all;
      $('#submit-why').hidden = all;
    };
    $$('input, select', form).forEach(function (el) {
      el.addEventListener('input', check); el.addEventListener('change', check);
      el.addEventListener('blur', function () { touched[el.name] = true; check(); });
    });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var c = $('#confirmation'); c.hidden = false;
      c.textContent = 'Thanks. "' + form.title.value + '" was checked, but this demo does not save anything.';
    });
    check();
  }

  // Settings
  var reset = $('#reset');
  if (reset) {
    $('#s-large').addEventListener('change', function (ev) { document.body.classList.toggle('big', ev.target.checked); });
    $('#s-compact').addEventListener('change', function (ev) { $$('table').forEach(function (t) { t.classList.toggle('compact', ev.target.checked); }); });
    reset.addEventListener('click', function () {
      if (!window.confirm('Reset all settings to their defaults?')) return;
      $$('.toggles input').forEach(function (i) { i.checked = i.id === 's-email'; i.dispatchEvent(new Event('change')); });
      toast('Settings reset to defaults.');
    });
  }
})();
