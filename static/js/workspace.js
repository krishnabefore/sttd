// ============================================================
// StudyPath — coding workspace (templates/problem.html)
// Editor, running code, results, hints, editorial, notes, resizable panels.
// ============================================================
(function () {
  const root = document.getElementById('workspace');
  if (!root) return;

  const SLUG = root.dataset.slug;
  const PATH = root.dataset.path || '';
  let tries = 0;                       // unsuccessful attempts so far, sent to the tutor
  const HINT_COUNT = Number(root.dataset.hintCount) || 0;
  const MEMORY_MEASURED = root.dataset.memoryMeasured === 'yes';
  const $ = id => document.getElementById(id);

  // ---------- safe storage (can throw in private windows) ----------
  const store = {
    get(key, fallback) { try { const v = localStorage.getItem(key); return v === null ? fallback : v; } catch (e) { return fallback; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* ignore */ } },
  };

  // ---------- starter code ----------
  const STARTERS = {
    'Python': 'import sys\n\n\ndef main():\n    data = sys.stdin.read().split()\n    # your code here\n\n\nmain()\n',
    'C++': '#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    // your code here\n    return 0;\n}\n',
    'Java': 'import java.util.*;\nimport java.io.*;\n\npublic class Main {\n    public static void main(String[] args) throws IOException {\n        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));\n        // your code here\n    }\n}\n',
    'JavaScript': "const lines = require('fs').readFileSync(0, 'utf8').split('\\n');\n// your code here\n",
  };
  const MODES = { 'Python': 'python', 'C++': 'text/x-c++src', 'Java': 'text/x-java', 'JavaScript': 'javascript' };
  const KEYWORDS = {
    'Python': 'and as assert break class continue def del elif else except finally for from global if import in is lambda not or pass raise return try while with yield True False None print input range len int str float list dict set tuple sorted sum min max abs enumerate zip map append extend pop sort split join strip sys stdin readline deque defaultdict Counter heapq bisect'.split(' '),
    'C++': 'auto bool break case char class const continue default do double else enum false float for if include int long namespace new nullptr private public return short signed sizeof static struct switch template this true typedef unsigned using vector void while string map set unordered_map unordered_set queue stack priority_queue pair make_pair push_back emplace_back begin end size sort reverse min max abs cin cout endl scanf printf'.split(' '),
    'Java': 'abstract boolean break byte case char class continue default do double else enum extends final float for if implements import int interface long new private protected public return short static super switch this throws try void while String System out println print ArrayList HashMap HashSet Scanner BufferedReader StringBuilder Arrays Collections Math length size get put add contains'.split(' '),
    'JavaScript': 'async await break case catch class const continue default do else export extends false finally for function if import in let new null of return super switch this throw true try typeof undefined var while yield console log require readFileSync split map filter reduce push pop slice splice sort join Math Number String Array Object Map Set parseInt length'.split(' '),
  };

  // ---------- editor (CodeMirror when it loaded, plain text box otherwise) ----------
  const box = $('codeBox');
  let cm = null;
  let lang = store.get('sp:lang', root.dataset.language || 'Python');
  const langSelect = $('langSelect');
  if (![...langSelect.options].some(o => o.value === lang && !o.disabled)) {
    const first = [...langSelect.options].find(o => !o.disabled);
    lang = first ? first.value : 'Python';
  }
  langSelect.value = lang;

  function completions(editor) {
    const cur = editor.getCursor();
    const line = editor.getLine(cur.line);
    let start = cur.ch;
    while (start > 0 && /[\w$]/.test(line.charAt(start - 1))) start--;
    const word = line.slice(start, cur.ch);
    if (word.length < 2) return null;
    const seen = new Set(), list = [];
    const add = w => { if (w !== word && w.startsWith(word) && !seen.has(w)) { seen.add(w); list.push(w); } };
    (KEYWORDS[lang] || []).forEach(add);
    (editor.getValue().match(/[A-Za-z_$][\w$]*/g) || []).forEach(add);
    list.sort();
    if (!list.length) return null;
    return { list: list.slice(0, 40), from: CodeMirror.Pos(cur.line, start), to: CodeMirror.Pos(cur.line, cur.ch) };
  }

  if (window.CodeMirror) {
    try {
      cm = CodeMirror.fromTextArea(box, {
        lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false,
        matchBrackets: true, autoCloseBrackets: true, lineWrapping: false,
        extraKeys: {
          'Tab': c => c.somethingSelected() ? c.indentSelection('add') : c.replaceSelection('    ', 'end'),
          'Shift-Tab': c => c.indentSelection('subtract'),
          'Ctrl-Enter': () => runCustom(),
          'Cmd-Enter': () => runCustom(),
          'Ctrl-Space': c => c.showHint({ hint: completions, completeSingle: false }),
        },
      });
      cm.on('inputRead', (c, change) => {
        if (change.origin === '+input' && /^[\w$]$/.test(change.text[0] || '') && !c.state.completionActive) {
          c.showHint({ hint: completions, completeSingle: false });
        }
      });
    } catch (e) { cm = null; }
  }
  if (!cm) {
    // plain text box: keep Tab for indentation and Ctrl+Enter to run
    box.addEventListener('keydown', e => {
      if (e.key === 'Tab') {
        e.preventDefault();
        const s = box.selectionStart, t = box.selectionEnd;
        box.value = box.value.slice(0, s) + '    ' + box.value.slice(t);
        box.selectionStart = box.selectionEnd = s + 4;
      } else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        runCustom();
      }
    });
  }

  const getCode = () => (cm ? cm.getValue() : box.value);
  const setCode = v => { if (cm) cm.setValue(v); else box.value = v; };
  const codeKey = l => `sp:code:${SLUG}:${l}`;

  function loadLanguage(newLang) {
    lang = newLang;
    store.set('sp:lang', lang);
    if (cm) cm.setOption('mode', MODES[lang]);
    setCode(store.get(codeKey(lang), STARTERS[lang]));
    if (cm) cm.refresh();
  }
  let saveTimer = null;
  function scheduleSave() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => store.set(codeKey(lang), getCode()), 400);
  }
  if (cm) cm.on('change', scheduleSave); else box.addEventListener('input', scheduleSave);

  langSelect.addEventListener('change', () => {
    store.set(codeKey(lang), getCode());     // keep what was written in the old language
    loadLanguage(langSelect.value);
  });
  $('resetBtn').addEventListener('click', () => {
    if (confirm('Replace your code with the starter template?')) { setCode(STARTERS[lang]); store.set(codeKey(lang), STARTERS[lang]); }
  });
  loadLanguage(lang);

  // ---------- tabs ----------
  function wireTabs(selector, attr, panelAttr) {
    const tabs = [...document.querySelectorAll(selector)];
    tabs.forEach(t => t.addEventListener('click', () => {
      tabs.forEach(x => x.classList.toggle('active', x === t));
      document.querySelectorAll(`[${panelAttr}]`).forEach(p => { p.hidden = p.getAttribute(panelAttr) !== t.dataset[attr]; });
    }));
    return name => { const t = tabs.find(x => x.dataset[attr] === name); if (t) t.click(); };
  }
  wireTabs('.pane-left .tab', 'tab', 'data-panel');
  const showConsole = wireTabs('[data-ctab]', 'ctab', 'data-cpanel');

  // ---------- small DOM helpers (all program output goes through textContent) ----------
  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function labelled(parent, label, value) {
    parent.appendChild(el('div', 'io-label', label));
    parent.appendChild(el('pre', null, value === '' ? '(empty)' : value));
  }

  // ---------- running code ----------
  const buttons = ['runBtn', 'samplesBtn', 'submitBtn'].map($);
  function setBusy(busy, text) {
    buttons.forEach(b => { b.disabled = busy; });
    $('statusText').textContent = busy ? text : '';
  }

  async function post(action, payload) {
    let res;
    try {
      res = await fetch(`/api/problems/${encodeURIComponent(SLUG)}/${action}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
      });
    } catch (e) {
      return { ok: false, error: 'Could not reach the server. Is it still running?' };
    }
    let data = {};
    try { data = await res.json(); } catch (e) { /* not JSON */ }
    if (!res.ok) return { ok: false, error: data.error || `The server returned an error (${res.status}).` };
    return { ok: true, data };
  }

  const STATUS_LABEL = { ok: 'Finished', runtime_error: 'Runtime Error', timeout: 'Time Limit Exceeded',
                         memory: 'Memory Limit Exceeded', output_limit: 'Output Limit Exceeded', compile_error: 'Compilation Error' };

  async function runCustom() {
    if (buttons[0].disabled) return;
    setBusy(true, 'Running...');
    const r = await post('run', { language: lang, code: getCode(), stdin: $('stdinBox').value, tries });
    setBusy(false);
    const out = $('outputBox');
    showConsole('output');
    if (!r.ok) { out.textContent = r.error; return; }
    const d = r.data;
    let text = '';
    if (d.status === 'compile_error') {
      text = 'Compilation Error\n\n' + d.compile_output;
    } else {
      text = d.stdout || '';
      if (d.stderr) text += (text && !text.endsWith('\n') ? '\n' : '') + '\n--- error output ---\n' + d.stderr;
      const mem = d.memory_mb == null ? '' : `, ${d.memory_mb} MB`;
      text += `\n\n[${STATUS_LABEL[d.status] || d.status} in ${d.time_ms} ms${mem}]`;
    }
    out.textContent = text;
    renderTutor(d.tutor, $('tutorRun'), false);
  }

  function renderResult(d, isSubmit) {
    const box = $('resultBox');
    box.replaceChildren();
    const accepted = d.verdict === 'Accepted';
    const v = el('div', 'verdict ' + (accepted ? 'pass' : 'fail'));
    v.appendChild(el('div', 'verdict-title', isSubmit ? d.verdict : (accepted ? 'All examples passed' : d.verdict)));
    v.appendChild(el('div', 'soft', d.message));
    const stats = el('div', 'stats');
    const stat = (label, value) => { const s = el('span'); s.append(label + ' '); s.appendChild(el('strong', null, value)); stats.appendChild(s); };
    stat('Passed', `${d.passed}/${d.total}`);
    if (d.runtime_ms != null) stat('Slowest case', `${d.runtime_ms} ms`);
    if (d.memory_mb != null) stat('Peak memory', `${d.memory_mb} MB`);
    else if (!MEMORY_MEASURED && d.runtime_ms != null) stat('Memory', 'not measured on this server');
    v.appendChild(stats);
    box.appendChild(v);

    if (d.compile_output) box.appendChild(el('pre', 'output', d.compile_output));

    const list = el('ul', 'cases');
    d.cases.forEach(c => {
      const li = el('li', 'case');
      const head = el('div', 'case-head');
      const mark = c.status === 'passed' ? ['ok', 'PASS'] : c.status === 'failed' ? ['bad', 'FAIL'] : ['skip', 'NOT RUN'];
      head.appendChild(el('span', 'case-mark ' + mark[0], mark[1]));
      head.appendChild(el('span', null, c.public ? `Example ${c.index}` : `Hidden case ${c.index}`));
      if (c.time_ms != null && c.status !== 'not run') head.appendChild(el('span', 'soft small', `${c.time_ms} ms`));
      if (c.status === 'failed') head.appendChild(el('span', 'error-note', c.verdict));
      li.appendChild(head);
      if (c.status === 'failed' && c.public) {
        const det = el('div', 'case-detail');
        labelled(det, 'Input', c.input);
        labelled(det, 'Expected output', c.expected);
        labelled(det, 'Your output', c.got);
        if (c.diff) det.appendChild(el('div', 'soft small', `First difference on output line ${c.diff.line}: expected "${c.diff.expected}", got "${c.diff.got}".`));
        if (c.stderr) labelled(det, 'Error output', c.stderr);
        li.appendChild(det);
      } else if (c.status === 'failed' && c.stderr) {
        const det = el('div', 'case-detail');
        labelled(det, 'Error output', c.stderr);
        li.appendChild(det);
      }
      list.appendChild(li);
    });
    box.appendChild(list);
  }

  // The tutor: questions, not answers. Shown under the verdict, or under the output of a plain Run.
  function renderTutor(t, parent, atTop) {
    if (!parent) return;
    const old = parent.querySelector('.tutor');
    if (old) old.remove();
    if (!t) return;
    const card = el('div', 'tutor' + (t.tone === 'good' ? ' tutor-good' : ''));
    card.appendChild(el('div', 'tutor-label', 'TUTOR'));
    card.appendChild(el('div', 'tutor-head', t.headline));
    (t.observations || []).forEach(o => card.appendChild(el('p', 'tutor-obs', o)));
    if (t.questions && t.questions.length) {
      const ul = el('ul', 'tutor-q');
      t.questions.forEach(q => ul.appendChild(el('li', null, q)));
      card.appendChild(ul);
    }
    if (t.next) card.appendChild(el('p', 'tutor-next', t.next));
    if (atTop) parent.insertBefore(card, parent.children[1] || null);
    else parent.appendChild(card);
  }

  // After a Submit from a roadmap link: say what happened to the roadmap.
  function showRoadmapNote(info) {
    if (!info) return;
    const note = el('div', 'roadmap-note' + (info.accepted ? ' done' : ''));
    if (info.accepted) {
      note.appendChild(el('strong', null, info.already ? 'Already marked as solved on your roadmap.' : 'Marked as solved on your roadmap.'));
      if (info.streak > 1) note.append(` ${info.streak}-day streak.`);
      if (info.note) note.appendChild(el('div', 'soft small', info.note));
    } else {
      note.appendChild(el('span', 'soft', 'This attempt was saved to your roadmap.'));
    }
    const link = el('a', null, 'Back to your roadmap');
    link.href = info.url;
    note.append(' ');
    note.appendChild(link);
    const box = $('resultBox');
    box.insertBefore(note, box.children[1] || null);
  }

  async function runTests(action) {
    if (buttons[0].disabled) return;
    setBusy(true, action === 'submit' ? 'Judging...' : 'Running examples...');
    const payload = { language: lang, code: getCode(), tries };
    if (action === 'submit' && PATH) payload.path = PATH;
    const r = await post(action, payload);
    setBusy(false);
    showConsole('result');
    const box = $('resultBox');
    if (!r.ok) { box.replaceChildren(el('p', 'error-note', r.error)); return; }
    renderResult(r.data, action === 'submit');
    renderTutor(r.data.tutor, box, true);
    showRoadmapNote(r.data.roadmap);
    tries = r.data.verdict === 'Accepted' ? 0 : tries + 1;
  }

  $('runBtn').addEventListener('click', runCustom);
  $('samplesBtn').addEventListener('click', () => runTests('samples'));
  $('submitBtn').addEventListener('click', () => runTests('submit'));

  // ---------- hints (one at a time, fetched when asked for) ----------
  let hintsShown = 0;
  const hintBtn = $('hintBtn');
  function updateHintButton() {
    if (hintsShown >= HINT_COUNT) hintBtn.hidden = true;
    else hintBtn.textContent = `Show hint ${hintsShown + 1} of ${HINT_COUNT}`;
  }
  hintBtn.addEventListener('click', async () => {
    hintBtn.disabled = true;
    try {
      const res = await fetch(`/api/problems/${encodeURIComponent(SLUG)}/hint/${hintsShown + 1}`);
      if (res.ok) {
        const d = await res.json();
        const card = el('div', 'hint-card');
        card.appendChild(el('div', 'hint-no', `HINT ${d.n} OF ${d.total}`));
        card.appendChild(el('div', null, d.hint));
        $('hintList').appendChild(card);
        hintsShown++;
      }
    } catch (e) { /* leave the button so they can retry */ }
    hintBtn.disabled = false;
    updateHintButton();
  });
  if (HINT_COUNT === 0) hintBtn.hidden = true;

  // ---------- editorial (locked until asked for) ----------
  $('editorialBtn').addEventListener('click', async () => {
    const btn = $('editorialBtn');
    btn.disabled = true;
    try {
      const res = await fetch(`/api/problems/${encodeURIComponent(SLUG)}/editorial`);
      if (!res.ok) throw new Error('failed');
      const d = await res.json();
      const text = $('editorialText');
      text.replaceChildren();
      d.editorial.split('\n\n').forEach(p => text.appendChild(el('p', null, p)));
      $('editorialCode').textContent = d.solution;
      $('editorialLocked').hidden = true;
      $('editorialBody').hidden = false;
    } catch (e) {
      btn.disabled = false;
      btn.textContent = 'Could not load it. Try again';
    }
  });

  // ---------- notes (this browser only) ----------
  const notes = $('notesBox');
  notes.value = store.get(`sp:notes:${SLUG}`, '');
  notes.addEventListener('input', () => store.set(`sp:notes:${SLUG}`, notes.value));

  // ---------- resizable panels ----------
  const divider = $('divider');
  const savedLeft = Number(store.get('sp:leftPct', ''));
  const clampPct = p => Math.min(70, Math.max(25, p));
  function setLeft(p) {
    root.style.setProperty('--left', clampPct(p) + '%');
    if (cm) cm.refresh();
  }
  if (savedLeft) setLeft(savedLeft);
  divider.addEventListener('pointerdown', e => {
    e.preventDefault();
    divider.setPointerCapture(e.pointerId);
    divider.classList.add('dragging');
    const move = ev => {
      const r = root.getBoundingClientRect();
      setLeft(((ev.clientX - r.left) / r.width) * 100);
    };
    const up = () => {
      divider.classList.remove('dragging');
      divider.removeEventListener('pointermove', move);
      divider.removeEventListener('pointerup', up);
      store.set('sp:leftPct', parseFloat(getComputedStyle(root).getPropertyValue('--left')) || 46);
    };
    divider.addEventListener('pointermove', move);
    divider.addEventListener('pointerup', up);
  });
  divider.addEventListener('keydown', e => {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    e.preventDefault();
    const cur = parseFloat(getComputedStyle(root).getPropertyValue('--left')) || 46;
    setLeft(cur + (e.key === 'ArrowRight' ? 3 : -3));
    store.set('sp:leftPct', parseFloat(getComputedStyle(root).getPropertyValue('--left')));
  });
})();