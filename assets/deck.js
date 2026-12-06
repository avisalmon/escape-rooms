/* Slide deck engine. Next: Space, PageDown, ArrowLeft (Hebrew reads right to left), click on the left half.
   Back: PageUp, ArrowRight, click on the right half. N: teacher notes. F: full screen. Home/End. */
(function () {
  const deck = document.querySelector('.deck');
  const slides = [...deck.querySelectorAll('.slide')];
  const label = deck.dataset.title || document.title;
  slides.forEach((s, i) => {
    const f = document.createElement('div');
    f.className = 'foot';
    f.innerHTML = '<span>' + label + '</span><span class="num">' + (i + 1) + ' / ' + slides.length + '</span>';
    s.appendChild(f);
    const b = document.createElement('div');
    b.className = 'bar';
    b.style.width = ((i + 1) / slides.length * 100) + '%';
    s.appendChild(b);
  });
  let cur = 0;
  const show = (i) => {
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((s, k) => s.classList.toggle('on', k === cur));
    history.replaceState(null, '', '#' + (cur + 1));
  };
  const fit = () => {
    const k = Math.min(innerWidth / 1600, innerHeight / 900);
    deck.style.transform = 'translate(' + (innerWidth - 1600 * k) / 2 + 'px,' + (innerHeight - 900 * k) / 2 + 'px) scale(' + k + ')';
  };
  addEventListener('resize', fit);
  addEventListener('keydown', (e) => {
    const k = e.key;
    if ([' ', 'PageDown', 'ArrowLeft', 'ArrowDown', 'Enter'].includes(k)) { show(cur + 1); e.preventDefault(); }
    else if (['PageUp', 'ArrowRight', 'ArrowUp', 'Backspace'].includes(k)) { show(cur - 1); e.preventDefault(); }
    else if (k === 'Home') show(0);
    else if (k === 'End') show(slides.length - 1);
    else if (k === 'n' || k === 'N' || k === 'מ') document.body.classList.toggle('show-notes');
    else if (k === 'f' || k === 'F' || k === 'כ') {
      if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen();
    }
  });
  addEventListener('click', (e) => {
    if (e.target.closest('a, button')) return;
    show(e.clientX < innerWidth / 2 ? cur + 1 : cur - 1);
  });
  let x0 = null;
  addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  addEventListener('touchend', (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(dx > 0 ? cur + 1 : cur - 1);
    x0 = null;
  });
  const help = document.querySelector('.help');
  if (help) setTimeout(() => help.classList.add('gone'), 6000);
  fit();
  show((parseInt(location.hash.slice(1), 10) || 1) - 1);
})();
