// ============================================================
// StudyPath — onboarding wizard (start.html)
// Shows one step at a time, checks each step, and previews the plan.
// Without JavaScript the form still works: every step is shown and the server checks the answers.
// ============================================================
(function () {
  const form = document.getElementById('pathForm');
  if (!form) return;

  const steps = [...form.querySelectorAll('.step')];
  const dots = [...document.querySelectorAll('#stepDots span')];
  const errorBox = document.getElementById('stepError');
  const summary = document.getElementById('planSummary');
  const LIMITS = { deadline: [7, 365, 'days'], minutes: [15, 480, 'minutes'] };
  let current = 0;

  form.classList.add('js');

  // ---------- reading answers ----------
  const radio = name => { const el = form.querySelector(`input[name="${name}"]:checked`); return el ? el.value : ''; };

  function numberAnswer(name) {
    const value = radio(name);
    if (!value) return null;
    if (value !== 'custom') return Number(value);
    const text = form.elements[name + '_custom'].value.trim();
    const n = /^\d+$/.test(text) ? Number(text) : NaN;
    const [low, high] = LIMITS[name];
    return n >= low && n <= high ? n : null;
  }

  // ---------- custom number boxes ----------
  function syncCustom() {
    form.querySelectorAll('.custom-row').forEach(row => {
      row.classList.toggle('visible', radio(row.dataset.customFor) === 'custom');
    });
  }

  // ---------- one check per step ----------
  const checks = [
    () => radio('role') ? '' : 'Choose who you are to continue.',
    () => radio('level') ? '' : 'Choose your level to continue.',
    () => radio('goal') ? '' : 'Choose what you are preparing for.',
    () => {
      if (numberAnswer('deadline') === null) {
        return radio('deadline') === 'custom'
          ? `Type a number of days from ${LIMITS.deadline[0]} to ${LIMITS.deadline[1]}.` : 'Choose how long you have.';
      }
      if (numberAnswer('minutes') === null) {
        return radio('minutes') === 'custom'
          ? `Type a number of minutes from ${LIMITS.minutes[0]} to ${LIMITS.minutes[1]}.` : 'Choose your daily time.';
      }
      return '';
    },
    () => radio('language') ? '' : 'Choose a programming language.',
  ];

  function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = !message;
  }

  function hoursText(minutes) {
    const h = Math.floor(minutes / 60), m = minutes % 60;
    return h && m ? `${h} h ${m} min` : h ? `${h} h` : `${m} min`;
  }

  function updateSummary() {
    const days = numberAnswer('deadline'), mins = numberAnswer('minutes');
    const goal = radio('goal'), lang = radio('language');
    summary.textContent = days && mins && goal && lang
      ? `${days}-day ${goal.toLowerCase()} roadmap, ${hoursText(mins)} a day, in ${lang}.` : '';
  }

  function show(index) {
    current = Math.max(0, Math.min(steps.length - 1, index));
    steps.forEach((s, i) => s.classList.toggle('active', i === current));
    dots.forEach((d, i) => { d.classList.toggle('done', i < current); d.classList.toggle('active', i === current); });
    form.classList.toggle('first', current === 0);
    form.classList.toggle('last', current === steps.length - 1);
    showError('');
    updateSummary();
    const focusTarget = steps[current].querySelector('input[type="text"], input:checked, input');
    if (focusTarget && current > 0) focusTarget.focus({ preventScroll: true });
  }

  function next() {
    const message = checks[current]();
    if (message) { showError(message); return; }
    if (current < steps.length - 1) show(current + 1);
  }

  form.querySelector('[data-next]').addEventListener('click', next);
  form.querySelector('[data-back]').addEventListener('click', () => show(current - 1));

  form.addEventListener('change', () => { syncCustom(); showError(''); updateSummary(); });
  form.addEventListener('input', updateSummary);

  // Enter moves forward instead of submitting early.
  form.addEventListener('keydown', e => {
    if (e.key === 'Enter' && e.target.tagName === 'INPUT' && current < steps.length - 1) {
      e.preventDefault();
      next();
    }
  });

  form.addEventListener('submit', e => {
    for (let i = 0; i < checks.length; i++) {
      const message = checks[i]();
      if (message) { e.preventDefault(); show(i); showError(message); return; }
    }
  });

  syncCustom();
  show(0);
})();