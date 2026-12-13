(() => {
  const art = document.querySelector('.core');
  if (!art) return;
  const scene = art.querySelector('.scene');
  const nodes = [...art.querySelectorAll('.node')];
  const layers = art.querySelectorAll('.field');
  const notes = art.querySelectorAll('[data-info]');
  const reveal = art.querySelector('.reveal');
  let current = -1, pinned = -1, focus = -1, dismissed = -1, leaveTimer;
  function show(i) {
    clearTimeout(leaveTimer);
    leaveTimer=null;
    current = i;
    art.classList.toggle('engaged', i !== -1);
    art.querySelector('#hint').hidden = i !== -1;
    nodes.forEach((node,j) => {
      node.setAttribute('aria-expanded', String(j === i));
      layers[j].dataset.active = String(j === i);
      notes[j].hidden = j !== i;
    });
  }
  function dismiss() {
    dismissed = current;
    focus = pinned = -1;
    show(-1);
  }
  function depart() {
    if (current < 0 || pinned >= 0 || focus >= 0 || leaveTimer) return;
    leaveTimer = setTimeout(() => {
      leaveTimer = null;
      if (!reveal.matches(':hover') && pinned < 0 && focus < 0) show(-1);
    }, 340);
  }
  nodes.forEach((node,i) => {
    node.hidden = false;
    node.addEventListener('focus', () => {
      if (node.matches(':focus-visible')) {
        pinned = dismissed = -1;
        focus = i;
        show(i);
      }
    });
    node.addEventListener('blur', () => {
      focus = -1;
      if (pinned < 0 && !node.matches(':hover') && !reveal.matches(':hover')) show(-1);
    });
    node.addEventListener('click', () => {
      if (pinned === i) return dismiss();
      pinned = i;
      dismissed = -1;
      show(i);
    });
  });
  scene.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' || pinned >= 0 || focus >= 0) return;
    const distances = nodes.map(n => {
      const b = n.getBoundingClientRect();
      return Math.hypot(e.clientX-b.left-b.width/2,e.clientY-b.top-b.height/2);
    });
    if (dismissed >= 0 && distances[dismissed]>49) dismissed=-1;
    const nearest = distances.indexOf(Math.min(...distances));
    const hoveringTitle = current >= 0 && nodes[current].contains(e.target);
    if (hoveringTitle || (nearest !== dismissed && distances[nearest]<=34)) {
      if (!hoveringTitle && current !== nearest) show(nearest);
      clearTimeout(leaveTimer);
      leaveTimer = null;
    } else if (current >= 0 && distances[current] <=49) {
      clearTimeout(leaveTimer);
      leaveTimer = null;
    } else {
      if (e.movementY > 0) { clearTimeout(leaveTimer); leaveTimer = null; }
      depart();
    }
  });
  reveal.addEventListener('pointerenter', () => { clearTimeout(leaveTimer); leaveTimer=null; });
  reveal.addEventListener('pointerleave',depart);
  scene.addEventListener('pointerleave',() => { dismissed=-1; depart(); });
  document.addEventListener('keydown', e => { if(e.key==='Escape') dismiss(); });
  document.addEventListener('pointerdown', e => {
    if (!scene.contains(e.target) && !reveal.contains(e.target) || e.target===scene) dismiss();
  });
  art.addEventListener('focusout', e => {
    if (e.relatedTarget && !art.contains(e.relatedTarget)) dismiss();
  });
  show(-1);
  if (!window.IntersectionObserver) return;
  const [yaw0,pitch0,depth] = art.dataset.pose.split(',').map(Number);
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
    fields.forEach((g,i) => {
      const [u,v] = g.dataset.anchor.split(',');
      g.setAttribute('transform', `rotate(${(x*.8+y*.6)*(i-1.4)*1.25} ${u} ${v})`);
    });
    if (sides.length) {
      const yaw = yaw0+x*.125, pitch = pitch0-y*.075;
      const dx = -depth*Math.tan(yaw), dy = depth*Math.tan(pitch)/Math.cos(yaw);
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
    const rect = scene.getBoundingClientRect();
    const unit = n => Math.min(1,Math.max(-1,2*n-1));
    aim(unit((e.clientX-rect.left)/rect.width),unit((e.clientY-rect.top)/rect.height));
    clearTimeout(timer);
    timer = setTimeout(settle,850);
  }
  function sync() {
    reset();
    const on = !paused && !reduced.matches;
    button.disabled = reduced.matches;
    art.classList.toggle('still',!on);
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
  scene.addEventListener('pointermove',follow,{passive:true});
  scene.addEventListener('pointerdown',follow,{passive:true});
  art.addEventListener('pointerleave',e => {if (e.pointerType==='mouse') settle();});
  art.addEventListener('pointercancel',settle);
  sync();
})();
