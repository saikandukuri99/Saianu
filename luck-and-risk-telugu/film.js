// THE FILM: background + the scene for time t (cross-fading into the next) + subtitles.
(function () {
  const L = globalThis.LIB, S = globalThis.SCORE, D = globalThis.SCENES_DRAW, Studio = globalThis.Studio;
  const XF = 0.45; // cross-fade length
  Studio.film({
    async init() {
      await Studio.loadFont('Ramabhadra', 'fonts/Ramabhadra-Regular.ttf', '400');
      await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-SemiBold.ttf', '600');
      await Studio.loadFont('Noto Sans Telugu', 'fonts/NotoSansTelugu-ExtraBold.ttf', '700');
      await Studio.loadFont('Mandali', 'fonts/Mandali-Regular.ttf', '400');
    },
    draw(ctx, t) {
      const i = S.SCENES.findIndex((s) => t >= s.t0 && t < s.t1);
      const sc = S.SCENES[i < 0 ? S.SCENES.length - 1 : i];
      L.bg(ctx, t);
      const k = i > 0 ? L.clamp((t - sc.t0) / XF) : 1;
      if (k < 1) { const pv = S.SCENES[i - 1]; ctx.save(); ctx.globalAlpha = 1 - k; D[pv.id](ctx, t, pv); ctx.restore(); }
      ctx.save(); ctx.globalAlpha = k;
      if (k < 1) { const z = 1.03 - 0.03 * L.outCubic(k); ctx.translate(L.W / 2, L.H / 2); ctx.scale(z, z); ctx.translate(-L.W / 2, -L.H / 2); }
      D[sc.id](ctx, t, sc);
      ctx.restore();
      L.subtitles(ctx, t);
    },
    post: { paper: 0, grain: 0, vignette: 0.28 },
    fadeOut: S.WIDE ? 1.4 : 0.5,
  });
})();
