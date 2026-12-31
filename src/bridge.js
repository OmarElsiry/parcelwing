// The browser owns input, the audio device and best marks. MiniScript owns play.
(() => {
  const basePrint = Module.print, slot = 'omar-motion.parcelwing.1';
  const keys = {Space:1, Enter:1, KeyP:2, Escape:2, KeyR:3, KeyM:4,
                KeyL:5, KeyH:6, ArrowUp:7, ArrowDown:8, ArrowLeft:9, ArrowRight:10, KeyS:11};
  let queue = [], active = false, first = true, pointer = null, held = null;
  const calm = !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  let muted = false, gentle = calm, marks = Array(12).fill(0), last = 0;
  try {
    const obj = JSON.parse(localStorage.getItem(slot) || '{}');
    if (Array.isArray(obj.marks) && obj.marks.length === 12)
      marks = obj.marks.map(x => Number.isInteger(x) && x >= 0 && x <= 5 ? x : 0);
    if (typeof obj.gentle === 'boolean') gentle = obj.gentle;
    muted = obj.muted === true;
    if (Number.isInteger(obj.last) && obj.last >= 0 && obj.last < 12) last = obj.last;
  } catch {}
  function save() {
    try { localStorage.setItem(slot, JSON.stringify({muted, gentle, last, marks})); } catch {}
  }
  wingAudio.mute(muted);
  const clock = () => Math.round(performance.now());
  const enqueue = (k,x=0,y=0) => {
    if (!active) return;
    let row = [k,Math.round(x),Math.round(y),clock()];
    if (k===22 && queue.length && queue[queue.length-1][0]===22) queue.pop();
    if (queue.length < 90 || k<=0) queue.push(row);
  };
  function point(e,k) {
    const b = surface.getBoundingClientRect();
    enqueue(k, (e.clientX - b.left)*1280/b.width, (e.clientY - b.top)*720/b.height);
  }
  surface.addEventListener('pointerdown', e => {
    if (!active || e.button !== 0 || pointer !== null || held !== null) return;
    e.preventDefault(); wingAudio.unlock();
    pointer = e.pointerId;
    try { surface.setPointerCapture(pointer); } catch {}
    point(e,20);
  });
  surface.addEventListener('pointermove', e => {
    if (pointer === e.pointerId) point(e,22);
  });
  window.addEventListener('pointerup', e => {
    if (pointer !== e.pointerId) return;
    pointer=null; point(e,21);
  });
  for (const event of ['lostpointercapture','pointercancel']) {
    surface.addEventListener(event, e => {
      if (e.pointerId === pointer) {pointer=null; enqueue(-2);}
    });
  }
  window.addEventListener('keydown', e => {
    let key=keys[e.code];
    if (!active || key===undefined || e.ctrlKey || e.altKey || e.metaKey) return;
    e.preventDefault();
    if (e.repeat && ![7,8,9,10].includes(key)) return;
    if (key===1) {
      if (held!==null || pointer!==null) return;
      held=e.code;
    }
    wingAudio.unlock(); enqueue(key);
  }, true);
  window.addEventListener('keyup', e => {
    if (held===e.code) {held=null; enqueue(0);}
  }, true);
  function pause() {
    pointer=null; held=null; queue=[]; enqueue(-1); wingAudio.suspend();
  }
  window.addEventListener('blur',pause);
  document.addEventListener('visibilitychange',() => { if (document.hidden) pause(); });
  window.addEventListener('sodaready',() => {active=true;}, {once:true});
  Module.print = function(line) {
    if (line==='!poll') {
      const head=first?[clock(),+muted,+gentle,+calm,last,...marks]:[clock()];
      first=false;
      FS.writeFile('/assets/flight.txt',[head,...queue].map(row=>row.join(',')).join('\n'));
      queue=[];
      return;
    }
    if (!line.startsWith('!')) return basePrint(line);
    const [name,a,b]=line.slice(1).split(',');
    switch (name) {
    case 'cue': wingAudio.cue(a,+b||0); break;
    case 'scene': wingAudio.scene(+a); break;
    case 'save': marks[+a]=Math.max(marks[+a],+b); save(); break;
    case 'last': last=+a; save(); break;
    case 'mute': muted=!!+a; wingAudio.mute(muted); save(); break;
    case 'gentle': gentle=!!+a; save(); break;
    }
  };
})();
