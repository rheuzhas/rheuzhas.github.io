// Categories use the exact score; two decimals are shown.
const calc = {
  basdai: (q1, q2, q3, q4, q5, q6) => (q1 + q2 + q3 + q4 + (q5 + q6) / 2) / 5,
  asdasCRP: (back, duration, global, peripheral, crp) => 0.12 * back + 0.06 * duration + 0.11 * global + 0.07 * peripheral + 0.58 * Math.log(Math.max(crp, 2) + 1),
  asdasESR: (back, duration, global, peripheral, esr) => 0.08 * back + 0.07 * duration + 0.11 * global + 0.09 * peripheral + 0.29 * Math.sqrt(esr),
  asdasState: s => s < 1.3 ? 'Inactive disease' : s < 2.1 ? 'Low disease activity' : s <= 3.5 ? 'High disease activity' : 'Very high disease activity',
  das28CRP: (tender, swollen, global, crp) => 0.56 * Math.sqrt(tender) + 0.28 * Math.sqrt(swollen) + 0.014 * global + 0.36 * Math.log(crp + 1) + 0.96,
  das28ESR: (tender, swollen, global, esr) => 0.56 * Math.sqrt(tender) + 0.28 * Math.sqrt(swollen) + 0.014 * global + 0.70 * Math.log(esr),
  das28State: s => s < 2.6 ? 'Remission' : s <= 3.2 ? 'Low disease activity' : s <= 5.1 ? 'Moderate disease activity' : 'High disease activity',
  ideal: (cm, base) => base + 2.3 * (cm / 2.54 - 60),
  bsa: (cm, kg) => Math.sqrt(cm * kg / 3600)
};
{
  const form = document.querySelector('.calc'), out = document.getElementById('out'), said = document.getElementById('said');
  const $ = id => document.getElementById(id);
  let note = [];

  // Reads a number box: null if empty; records an error if outside the allowed range.
  const read = (id, name, errors) => {
    const el = $(id);
    if (el.validity.badInput) { errors.push(`${name} must be a number`); return null; }
    if (el.value === '') return null;
    const v = Number(el.value), lo = Number(el.min), hi = Number(el.max);
    if (v < lo || v > hi) { errors.push(`${name} must be between ${lo} and ${hi}`); return null; }
    if (el.step === '1' && !Number.isInteger(v)) { errors.push(`${name} must be a whole number`); return null; }
    return v;
  };
  const pick = name => { const el = form.querySelector(`input[name="${name}"]:checked`); return el ? Number(el.value) : null; };
  const line = (cls, text) => { const p = document.createElement('p'); p.className = cls; p.textContent = text; out.append(p); };
  const score = (name, value, ...details) => {
    const d = document.createElement('div'); d.className = 'score';
    const s = document.createElement('span'), b = document.createElement('b');
    s.textContent = name; b.textContent = value; d.append(s, b);
    details = details.filter(Boolean);
    details.forEach((t, i) => { const x = document.createElement('span'); if (i) x.className = 'd'; x.textContent = t; d.append(x); });
    out.append(d);
    note.push([`${name} ${value}`, ...details].join(', '));
  };
  const change = (now, before, dp) => {
    if (before === null) return '';
    const c = now - before;
    if (Math.abs(c) < 0.5 / 10 ** dp) return 'No change from previous score';
    return `${c < 0 ? 'Down' : 'Up'} ${Math.abs(c).toFixed(dp)} from previous score`;
  };

  const run = {
    asdas(errors) {
      const [q1, q2, q3, q4, q5, q6] = ['q1', 'q2', 'q3', 'q4', 'q5', 'q6'].map(pick);
      const crp = read('crp', 'CRP', errors), esr = read('esr', 'ESR', errors);
      const was = read('b-asdas', 'Previous ASDAS', errors), wasB = read('b-basdai', 'Previous BASDAI', errors);
      const all = [q1, q2, q3, q4, q5, q6].every(v => v !== null);
      const basdai = all ? calc.basdai(q1, q2, q3, q4, q5, q6) : null;
      const swap = $('nopg').checked, global = swap ? basdai : pick('pg');
      const missing = [];
      if (q2 === null) missing.push('question 2');
      if (q3 === null) missing.push('question 3');
      if (q6 === null) missing.push('question 6');
      if (global === null) missing.push(swap ? 'all six questions' : 'patient global');
      if (crp === null && esr === null) missing.push('CRP or ESR');
      if (missing.length) line('wait', `ASDAS still needs: ${missing.join(', ')}.`);
      else for (const [name, s] of [['ASDAS-CRP', crp === null ? null : calc.asdasCRP(q2, q6, global, q3, crp)], ['ASDAS-ESR', esr === null ? null : calc.asdasESR(q2, q6, global, q3, esr)]]) {
        if (s === null) continue;
        const r = s, fall = was === null ? 0 : was - r + 1e-9;
        score(name, r.toFixed(2), calc.asdasState(r), change(r, was, 2), fall >= 2 ? 'Major improvement' : fall >= 1.1 ? 'Clinically important improvement' : '', swap ? 'BASDAI used in place of patient global' : '');
      }
      if (basdai === null) line('wait', 'BASDAI still needs: all six questions.');
      else score('BASDAI', basdai.toFixed(1), change(basdai, wasB, 1));
      if (crp !== null) note.push(`CRP ${crp} mg/L`);
      if (esr !== null) note.push(`ESR ${esr} mm/h`);
    },
    das28(errors) {
      const t = read('tjc', 'Tender joints', errors), s = read('sjc', 'Swollen joints', errors), g = read('pg100', 'Patient global', errors);
      const crp = read('crp', 'CRP', errors), esr = read('esr', 'ESR', errors), was = read('b-das', 'Previous DAS28', errors);
      const missing = [];
      if (t === null) missing.push('tender joints');
      if (s === null) missing.push('swollen joints');
      if (g === null) missing.push('patient global');
      if (crp === null && esr === null) missing.push('CRP or ESR');
      if (missing.length) return line('wait', `DAS28 still needs: ${missing.join(', ')}.`);
      for (const [name, v] of [['DAS28-CRP', crp === null ? null : calc.das28CRP(t, s, g, crp)], ['DAS28-ESR', esr === null ? null : calc.das28ESR(t, s, g, esr)]]) {
        if (v === null) continue;
        const r = v;
        score(name, r.toFixed(2), calc.das28State(r), change(r, was, 2));
      }
      note.push(`Tender joints ${t}, swollen joints ${s}, patient global ${g} mm`);
      if (crp !== null) note.push(`CRP ${crp} mg/L`);
      if (esr !== null) note.push(`ESR ${esr} mm/h`);
    },
    weight(errors) {
      const cm = read('cm', 'Height in cm', errors), kg = read('kg', 'Weight in kg', errors);
      if (cm === null || kg === null) return line('wait', `Still needs: ${[cm === null && 'height', kg === null && 'weight'].filter(Boolean).join(' and ')}.`);
      score('BMI', (kg / (cm / 100) ** 2).toFixed(1), 'kg/m²');
      score('Body surface area', calc.bsa(cm, kg).toFixed(2), 'm²');
      if (cm < 152.4) return line('wait', 'Ideal body weight is not calculated for height under 5 feet.');
      for (const [who, base] of [['men', 50], ['women', 45.5]]) {
        const i = calc.ideal(cm, base);
        score(`Ideal body weight, ${who}`, `${i.toFixed(1)} kg`, kg > i ? `Adjusted body weight ${(i + 0.4 * (kg - i)).toFixed(1)} kg` : '');
      }
    }
  };

  const update = () => {
    const errors = []; note = []; out.textContent = ''; said.textContent = '';
    run[form.dataset.tool](errors);
    for (const e of errors) line('err', `${e}.`);
    $('copy').disabled = !out.querySelector('.score') || errors.length > 0;
  };

  if (form.dataset.tool === 'weight') {
    const set = (id, v) => { $(id).value = v; };
    const tidy = x => String(Number(x.toFixed(1)));
    // Rounds to 0.1 before splitting, so 182.8 cm never becomes "5 ft 12 in".
    const split = (total, size, a, b) => { const r = Math.round(total * 10) / 10, big = Math.floor(r / size); set(a, big); set(b, tidy(r - big * size)); };
    const join = (a, b, size, factor, to) => { const t = Number($(a).value) * size + Number($(b).value); set(to, t ? tidy(t * factor) : ''); };
    form.addEventListener('input', e => {
      const id = e.target.id, v = e.target.value;
      if (id === 'cm') v ? split(v / 2.54, 12, 'ft', 'in') : (set('ft', ''), set('in', ''));
      if (id === 'kg') v ? split(v / 0.45359237, 14, 'st', 'lb') : (set('st', ''), set('lb', ''));
      if (id === 'ft' || id === 'in') join('ft', 'in', 12, 2.54, 'cm');
      if (id === 'st' || id === 'lb') join('st', 'lb', 14, 0.45359237, 'kg');
    });
  }
  if ($('nopg')) form.addEventListener('change', e => {
    if (e.target.id === 'nopg' && e.target.checked) form.querySelectorAll('input[name="pg"]').forEach(r => { r.checked = false; });
    if (e.target.name === 'pg') $('nopg').checked = false;
    update();
  });
  form.addEventListener('input', update);
  form.addEventListener('submit', e => e.preventDefault());
  form.addEventListener('reset', () => setTimeout(update));
  $('copy').addEventListener('click', () => navigator.clipboard.writeText(note.join('. ') + '.').then(() => { said.textContent = 'Copied'; }, () => { said.textContent = 'Copying was blocked. Select the results and copy them.'; }));
  update();
}
