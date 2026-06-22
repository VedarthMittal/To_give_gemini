const W = 1280;
const H = 720;

const C = {
  bg: "#FBFCFE",
  ink: "#17202A",
  muted: "#657080",
  faint: "#E7EBF0",
  blue: "#275EFE",
  green: "#138A72",
  coral: "#D95D39",
  gold: "#B88400",
  dark: "#1E293B",
  white: "#FFFFFF",
};

function text(slide, ctx, value, x, y, w, h, opts = {}) {
  return ctx.addText(slide, {
    text: String(value ?? ""),
    left: x,
    top: y,
    width: w,
    height: h,
    fontSize: opts.size ?? 18,
    color: opts.color ?? C.ink,
    bold: Boolean(opts.bold),
    typeface: opts.face ?? "Aptos",
    align: opts.align ?? "left",
    valign: opts.valign ?? "top",
    fill: opts.fill ?? "#00000000",
    line: opts.line ?? ctx.line(),
    insets: opts.insets ?? { left: 0, right: 0, top: 0, bottom: 0 },
  });
}

function rect(slide, ctx, x, y, w, h, fill, opts = {}) {
  return ctx.addShape(slide, {
    left: x,
    top: y,
    width: w,
    height: h,
    geometry: opts.geometry ?? "rect",
    fill,
    line: opts.line ?? ctx.line(),
  });
}

function rule(slide, ctx, x, y, w, color = C.faint, weight = 1) {
  rect(slide, ctx, x, y, w, weight, color);
}

function bg(slide, ctx) {
  rect(slide, ctx, 0, 0, W, H, C.bg);
}

function kicker(slide, ctx, label, n) {
  text(slide, ctx, label.toUpperCase(), 64, 42, 420, 20, {
    size: 10,
    bold: true,
    color: C.blue,
  });
  text(slide, ctx, String(n).padStart(2, "0"), 1140, 42, 72, 20, {
    size: 10,
    bold: true,
    color: C.muted,
    align: "right",
  });
  rule(slide, ctx, 64, 74, 1152, C.faint, 1);
}

function title(slide, ctx, s, y = 92, w = 950, size = 34) {
  text(slide, ctx, s, 64, y, w, 88, {
    size,
    bold: true,
    color: C.ink,
    face: "Aptos Display",
  });
}

function footer(slide, ctx, note = "Vedarth Mittal | MSc Thesis | Supervision Meeting") {
  rule(slide, ctx, 64, 666, 1152, C.faint, 1);
  text(slide, ctx, note, 64, 682, 760, 18, { size: 9.5, color: C.muted });
  text(slide, ctx, "Predictive benchmarking, not causal identification", 842, 682, 374, 18, {
    size: 9.5,
    color: C.muted,
    align: "right",
  });
}

function tag(slide, ctx, x, y, label, color = C.blue) {
  rect(slide, ctx, x, y, 10, 10, color);
  text(slide, ctx, label, x + 18, y - 5, 260, 22, { size: 12, color: C.muted, bold: true });
}

function bullet(slide, ctx, x, y, s, opts = {}) {
  rect(slide, ctx, x, y + 7, 6, 6, opts.color ?? C.blue);
  text(slide, ctx, s, x + 18, y, opts.w ?? 500, opts.h ?? 38, {
    size: opts.size ?? 16,
    color: opts.colorText ?? C.ink,
  });
}

function card(slide, ctx, x, y, w, h, label, body, accent = C.blue) {
  rect(slide, ctx, x, y, w, h, C.white, { line: ctx.line(C.faint, 1) });
  rect(slide, ctx, x, y, 5, h, accent);
  text(slide, ctx, label, x + 22, y + 18, w - 44, 24, { size: 15, bold: true, color: C.ink });
  text(slide, ctx, body, x + 22, y + 50, w - 44, h - 66, { size: 12.5, color: C.muted });
}

function hbar(slide, ctx, x, y, label, value, max, color) {
  text(slide, ctx, label, x, y, 155, 20, { size: 11.5, color: C.ink, bold: true });
  rect(slide, ctx, x + 164, y + 3, 250, 10, "#EEF2F7");
  rect(slide, ctx, x + 164, y + 3, Math.max(3, (value / max) * 250), 10, color);
  text(slide, ctx, value.toFixed(3), x + 426, y - 1, 64, 20, {
    size: 11,
    color: C.muted,
    align: "right",
  });
}

function tableRow(slide, ctx, x, y, cols, widths, opts = {}) {
  let xx = x;
  cols.forEach((col, i) => {
    text(slide, ctx, col, xx, y, widths[i], opts.h ?? 24, {
      size: opts.size ?? 12,
      color: opts.color ?? C.ink,
      bold: opts.bold && (i === 0 || opts.boldAll),
      align: opts.aligns?.[i] ?? "left",
    });
    xx += widths[i];
  });
}

export async function makeSlide(presentation, ctx, n) {
  const slide = presentation.slides.add();
  bg(slide, ctx);

  if (n === 1) {
    rect(slide, ctx, 0, 0, W, H, C.dark);
    rect(slide, ctx, 64, 72, 6, 82, C.blue);
    text(slide, ctx, "MSc Thesis | Supervision Meeting 3 | 21 May 2026", 88, 76, 720, 20, {
      size: 12,
      color: "#C9D4E5",
      bold: true,
    });
    text(slide, ctx, "Modeling Pipeline\nand Results", 64, 190, 760, 150, {
      size: 54,
      bold: true,
      color: C.white,
      face: "Aptos Display",
    });
    text(slide, ctx, "Nonlinear Interest Rate Pass-Through in the Euro Area", 68, 358, 700, 28, {
      size: 20,
      color: "#D8E2EF",
    });
    rect(slide, ctx, 826, 196, 326, 218, "#FFFFFF12", { line: ctx.line("#5B6C84", 1) });
    text(slide, ctx, "Meeting objective", 856, 226, 250, 20, { size: 12, color: "#AFC4E2", bold: true });
    text(slide, ctx, "Show the corrected predictive framing, the final model suite, and the first results clearly enough to decide the next robustness and writing priorities.", 856, 258, 250, 116, { size: 17, color: C.white });
    text(slide, ctx, "Vedarth Mittal | 14167339\nSupervisor: Prof. Dr. S.I. Birbil", 64, 610, 540, 42, {
      size: 13,
      color: "#C9D4E5",
    });
    return slide;
  }

  const labels = [
    "",
    "Progress",
    "Target",
    "Evaluation",
    "Design checks",
    "Model ladder",
    "Baselines",
    "ML models",
    "Results",
    "Discussion",
  ];
  kicker(slide, ctx, labels[n - 1], n);

  if (n === 2) {
    title(slide, ctx, "The thesis is now framed as a predictive benchmark, not a claim that ML must dominate.");
    card(slide, ctx, 76, 214, 320, 150, "Framing tightened", "Research question now asks whether nonlinear ML improves pseudo-out-of-sample prediction of monthly lending-rate adjustments around ECB action windows.", C.blue);
    card(slide, ctx, 438, 214, 320, 150, "Pipeline implemented", "Final pipeline uses expanding-window folds, fold-specific ECM terms, date-based tuning, and explicit feature allowlists.", C.green);
    card(slide, ctx, 800, 214, 320, 150, "Result is nuanced", "Nonlinear ML does not uniformly outperform simpler baselines. That is treated as the empirical result, not as failure.", C.coral);
    bullet(slide, ctx, 100, 430, "Core phrasing: predictive pass-through behavior, not structural causal pass-through.", { w: 900 });
    bullet(slide, ctx, 100, 476, "Current decision need: which robustness and interpretation checks best support the results chapter?", { w: 900, color: C.green });
    footer(slide, ctx);
    return slide;
  }

  if (n === 3) {
    title(slide, ctx, "Each model predicts one number: this month’s lending-rate change.");
    rect(slide, ctx, 86, 218, 470, 160, C.white, { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Target definition", 112, 244, 220, 22, { size: 13, color: C.blue, bold: true });
    text(slide, ctx, "yᵢ,t = lending_rateᵢ,t − lending_rateᵢ,t−1", 112, 286, 390, 34, { size: 23, bold: true });
    text(slide, ctx, "Main target: NFC monthly change\nSecondary target: household monthly change", 112, 334, 360, 36, { size: 13, color: C.muted });
    rect(slide, ctx, 626, 218, 500, 210, C.white, { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Concrete row example", 652, 244, 260, 22, { size: 13, color: C.green, bold: true });
    tableRow(slide, ctx, 652, 288, ["NL", "2023-01", "actual", "+0.130"], [58, 95, 92, 90], { bold: true, size: 15 });
    tableRow(slide, ctx, 652, 330, ["", "", "ElasticNet", "+0.488"], [58, 95, 92, 90], { size: 15 });
    rule(slide, ctx, 652, 372, 356, C.faint, 1);
    text(slide, ctx, "error = prediction − actual = +0.358 percentage points", 652, 390, 410, 24, { size: 15, color: C.muted });
    bullet(slide, ctx, 104, 486, "ECB policy changes are predictive inputs; the output is not a policy effect estimate.", { w: 940 });
    bullet(slide, ctx, 104, 532, "The model is judged by how close predicted changes are to observed future changes.", { w: 940, color: C.green });
    footer(slide, ctx);
    return slide;
  }

  if (n === 4) {
    title(slide, ctx, "The evaluation is designed to make “future prediction” credible.");
    const years = ["2013", "2014", "2015", "…", "2025"];
    years.forEach((yr, i) => {
      const x = 90 + i * 220;
      rect(slide, ctx, x, 230, 150, 54, i < 4 ? "#EEF5FF" : "#E9F8F3", { line: ctx.line(i < 4 ? "#B6CDFB" : "#A7DAC9", 1) });
      text(slide, ctx, yr, x + 44, 246, 60, 20, { size: 19, bold: true, color: i < 4 ? C.blue : C.green, align: "center" });
      if (i < years.length - 1) rule(slide, ctx, x + 158, 256, 54, C.faint, 2);
    });
    text(slide, ctx, "For test year Y: train on all years before Y, predict year Y.", 112, 328, 760, 26, { size: 18, bold: true });
    card(slide, ctx, 90, 402, 315, 122, "No random split", "Rows are not randomly mixed across time. Future years never train earlier predictions.", C.coral);
    card(slide, ctx, 448, 402, 315, 122, "Inner tuning", "Hyperparameters are selected only inside the outer training window using recent validation years.", C.blue);
    card(slide, ctx, 806, 402, 315, 122, "Pooled scoring", "Predictions from 2013–2025 are pooled, then RMSE and MAE are computed over those rows.", C.green);
    text(slide, ctx, "Primary metric: action-window RMSE over policy-change months and the following three months.", 104, 578, 1000, 26, { size: 16, color: C.ink, bold: true });
    footer(slide, ctx);
    return slide;
  }

  if (n === 5) {
    title(slide, ctx, "The implementation directly addresses the panel and output-design concerns.");
    card(slide, ctx, 86, 210, 320, 190, "Panel + XGBoost", "XGBoost can accept the feature matrix, but it is not a panel estimator. The design uses calendar-time folds, country indicators, and lagged features.", C.blue);
    card(slide, ctx, 456, 210, 320, 190, "Two scalar targets", "NFC and household rates are modeled separately with the same pipeline. NFC remains primary; household is the parallel comparison.", C.green);
    card(slide, ctx, 826, 210, 320, 190, "Interpretability", "SHAP is applied to scalar-output tree models. EBM provides native term functions. Both explain model behavior, not causality.", C.coral);
    text(slide, ctx, "Practical implication", 100, 468, 240, 20, { size: 13, color: C.blue, bold: true });
    text(slide, ctx, "The design avoids random panel leakage and avoids multi-output SHAP ambiguity by using two separate scalar prediction tasks.", 100, 502, 940, 44, { size: 21, bold: true });
    footer(slide, ctx);
    return slide;
  }

  if (n === 6) {
    title(slide, ctx, "The model suite is a ladder from naive to flexible.");
    const rows = [
      ["1", "ZeroChange", "Naive benchmark", "Predicts no monthly adjustment."],
      ["2", "PolicyLagFE_OLS", "Simple pass-through baseline", "Policy-change lags + country fixed effects."],
      ["3–4", "ECM_policy / ECM_euribor", "Econometric benchmarks", "Long-run gap + short-run adjustment equation."],
      ["5", "ElasticNet", "Regularized linear ML", "Rich controls + interactions, stabilized by L1/L2 penalty."],
      ["6", "EBM", "Glass-box nonlinear ML", "Learned feature functions and optional interactions."],
      ["7–8", "XGBoost / LightGBM", "Black-box nonlinear ML", "Boosted trees learn nonlinear splits and interactions."],
    ];
    const widths = [70, 220, 285, 510];
    tableRow(slide, ctx, 90, 194, ["Order", "Model", "Role", "Why it is in the thesis"], widths, { bold: true, boldAll: true, size: 11, color: C.white, h: 20 });
    rect(slide, ctx, 78, 184, 1124, 42, C.dark);
    rows.forEach((r, i) => {
      const y = 244 + i * 58;
      if (i % 2 === 0) rect(slide, ctx, 78, y - 10, 1124, 44, "#F1F5F9");
      tableRow(slide, ctx, 90, y, r, widths, { bold: true, size: 13, h: 32 });
    });
    footer(slide, ctx);
    return slide;
  }

  if (n === 7) {
    title(slide, ctx, "Baselines ask whether simple pass-through structure is already enough.");
    card(slide, ctx, 80, 205, 250, 238, "ZeroChange", "ŷᵢ,t = 0\n\nNo features, no training. It tests whether a model beats the fact that many monthly lending-rate changes are small.", C.muted);
    card(slide, ctx, 370, 205, 330, 238, "PolicyLagFE_OLS", "ŷᵢ,t = αᵢ + β₀Δpₜ + β₁Δpₜ₋₁ + β₂Δpₜ₋₂ + β₃Δpₜ₋₃\n\nCountry fixed effects absorb persistent country baselines.", C.blue);
    card(slide, ctx, 740, 205, 390, 238, "ECM benchmarks", "Stage 1: lending-rate level vs reference-rate level.\nStage 2: monthly change using policy lags, controls, and lagged long-run gap.\n\nReference rate: ECB policy or Euribor.", C.green);
    text(slide, ctx, "Key discipline: ECM long-run residuals are estimated inside each training fold, not once on the full sample.", 94, 512, 980, 30, { size: 18, bold: true, color: C.ink });
    footer(slide, ctx);
    return slide;
  }

  if (n === 8) {
    title(slide, ctx, "The ML models test whether richer flexibility generalizes out of sample.");
    card(slide, ctx, 80, 205, 310, 246, "ElasticNet", "Linear model with L1/L2 regularization.\n\nUses broad controls, country indicators, missingness indicators, and pre-specified policy-friction interactions.", C.green);
    card(slide, ctx, 438, 205, 310, 246, "EBM", "Additive nonlinear model.\n\nLearns feature-effect curves and selected pairwise interactions; main interpretation model.", C.blue);
    card(slide, ctx, 796, 205, 310, 246, "XGBoost / LightGBM", "Boosted-tree benchmarks.\n\nLearn nonlinear splits and interactions automatically, but do not inherently model panel dependence.", C.coral);
    bullet(slide, ctx, 96, 518, "Tree models use country indicators and the same time-aware evaluation design as the linear models.", { w: 980 });
    footer(slide, ctx);
    return slide;
  }

  if (n === 9) {
    title(slide, ctx, "The main result is nuanced: nonlinear ML does not dominate.");
    text(slide, ctx, "Action-window RMSE, 2013–2025 pooled out-of-sample predictions", 84, 168, 760, 22, { size: 13, color: C.muted, bold: true });
    const nfc = [
      ["ZeroChange", 0.311],
      ["PolicyLagFE_OLS", 0.288],
      ["ECM_policy", 0.287],
      ["ECM_euribor", 0.278],
      ["ElasticNet", 0.267],
      ["EBM", 0.281],
      ["XGBoost", 0.288],
      ["LightGBM", 0.284],
    ];
    const hh = [
      ["ZeroChange", 0.144],
      ["PolicyLagFE_OLS", 0.123],
      ["ECM_policy", 0.126],
      ["ECM_euribor", 0.123],
      ["ElasticNet", 0.136],
      ["EBM", 0.138],
      ["XGBoost", 0.144],
      ["LightGBM", 0.146],
    ];
    text(slide, ctx, "NFC", 92, 214, 80, 22, { size: 14, bold: true, color: C.green });
    nfc.forEach((d, i) => hbar(slide, ctx, 92, 246 + i * 31, d[0], d[1], 0.32, d[0] === "ElasticNet" ? C.green : C.blue));
    text(slide, ctx, "Household", 670, 214, 120, 22, { size: 14, bold: true, color: C.coral });
    hh.forEach((d, i) => hbar(slide, ctx, 670, 246 + i * 31, d[0], d[1], 0.16, d[0] === "PolicyLagFE_OLS" ? C.coral : C.blue));
    rect(slide, ctx, 92, 548, 1030, 52, "#F1F5F9", { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Interpretation: ElasticNet is best for NFC; PolicyLagFE_OLS is best for household rates. The result supports a careful story: regularized/simple structure generalized better than unconstrained nonlinear flexibility in this panel.", 112, 562, 990, 30, { size: 14, color: C.ink, bold: true });
    footer(slide, ctx);
    return slide;
  }

  if (n === 10) {
    title(slide, ctx, "What I want to decide with your feedback.");
    card(slide, ctx, 78, 198, 334, 158, "Writing audience", "How much monetary pass-through background should be explained for a data science thesis reader?", C.blue);
    card(slide, ctx, 466, 198, 334, 158, "Learning-curve check", "Would it be useful to test whether nonlinear models improve relative to baselines as the training window grows?", C.green);
    card(slide, ctx, 854, 198, 334, 158, "Robustness priority", "Should the next pass focus on wider hyperparameter grids, period-specific performance, or pooled interpretation summaries?", C.coral);
    text(slide, ctx, "Planned next work", 86, 430, 240, 22, { size: 14, color: C.blue, bold: true });
    bullet(slide, ctx, 98, 468, "Regenerate/validate final interpretation figures with precise wording on what model/fold they explain.", { w: 930 });
    bullet(slide, ctx, 98, 512, "Run one targeted robustness pass selected from the discussion above.", { w: 930, color: C.green });
    bullet(slide, ctx, 98, 556, "Write methodology and results chapters around the predictive benchmark finding, not a nonlinear-ML victory claim.", { w: 930, color: C.coral });
    footer(slide, ctx, "Prepared for Prof. Dr. S.I. Birbil | 21 May 2026");
    return slide;
  }

  footer(slide, ctx);
  return slide;
}
