/* Adds and removes entries, and redraws the resume beside the form while you type. */
(() => {
  const form = document.getElementById('builder'), sheet = document.getElementById('live');
  if (!form) return;
  const make = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  let dirty = false;

  /* ---------- entries ---------- */
  document.querySelectorAll('[data-set]').forEach(set => {
    const name = set.dataset.set, list = set.querySelector('.entries'), total = form.elements[`${name}-TOTAL_FORMS`];
    const max = +form.elements[`${name}-MAX_NUM_FORMS`].value, add = set.querySelector('.add');
    const shown = () => [...list.children].filter(e => !e.classList.contains('gone'));
    const limit = () => { add.disabled = shown().length >= max; };
    add.addEventListener('click', () => {
      const holder = document.createElement('div'); holder.innerHTML = set.querySelector('template').innerHTML.replaceAll('__prefix__', total.value);
      const entry = holder.firstElementChild; total.value = +total.value + 1; list.append(entry); entry.querySelector('input:not([type=hidden]),textarea').focus(); limit(); draw();
    });
    list.addEventListener('click', e => {
      if (!e.target.matches('.del')) return; const entry = e.target.closest('.entry'), before = shown(), at = before.indexOf(entry);
      entry.querySelector('input[name$="-DELETE"]').checked = true; entry.classList.add('gone'); dirty = true; limit(); draw();
      (before[at + 1]?.querySelector('input:not([type=hidden])') || add).focus();
    });
    limit();
  });

  /* ---------- live page ---------- */
  const value = n => form.elements[n]?.value.trim() || '';
  const month = d => /^\d{4}-\d{2}/.test(d) ? new Date(d + 'T12:00').toLocaleDateString('en', { month: 'short', year: 'numeric' }) : '';
  const entries = name => [...form.querySelectorAll(`[data-set="${name}"] .entry:not(.gone)`)].map(e => {
    const o = {}; e.querySelectorAll('input,textarea').forEach(i => { o[i.name.split('-').pop()] = i.value.trim(); }); return o;
  });
  const lines = text => { const ul = make('ul'); text.split('\n').map(l => l.replace(/^[\s•*-]+/, '').trim()).filter(Boolean).forEach(l => ul.append(make('li', l))); return ul; };
  const section = (title, nodes) => nodes.length ? [make('h2', title), ...nodes] : [];
  function draw() {
    const head = make('header'), who = make('div'), contact = make('p', '', 'contact');
    ['email', 'phone', 'linkedin_url'].map(n => value('profile-' + n)).filter(Boolean).forEach(t => contact.append(make('span', t.replace(/^https?:\/\/(www\.)?/, ''))));
    who.append(make('h1', value('profile-full_name') || 'Your name'), contact); head.append(who);
    const photo = document.getElementById('photo'), clear = form.elements['profile-profile_pic-clear'];
    if (photo?.src && !photo.hidden && !clear?.checked) { const i = make('img'); i.src = photo.src; i.alt = ''; head.append(i); }
    const jobs = entries('experience').filter(x => x.job_title || x.company || x.description).sort((a, b) => b.start_date.localeCompare(a.start_date)).map(x => {
      const d = make('div', '', 'job'), h = make('h3', [x.job_title, x.company].filter(Boolean).join(', ')), when = x.start_date ? `${month(x.start_date)} to ${month(x.end_date) || 'now'}` : '';
      if (when) h.prepend(make('span', when, 'when')); d.append(h, lines(x.description)); return d;
    });
    const schools = entries('education').filter(x => x.degree || x.institution).sort((a, b) => b.graduation_date.localeCompare(a.graduation_date)).map(x => {
      const d = make('div', '', 'job'), h = make('h3', [x.degree, x.institution].filter(Boolean).join(', ')); if (x.graduation_date) h.prepend(make('span', month(x.graduation_date), 'when')); d.append(h); if (x.details) d.append(make('p', x.details)); return d;
    });
    const names = n => entries(n).map(x => x.name).filter(Boolean), skills = names('skill'), certs = names('certification'), about = value('profile-summary');
    const body = [...section('Summary', about ? [make('p', about)] : []), ...section('Experience', jobs), ...section('Education', schools), ...section('Skills', skills.length ? [make('p', skills.join(', '))] : []), ...section('Certificates', certs.length ? [lines(certs.join('\n'))] : [])];
    sheet.replaceChildren(head, ...(body.length ? body : [make('p', 'Your resume appears here while you type.', 'faint')]));
  }
  form.addEventListener('input', () => { dirty = true; draw(); });
  form.elements['profile-profile_pic']?.addEventListener('change', e => {
    const file = e.target.files[0], photo = document.getElementById('photo'); if (!file) return;
    URL.revokeObjectURL(photo.src); photo.src = URL.createObjectURL(file); photo.hidden = false; draw();
  });
  document.getElementById('photo')?.addEventListener('error', e => { e.target.hidden = true; draw(); });
  form.addEventListener('submit', () => { dirty = false; });
  addEventListener('beforeunload', e => { if (dirty) e.preventDefault(); });
  draw(); document.querySelector('.bad input,.bad textarea')?.focus();
})();
