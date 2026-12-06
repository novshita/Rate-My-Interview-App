/* Winter "glimmer" backdrop: drifting soft light orbs, twinkling sparkles, a snow-blue wash. Decorative only. */
(function () {
  var D = document, tries = 0;
  var css = '.gl-wrap{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:0}' +
    '.gl-wrap.gl-fixed{position:fixed;z-index:-1}' +
    '.gl-orb{position:absolute;border-radius:50%;animation:gl-float 18s ease-in-out infinite alternate}' +
    '@keyframes gl-float{from{transform:translate(0,0) scale(1)}to{transform:translate(28px,-36px) scale(1.12)}}' +
    '.gl-spk{position:absolute;width:3px;height:3px;border-radius:50%;background:#fff;box-shadow:0 0 8px 2px rgba(201,139,163,.55);animation:gl-tw 3.4s ease-in-out infinite}' +
    '@keyframes gl-tw{0%,100%{opacity:.1;transform:scale(.6)}50%{opacity:.95;transform:scale(1.25)}}' +
    '.gl-snow{position:absolute;left:0;right:0;bottom:0;height:34%;background:linear-gradient(rgba(208,215,228,0),rgba(208,215,228,.55))}' +
    'body.motion-paused .gl-orb,body.motion-paused .gl-spk{animation:none}body.motion-paused .gl-spk{opacity:.5}' +
    '@media (prefers-reduced-motion:reduce){.gl-orb,.gl-spk{animation:none}.gl-spk{opacity:.5}}';
  var ORBS = [[8, 12, 340, 'rgba(255,255,255,.7)', 22], [78, 8, 300, 'rgba(208,215,228,.65)', 26], [62, 52, 380, 'rgba(255,255,255,.55)', 20],
    [18, 62, 280, 'rgba(255,255,255,.5)', 24], [90, 70, 240, 'rgba(201,139,163,.2)', 19], [40, 30, 200, 'rgba(138,124,157,.18)', 28], [4, 88, 260, 'rgba(208,215,228,.6)', 23]];
  function mount() {
    /* the page runtime keeps the template inside a hidden <x-dc> until it mounts and removes it; touching the DOM before that corrupts the template */
    if (D.querySelector('x-dc')) { if (tries++ < 80) setTimeout(mount, 100); return; }
    var page = D.getElementById('hero-stick') || D.querySelector('[data-document-role="page"]');
    var fixed = !page, host = page || D.body;
    if (D.getElementById('gl-wrap')) return;
    var st = D.createElement('style'); st.textContent = css; D.head.appendChild(st);
    var w = D.createElement('div'); w.id = 'gl-wrap'; w.className = 'gl-wrap' + (fixed ? ' gl-fixed' : ''); w.setAttribute('aria-hidden', 'true');
    ORBS.forEach(function (o, i) {
      var e = D.createElement('div'); e.className = 'gl-orb';
      e.style.cssText = 'left:' + o[0] + '%;top:' + o[1] + '%;width:' + o[2] + 'px;height:' + o[2] + 'px;margin:-' + o[2] / 2 + 'px 0 0 -' + o[2] / 2 + 'px;background:radial-gradient(circle,' + o[3] + ',rgba(255,255,255,0) 68%);animation-duration:' + o[4] + 's;animation-delay:-' + i * 3 + 's';
      w.appendChild(e);
    });
    var s = 11, rnd = function () { s = (s * 16807) % 2147483647; return s / 2147483647; };
    for (var k = 0; k < 20; k++) {
      var p = D.createElement('div'); p.className = 'gl-spk';
      p.style.cssText = 'left:' + (rnd() * 100).toFixed(1) + '%;top:' + (rnd() * 100).toFixed(1) + '%;animation-delay:-' + (rnd() * 4).toFixed(2) + 's;animation-duration:' + (2.6 + rnd() * 2.4).toFixed(2) + 's';
      w.appendChild(p);
    }
    var sn = D.createElement('div'); sn.className = 'gl-snow'; w.appendChild(sn);
    host.insertBefore(w, host.firstChild);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', mount); else mount();
})();
