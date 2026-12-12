(() => {
  const art = document.querySelector('.core');
  if (!art || !window.IntersectionObserver) return;
  const button = art.querySelector('#motion');
  const fields = art.querySelectorAll('.field');
  const solid = art.querySelector('#solid');
  const sides = art.querySelectorAll('.side');
  const points = art.querySelector('#face').points;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const rest = [solid, ...sides].map((el,i) => el.getAttribute(i ? 'points' : 'transform'));
  let visible = false, paused = false, frame = 0, timer = 0;
  let x = 0, y = 0, tx = 0, ty = 0;
  const active = () => visible && !document.hidden && !paused && !reduced.matches;
  function reset() {
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    frame = x = y = tx = ty = 0;
    fields.forEach(g => g.removeAttribute('transform'));
    solid.setAttribute('transform', rest[0]);
    sides.forEach((side,i) => side.setAttribute('points',rest[i+1]));
  }
  function draw() {
    frame = 0;
    if (!active()) return reset();
    x += (tx-x)*.145;
    y += (ty-y)*.145;
    const done = Math.abs(tx-x)+Math.abs(ty-y) < .002;
    if (done && !tx && !ty) return reset();
    fields.forEach((g,i) => g.setAttribute('transform',
      `translate(${x*(6+i*7)} ${y*(5+i*6)}) rotate(${(i-1)*x*2} 370 290)`));
    if (sides.length) {
      const yaw = -.28+x*.14, pitch = .14-y*.085;
      const dx = -28*Math.tan(yaw), dy = 28*Math.tan(pitch)/Math.cos(yaw);
      solid.setAttribute('transform',`matrix(${Math.cos(yaw)} ${Math.sin(yaw)*Math.sin(pitch)} 0 ${Math.cos(pitch)} 0 0)`);
      sides.forEach((side,i) => {
        const a = points[i+1], b = points[i+2];
        side.setAttribute('points',`${a.x},${a.y} ${b.x},${b.y} ${b.x+dx},${b.y+dy} ${a.x+dx},${a.y+dy}`);
      });
    }
    if (!done) frame = requestAnimationFrame(draw);
  }
  function aim(u,v) {
    if (!active()) return;
    tx = u; ty = v;
    if (!frame) frame = requestAnimationFrame(draw);
  }
  function settle() { clearTimeout(timer); aim(0,0); }
  function follow(e) {
    if (!active() || e.target === button || !e.isPrimary) return;
    const rect = art.getBoundingClientRect();
    const unit = n => Math.min(1,Math.max(-1,2*n-1));
    aim(unit((e.clientX-rect.left)/rect.width),unit((e.clientY-rect.top)/rect.height));
    clearTimeout(timer);
    timer = setTimeout(settle,850);
  }
  function sync() {
    reset();
    const on = !paused && !reduced.matches;
    button.disabled = reduced.matches;
    button.textContent = reduced.matches ? 'Reduced motion' : on ? 'Motion on' : 'Motion off';
    button.setAttribute('aria-pressed',String(on));
  }
  button.hidden = false;
  button.addEventListener('click',() => {paused = !paused; sync();});
  reduced.addEventListener('change',sync);
  document.addEventListener('visibilitychange',reset);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (!visible) reset();
  }).observe(art);
  art.addEventListener('pointermove',follow,{passive:true});
  art.addEventListener('pointerdown',follow,{passive:true});
  art.addEventListener('pointerleave',e => {if (e.pointerType==='mouse') settle();});
  art.addEventListener('pointercancel',settle);
  sync();
})();
