{
  const q = document.getElementById('q');
  if (q) {
    const topic = document.getElementById('topic'), msg = document.getElementById('count');
    const items = [...document.querySelectorAll('.year li')].map(el => ({ el, text: el.textContent.toLowerCase(), t: el.dataset.t.split(' ') }));
    const years = [...document.querySelectorAll('.year')];
    document.getElementById('find').hidden = false;
    const run = () => {
      const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
      let n = 0;
      for (const i of items) {
        const ok = words.every(w => i.text.includes(w)) && (!topic.value || i.t.includes(topic.value));
        i.el.hidden = !ok; if (ok) n++;
      }
      for (const y of years) y.hidden = !y.querySelector('li:not([hidden])');
      msg.textContent = n ? '' : 'No papers match. Try fewer words or another topic.';
    };
    q.addEventListener('input', run); topic.addEventListener('input', run); run();
  }
}
