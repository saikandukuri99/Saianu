// ARANYU headset promo: builds an editable After Effects project.
// In After Effects: File > Scripts > Run Script File... and pick this file.
// Keep the "footage" folder beside this script. Install Marcellus and Manrope (free on Google Fonts) first.
(function () {
  var here = File($.fileName).parent, foot = here.fsName + "/footage/";
  var W = 1920, H = 1080, FPS = 30, DUR = 22;
  var INK = [0.043, 0.122, 0.102], CREAM = [0.953, 0.902, 0.824], CHAMP = [0.847, 0.690, 0.514], BRONZE = [0.541, 0.353, 0.173];
  var DISPLAY = "Marcellus-Regular", UI = "Manrope-SemiBold", LIGHT = "Manrope-Light";
  app.beginUndoGroup("Build Aranyu promo");
  if (!app.project) app.newProject();
  var proj = app.project, fFoot = proj.items.addFolder("01 Footage"), fComp = proj.items.addFolder("02 Shots");
  try { proj.bitsPerChannel = 16; } catch (e) {}

  function imp(name) {
    var f = new File(foot + name);
    if (!f.exists) { alert("Missing footage: " + f.fsName); return null; }
    var it = proj.importFile(new ImportOptions(f)); it.parentFolder = fFoot;
    if (it.mainSource && it.mainSource.hasAlpha) it.mainSource.alphaMode = AlphaMode.STRAIGHT;
    return it;
  }
  function ease(p, infl) {
    for (var k = 1; k <= p.numKeys; k++) {
      var n = (p.propertyValueType === PropertyValueType.TwoD) ? 2 : (p.propertyValueType === PropertyValueType.ThreeD) ? 3 : 1, a = [], b = [];
      for (var i = 0; i < n; i++) { a.push(new KeyframeEase(0, infl || 85)); b.push(new KeyframeEase(0, 35)); }
      p.setTemporalEaseAtKey(k, a, b);
    }
  }
  function xf(l, n) { return l.property("ADBE Transform Group").property(n); }
  function keys(p, arr, infl) { for (var i = 0; i < arr.length; i++) p.setValueAtTime(arr[i][0], arr[i][1]); ease(p, infl); return p; }
  function glowBg(c, base, centre, pos) {
    var s = c.layers.addSolid(centre, "Background gradient", W, H, 1), r = s.property("ADBE Effect Parade").addProperty("ADBE Ramp");
    r.property(1).setValue(pos); r.property(2).setValue(centre); r.property(3).setValue([pos[0] + 1150, pos[1] + 500]); r.property(4).setValue(base); r.property(5).setValue(2);
    s.moveToEnd(); return s;
  }
  function type(c, str, x, y, size, col, font, inT, outT, just, track) {
    var l = c.layers.addText(str), d = l.property("ADBE Text Properties").property("ADBE Text Document"), v = d.value;
    v.resetCharStyle(); v.font = font; v.fontSize = size; v.applyFill = true; v.fillColor = col; v.applyStroke = false; v.tracking = track || 0;
    v.justification = just || ParagraphJustification.LEFT_JUSTIFY; d.setValue(v);
    xf(l, "ADBE Position").setValue([x, y]); l.motionBlur = true; l.name = str;
    // letter-by-letter rise and fade
    var an = l.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator"); an.name = "Letter reveal";
    var pr = an.property("ADBE Text Animator Properties");
    pr.addProperty("ADBE Text Position 3D").setValue([0, size * 0.55, 0]); pr.addProperty("ADBE Text Opacity").setValue(0);
    var sel = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
    sel.property("ADBE Text Range Advanced").property("ADBE Text Range Shape").setValue(2); // ramp up
    keys(sel.property("ADBE Text Percent Offset"), [[inT, -100], [inT + 1.1, 100]], 80);
    if (outT) keys(xf(l, "ADBE Opacity"), [[outT, 100], [outT + 0.35, 0]]);
    return l;
  }
  function shot(name, dur, mov, light, pos) {
    var c = proj.items.addComp(name, W, H, 1, dur, FPS); c.parentFolder = fComp; c.motionBlur = true;
    if (light) glowBg(c, [0.86, 0.79, 0.68], [1, 0.98, 0.94], pos); else glowBg(c, [0.016, 0.063, 0.051], [0.075, 0.27, 0.215], pos);
    var it = imp(mov), l = null;
    if (it) { l = c.layers.add(it); l.name = "3D headset (alpha)"; xf(l, "ADBE Scale").setValue([W / it.width * 100, W / it.width * 100]); }
    return { c: c, h: l };
  }
  function mark(c, x, y, s, col) {
    var l = c.layers.addShape(); l.name = "Aranyu mark"; var g = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"), v = g.property("ADBE Vectors Group");
    var sh = new Shape(); sh.vertices = [[-0.72 * s, s], [0, -s], [0.72 * s, s]]; sh.closed = false;
    v.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(sh);
    var tr = v.addProperty("ADBE Vector Filter - Trim"); keys(tr.property("ADBE Vector Trim End"), [[0.45, 0], [1.3, 100]]);
    var st = v.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue(col); st.property("ADBE Vector Stroke Width").setValue(s * 0.17);
    st.property("ADBE Vector Stroke Line Cap").setValue(2); st.property("ADBE Vector Stroke Line Join").setValue(2);
    var g2 = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"), w = g2.property("ADBE Vectors Group"), e = w.addProperty("ADBE Vector Shape - Ellipse");
    e.property("ADBE Vector Ellipse Size").setValue([s * 0.34, s * 0.34]); e.property("ADBE Vector Ellipse Position").setValue([0, s * 0.52]);
    w.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(col);
    xf(l, "ADBE Position").setValue([x, y]); return l;
  }

  var L = ParagraphJustification.LEFT_JUSTIFY, C = ParagraphJustification.CENTER_JUSTIFY, R = ParagraphJustification.RIGHT_JUSTIFY;
  var s1 = shot("S1 Macro", 4, "s1.mov", false, [1190, 540]);
  type(s1.c, "Listen closer.", 150, 905, 112, CREAM, DISPLAY, 1.0, 3.35, L);

  var s2 = shot("S2 Hero", 4, "s2.mov", false, [960, 500]);
  var big = type(s2.c, "ARANYU", 960, 712, 415, CHAMP, DISPLAY, 0.0, 3.55, C, 20); if (s2.h) big.moveAfter(s2.h);
  if (s2.h) { var k = W / s2.h.source.width * 100; keys(xf(s2.h, "ADBE Scale"), [[0, [k * 1.1, k * 1.1]], [0.9, [k, k]]]); }
  type(s2.c, "The headset, reborn.", 1790, 1030, 50, CREAM, DISPLAY, 1.2, 3.5, R);

  var s3 = shot("S3 Cushion", 2, "s3.mov", false, [770, 430]);
  type(s3.c, "Soft", 505, 505, 146, CREAM, DISPLAY, 0.05, 1.6, L); type(s3.c, "all day.", 505, 655, 146, CREAM, DISPLAY, 0.25, 1.6, L);
  var s4 = shot("S4 Headband", 2, "s4.mov", false, [670, 380]);
  type(s4.c, "Strong", 300, 520, 172, CREAM, DISPLAY, 0.05, 1.6, L); type(s4.c, "by design.", 300, 692, 172, CREAM, DISPLAY, 0.25, 1.6, L);
  var s5 = shot("S5 Exploded", 4, "s5.mov", false, [960, 500]);
  type(s5.c, "Every layer, tuned for sound.", 960, 985, 84, CREAM, DISPLAY, 0.9, 3.3, C);

  var s6 = shot("S6 Offer", 6, "s6.mov", true, [1344, 455]);
  if (s6.h) xf(s6.h, "ADBE Position").setValue([1006, 540]);
  mark(s6.c, 174, 168, 30, INK); type(s6.c, "ARANYU", 222, 198, 78, INK, DISPLAY, 0.6, null, L, 90);
  type(s6.c, "Best offer", 150, 470, 104, BRONZE, DISPLAY, 0.35, null, L);
  type(s6.c, "\u20B9", 146, 652, 128, INK, LIGHT, 0.5, null, L);
  var price = type(s6.c, "1999", 226, 690, 212, INK, UI, 0.5, null, L, -40); price.name = "PRICE (edit the slider)";
  var sl = price.property("ADBE Effect Parade").addProperty("ADBE Slider Control"); sl.name = "Price"; keys(sl.property(1), [[0.5, 0], [1.65, 1999]], 90);
  price.property("ADBE Text Properties").property("ADBE Text Document").expression = 'Math.round(effect("Price")(1)).toString()';
  type(s6.c, "/-", 750, 690, 128, INK, LIGHT, 1.5, null, L);
  var b = s6.c.layers.addShape(); b.name = "Button"; var bv = b.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
  var rc = bv.addProperty("ADBE Vector Shape - Rect"); keys(rc.property("ADBE Vector Rect Size"), [[2.1, [96, 96]], [2.9, [300, 96]]]); rc.property("ADBE Vector Rect Roundness").setValue(48);
  bv.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(INK); xf(b, "ADBE Position").setValue([300, 878]); keys(xf(b, "ADBE Opacity"), [[2.1, 0], [2.5, 100]]);
  type(s6.c, "Order now", 300, 892, 38, CREAM, UI, 2.3, null, C);

  // master edit
  var M = proj.items.addComp("ARANYU_PROMO_MASTER", W, H, 1, DUR, FPS), all = [s1, s2, s3, s4, s5, s6], at = [0, 4, 8, 10, 12, 16], l;
  M.motionBlur = true;
  for (var i = 0; i < 6; i++) { l = M.layers.add(all[i].c); l.startTime = at[i]; l.motionBlur = true;
    if (i === 4) { l.timeRemapEnabled = true; var tr = l.property("ADBE Time Remapping"); tr.setValueAtTime(4 - 1 / FPS + 12, 4 - 1 / FPS); tr.removeKey(tr.numKeys); l.outPoint = 16.7; } // hold last frame under the wipe
  }
  M.layers.addSolid([0.03, 0.11, 0.09], "Base", W, H, 1).moveToEnd();
  // circular wipe into the offer
  var off = M.layer("S6 Offer"), mk = off.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"), o = new Shape(), r = 60, q = r * 0.5523, cx = 1344, cy = 540;
  o.vertices = [[cx, cy - r], [cx + r, cy], [cx, cy + r], [cx - r, cy]]; o.inTangents = [[-q, 0], [0, -q], [q, 0], [0, q]]; o.outTangents = [[q, 0], [0, q], [-q, 0], [0, -q]]; o.closed = true;
  mk.property("ADBE Mask Shape").setValue(o); keys(mk.property("ADBE Mask Offset"), [[16, 0], [16.62, 1500]], 60);
  // light sweeps on the beat cuts, flash on the drop
  function sweep(t) {
    var s = M.layers.addSolid([1, 0.85, 0.65], "Light sweep", 420, 2400, 1, 0.5); s.startTime = t - 0.2; s.blendingMode = BlendingMode.SCREEN; xf(s, "ADBE Rotate Z").setValue(18);
    var bl = s.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2"); bl.property(1).setValue(160);
    keys(xf(s, "ADBE Position"), [[t - 0.2, [-500, 540]], [t + 0.3, [2420, 540]]], 60); keys(xf(s, "ADBE Opacity"), [[t - 0.2, 0], [t + 0.05, 70], [t + 0.29, 0]], 40);
  }
  sweep(8); sweep(10); sweep(12);
  var fl = M.layers.addSolid([1, 0.89, 0.72], "Flash", W, H, 1, 0.5); fl.startTime = 4; fl.blendingMode = BlendingMode.SCREEN; keys(xf(fl, "ADBE Opacity"), [[4, 60], [4.45, 0]]);
  var gr = M.layers.addSolid([0.5, 0.5, 0.5], "Film grain", W, H, 1); gr.adjustmentLayer = true; gr.property("ADBE Effect Parade").addProperty("ADBE Noise").property(1).setValue(2.5);
  var a = imp("Aranyu_BGM.wav"); if (a) M.layers.add(a).name = "BGM 120 BPM";
  M.openInViewer(); app.endUndoGroup();
  alert("Aranyu promo built. Open ARANYU_PROMO_MASTER, then save the project as .aep.");
})();
