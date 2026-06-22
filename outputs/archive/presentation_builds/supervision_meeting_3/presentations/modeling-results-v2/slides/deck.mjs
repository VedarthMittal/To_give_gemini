const W = 1280;
const H = 720;

const C = {
  bg: "#F8FAFC",
  paper: "#FFFFFF",
  ink: "#17202A",
  muted: "#5B677A",
  faint: "#E2E8F0",
  faint2: "#EDF2F7",
  navy: "#172033",
  blue: "#2563EB",
  teal: "#0F766E",
  red: "#C2410C",
  amber: "#A16207",
  gray: "#64748B",
  greenSoft: "#E8F6F2",
  blueSoft: "#EAF1FF",
  redSoft: "#FFF1EC",
  amberSoft: "#FFF7E6",
};

const NFC = [
  ["ZeroChange", 0.310752, "#94A3B8"],
  ["PolicyLagFE_OLS", 0.288300, C.blue],
  ["ECM_policy", 0.286575, C.blue],
  ["ECM_euribor", 0.278105, C.teal],
  ["ElasticNet", 0.267018, C.teal],
  ["EBM", 0.280591, C.blue],
  ["XGBoost", 0.288275, C.blue],
  ["LightGBM", 0.283729, C.blue],
];

const HH = [
  ["ZeroChange", 0.143874, "#94A3B8"],
  ["PolicyLagFE_OLS", 0.122607, C.teal],
  ["ECM_policy", 0.126338, C.blue],
  ["ECM_euribor", 0.123460, C.teal],
  ["ElasticNet", 0.135716, C.blue],
  ["EBM", 0.137575, C.blue],
  ["XGBoost", 0.143786, C.blue],
  ["LightGBM", 0.146151, C.red],
];

function text(slide, ctx, value, x, y, w, h, opts = {}) {
  return ctx.addText(slide, {
    text: String(value ?? ""),
    left: x,
    top: y,
    width: w,
    height: h,
    fontSize: opts.size ?? 16,
    color: opts.color ?? C.ink,
    bold: Boolean(opts.bold),
    italic: Boolean(opts.italic),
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

function line(slide, ctx, x, y, w, color = C.faint, weight = 1) {
  rect(slide, ctx, x, y, w, weight, color);
}

function vline(slide, ctx, x, y, h, color = C.faint, weight = 1) {
  rect(slide, ctx, x, y, weight, h, color);
}

function page(slide, ctx) {
  rect(slide, ctx, 0, 0, W, H, C.bg);
}

function header(slide, ctx, section, n) {
  text(slide, ctx, section.toUpperCase(), 64, 36, 420, 20, {
    size: 12,
    bold: true,
    color: C.blue,
  });
  text(slide, ctx, String(n).padStart(2, "0"), 1138, 36, 78, 20, {
    size: 12,
    bold: true,
    color: C.muted,
    align: "right",
  });
  line(slide, ctx, 64, 68, 1152, C.faint, 1);
}

function footer(slide, ctx, right = "") {
  line(slide, ctx, 64, 664, 1152, C.faint, 1);
  text(slide, ctx, "Vedarth Mittal | MSc Thesis Supervision | 21 May 2026", 64, 681, 600, 18, {
    size: 11,
    color: C.muted,
  });
  if (right) {
    text(slide, ctx, right, 738, 681, 478, 18, {
      size: 11,
      color: C.muted,
      align: "right",
    });
  }
}

function title(slide, ctx, value, y = 92, size = 33) {
  text(slide, ctx, value, 64, y, 1060, 58, {
    size,
    bold: true,
    color: C.ink,
    face: "Aptos Display",
  });
}

function subhead(slide, ctx, value, x, y, w, color = C.muted) {
  text(slide, ctx, value, x, y, w, 42, { size: 15, color });
}

function pill(slide, ctx, x, y, w, label, fill, color = C.ink) {
  rect(slide, ctx, x, y, w, 28, fill, { line: ctx.line(fill, 1) });
  text(slide, ctx, label, x + 12, y + 6, w - 24, 16, {
    size: 11.5,
    bold: true,
    color,
    align: "center",
  });
}

function sectionLabel(slide, ctx, label, x, y, color = C.blue) {
  rect(slide, ctx, x, y + 5, 8, 8, color);
  text(slide, ctx, label, x + 16, y, 360, 22, {
    size: 13,
    bold: true,
    color,
  });
}

function bullet(slide, ctx, x, y, value, opts = {}) {
  const color = opts.color ?? C.blue;
  rect(slide, ctx, x, y + 8, 7, 7, color);
  text(slide, ctx, value, x + 18, y, opts.w ?? 720, opts.h ?? 46, {
    size: opts.size ?? 15,
    color: opts.textColor ?? C.ink,
  });
}

function note(slide, ctx, x, y, w, h, label, body, color = C.blue, fill = C.paper) {
  rect(slide, ctx, x, y, w, h, fill, { line: ctx.line(C.faint, 1) });
  rect(slide, ctx, x, y, 5, h, color);
  text(slide, ctx, label, x + 20, y + 12, w - 34, 20, {
    size: 14,
    bold: true,
    color: C.ink,
  });
  text(slide, ctx, body, x + 20, y + 38, w - 36, h - 44, {
    size: 13,
    color: C.muted,
  });
}

function tableHeader(slide, ctx, x, y, widths, labels) {
  rect(slide, ctx, x, y, widths.reduce((a, b) => a + b, 0), 38, C.navy);
  let xx = x;
  labels.forEach((label, i) => {
    text(slide, ctx, label, xx + 12, y + 10, widths[i] - 20, 18, {
      size: 12,
      bold: true,
      color: C.paper,
    });
    xx += widths[i];
  });
}

function tableRow(slide, ctx, x, y, widths, values, opts = {}) {
  const h = opts.h ?? 50;
  if (opts.fill) {
    rect(slide, ctx, x, y, widths.reduce((a, b) => a + b, 0), h, opts.fill);
  }
  let xx = x;
  values.forEach((value, i) => {
    text(slide, ctx, value, xx + 12, y + 10, widths[i] - 20, h - 14, {
      size: opts.size ?? 13,
      bold: Boolean(opts.boldFirst && i === 0),
      color: opts.color ?? C.ink,
    });
    xx += widths[i];
  });
  line(slide, ctx, x, y + h, widths.reduce((a, b) => a + b, 0), C.faint, 1);
}

function metricLine(slide, ctx, x, y, label, nfc, hh, highlight = false) {
  text(slide, ctx, label, x, y, 174, 22, { size: 12.5, bold: true, color: C.ink });
  text(slide, ctx, nfc, x + 202, y, 88, 22, {
    size: 15,
    bold: highlight,
    color: highlight ? C.teal : C.ink,
    align: "right",
  });
  text(slide, ctx, hh, x + 322, y, 88, 22, {
    size: 15,
    bold: highlight,
    color: highlight ? C.teal : C.ink,
    align: "right",
  });
}

function miniMetrics(slide, ctx, x, y, rows) {
  rect(slide, ctx, x, y, 456, 112, C.paper, { line: ctx.line(C.faint, 1) });
  text(slide, ctx, "Action-window RMSE", x + 20, y + 18, 210, 20, {
    size: 13,
    bold: true,
    color: C.muted,
  });
  text(slide, ctx, "NFC", x + 244, y + 18, 70, 20, { size: 12, bold: true, color: C.muted, align: "right" });
  text(slide, ctx, "HH", x + 352, y + 18, 70, 20, { size: 12, bold: true, color: C.muted, align: "right" });
  rows.forEach((row, i) => metricLine(slide, ctx, x + 20, y + 50 + i * 28, row[0], row[1], row[2], row[3]));
}

function barChart(slide, ctx, x, y, w, rows, max, bestLabel) {
  const rowH = 32;
  text(slide, ctx, "lower RMSE is better", x, y - 30, 210, 20, {
    size: 12,
    bold: true,
    color: C.muted,
  });
  rows.forEach((row, i) => {
    const [label, value, color] = row;
    const yy = y + i * rowH;
    text(slide, ctx, label, x, yy, 166, 22, {
      size: 12.4,
      bold: label === bestLabel,
      color: C.ink,
    });
    rect(slide, ctx, x + 178, yy + 5, w, 11, C.faint2);
    rect(slide, ctx, x + 178, yy + 5, Math.max(4, (value / max) * w), 11, color);
    text(slide, ctx, value.toFixed(3), x + 188 + w, yy, 62, 22, {
      size: 12.4,
      bold: label === bestLabel,
      color: label === bestLabel ? C.teal : C.muted,
      align: "right",
    });
  });
}

function equation(slide, ctx, value, x, y, w, h, opts = {}) {
  rect(slide, ctx, x, y, w, h, opts.fill ?? C.paper, { line: ctx.line(opts.line ?? C.faint, 1) });
  text(slide, ctx, value, x + 20, y + 18, w - 40, h - 30, {
    size: opts.size ?? 18,
    bold: Boolean(opts.bold),
    color: opts.color ?? C.ink,
    face: "Aptos",
  });
}

function flowBox(slide, ctx, x, y, w, h, label, body, color) {
  rect(slide, ctx, x, y, w, h, C.paper, { line: ctx.line(color, 1.3) });
  text(slide, ctx, label, x + 14, y + 12, w - 28, 20, {
    size: 12.5,
    bold: true,
    color,
  });
  text(slide, ctx, body, x + 14, y + 40, w - 28, h - 48, {
    size: 13,
    color: C.ink,
  });
}

function arrow(slide, ctx, x1, y, w, color = C.faint) {
  line(slide, ctx, x1, y, w, color, 2);
  rect(slide, ctx, x1 + w - 5, y - 4, 8, 8, color, { geometry: "diamond" });
}

export async function makeSlide(presentation, ctx, n) {
  const slide = presentation.slides.add();
  page(slide, ctx);

  if (n === 1) {
    rect(slide, ctx, 0, 0, W, H, C.navy);
    rect(slide, ctx, 64, 72, 5, 94, C.blue);
    text(slide, ctx, "MSc Thesis | Supervision Meeting 3 | 21 May 2026", 88, 78, 740, 22, {
      size: 13,
      bold: true,
      color: "#C8D4E3",
    });
    text(slide, ctx, "Predictive Pass-Through\nModeling", 64, 186, 760, 132, {
      size: 50,
      bold: true,
      color: C.paper,
      face: "Aptos Display",
    });
    text(slide, ctx, "Pipeline, evaluation design, and first results", 68, 342, 720, 30, {
      size: 22,
      color: "#DDE6F2",
    });
    line(slide, ctx, 70, 440, 300, "#526176", 2);
    text(slide, ctx, "Nonlinear Interest Rate Pass-Through in the Euro Area: A Machine Learning Approach", 68, 468, 790, 44, {
      size: 17,
      color: "#DDE6F2",
    });
    text(slide, ctx, "Vedarth Mittal | 14167339\nSupervisor: Prof. Dr. S.I. Birbil", 64, 606, 560, 44, {
      size: 13,
      color: "#C8D4E3",
    });
    text(slide, ctx, "University of Amsterdam\nMSc Data Science and Business Analytics", 800, 606, 360, 44, {
      size: 13,
      color: "#C8D4E3",
      align: "right",
    });
    return slide;
  }

  const labels = [
    "",
    "framing",
    "target",
    "evaluation",
    "design decisions",
    "model map",
    "model 1",
    "model 2",
    "models 3 and 4",
    "model 5",
    "model 6",
    "model 7",
    "model 8",
    "results",
    "results",
    "discussion",
  ];

  header(slide, ctx, labels[n - 1], n);

  if (n === 2) {
    title(slide, ctx, "Reframing since Meeting 2");
    subhead(slide, ctx, "The core change is not cosmetic: the thesis now asks a predictive question that the implemented design can actually support.", 66, 158, 1020);
    const x = 82;
    const y = 228;
    const widths = [286, 350, 418];
    tableHeader(slide, ctx, x, y, widths, ["Earlier direction", "Issue to avoid", "Current position"]);
    tableRow(slide, ctx, x, y + 38, widths, [
      "Broad pass-through modeling",
      "Could sound like causal identification of ECB effects.",
      "Predict monthly lending-rate adjustments using policy, macro, banking, and market information.",
    ], { h: 76, fill: C.paper, boldFirst: true });
    tableRow(slide, ctx, x, y + 114, widths, [
      "ML model comparison",
      "A strong thesis cannot depend on ML winning by default.",
      "Compare nonlinear ML against linear and ECM baselines in pseudo-out-of-sample evaluation.",
    ], { h: 76, fill: C.faint2, boldFirst: true });
    tableRow(slide, ctx, x, y + 190, widths, [
      "Interpret pass-through drivers",
      "SHAP/EBM cannot be written as structural economic effects.",
      "Use SHAP and EBM to explain trained model behavior and feature use.",
    ], { h: 76, fill: C.paper, boldFirst: true });
    note(slide, ctx, 82, 550, 954, 62, "Thesis-safe wording", "The result can be nuanced: nonlinear ML does not need to dominate for the thesis to produce a defensible empirical finding.", C.teal, C.greenSoft);
    footer(slide, ctx);
    return slide;
  }

  if (n === 3) {
    title(slide, ctx, "Prediction target: monthly lending-rate adjustment");
    equation(slide, ctx, "dlending_rate_nfc(i,t) = lending_rate_nfc(i,t) - lending_rate_nfc(i,t-1)", 80, 190, 514, 92, { size: 18, bold: true });
    equation(slide, ctx, "dlending_rate_hh(i,t) = lending_rate_hh(i,t) - lending_rate_hh(i,t-1)", 80, 304, 514, 92, { size: 18, bold: true });
    sectionLabel(slide, ctx, "Concrete row", 680, 190, C.teal);
    rect(slide, ctx, 680, 224, 456, 236, C.paper, { line: ctx.line(C.faint, 1) });
    tableRow(slide, ctx, 700, 248, [120, 150, 140], ["Country", "Month", "Target"], { h: 36, size: 12.5, fill: C.faint2, boldFirst: true });
    tableRow(slide, ctx, 700, 286, [120, 150, 140], ["NL", "2023-01", "+0.130 pp"], { h: 44, size: 15, boldFirst: true });
    text(slide, ctx, "Because NFC lending rate moved from 2.95 to 3.08.", 704, 348, 396, 24, {
      size: 13,
      color: C.muted,
    });
    line(slide, ctx, 704, 386, 392, C.faint, 1);
    text(slide, ctx, "Example prediction", 704, 404, 150, 20, { size: 12.5, bold: true, color: C.teal });
    text(slide, ctx, "ElasticNet predicted +0.488 pp.", 704, 430, 280, 24, { size: 15, color: C.ink });
    text(slide, ctx, "error = 0.488 - 0.130 = +0.358 pp", 704, 456, 350, 24, { size: 13, color: C.muted });
    bullet(slide, ctx, 96, 464, "The model output is a predicted monthly change, measured in percentage points.", { w: 980 });
    bullet(slide, ctx, 96, 512, "ECB policy-rate changes are inputs to prediction; they are not interpreted as identified causal effects.", { w: 980, color: C.teal });
    footer(slide, ctx, "Main target: NFC; household target is a parallel comparison");
    return slide;
  }

  if (n === 4) {
    title(slide, ctx, "Pseudo-out-of-sample evaluation");
    subhead(slide, ctx, "Each annual test block is predicted using only earlier years. All test predictions from 2013 to 2025 are then pooled for the final metrics.", 66, 154, 1040);
    const xs = [86, 286, 486, 686, 886];
    const labs = ["2013", "2014", "2015", "...", "2025"];
    labs.forEach((lab, i) => {
      const fill = lab === "2025" ? C.greenSoft : C.blueSoft;
      const color = lab === "2025" ? C.teal : C.blue;
      rect(slide, ctx, xs[i], 236, 130, 48, fill, { line: ctx.line(color, 1) });
      text(slide, ctx, lab, xs[i], 249, 130, 20, { size: 17, bold: true, color, align: "center" });
      if (i < labs.length - 1) arrow(slide, ctx, xs[i] + 140, 260, 54, C.faint);
    });
    text(slide, ctx, "For test year Y: train on 2003 to Y-1, predict all country-month observations in Y.", 96, 326, 1030, 28, {
      size: 17,
      bold: true,
    });
    flowBox(slide, ctx, 88, 404, 262, 94, "Outer fold", "Train before Y; test on year Y.", C.blue);
    flowBox(slide, ctx, 388, 404, 262, 94, "Inner tuning", "Use validation years Y-3, Y-2, Y-1 inside training data.", C.teal);
    flowBox(slide, ctx, 688, 404, 262, 94, "Final score", "Pool 2013-2025 predictions; compute RMSE and MAE once.", C.red);
    equation(slide, ctx, "RMSE = sqrt(mean((prediction - actual)^2))     MAE = mean(abs(prediction - actual))", 96, 548, 1034, 54, { size: 17, fill: C.paper });
    footer(slide, ctx, "Primary metric: action-window RMSE");
    return slide;
  }

  if (n === 5) {
    title(slide, ctx, "Methodological decisions from previous feedback");
    const x = 82;
    const y = 186;
    const widths = [270, 446, 300];
    tableHeader(slide, ctx, x, y, widths, ["Question", "Decision in this thesis", "How I will phrase it"]);
    tableRow(slide, ctx, x, y + 38, widths, [
      "Can XGBoost work with panel data?",
      "Yes as a supervised feature matrix, but it is not a panel estimator. The design uses country indicators, lags, annual blocks, and no random row split.",
      "Panel structure is handled by design, not by XGBoost itself.",
    ], { h: 104, fill: C.paper, boldFirst: true });
    tableRow(slide, ctx, x, y + 142, widths, [
      "One vector-valued model or two models?",
      "Two scalar-output tasks: NFC is primary; household is the parallel comparison under the same pipeline.",
      "This keeps scoring and interpretation target-specific.",
    ], { h: 92, fill: C.faint2, boldFirst: true });
    tableRow(slide, ctx, x, y + 234, widths, [
      "Does SHAP support the output design?",
      "SHAP is applied to scalar-output tree models. EBM uses native term functions. Both explain predictions, not causes.",
      "Avoid multi-output attribution ambiguity.",
    ], { h: 92, fill: C.paper, boldFirst: true });
    note(slide, ctx, 82, 562, 1016, 56, "Boundary", "Country indicators do not make observations IID. They only give the model a country-specific level adjustment; the main protection is time-aware evaluation.", C.red, C.redSoft);
    footer(slide, ctx);
    return slide;
  }

  if (n === 6) {
    title(slide, ctx, "Model suite and role of each benchmark");
    subhead(slide, ctx, "Models are ordered from a no-information baseline to flexible nonlinear benchmarks; the same suite is run for NFC and household targets.", 66, 154, 1040);
    const x = 80;
    const y = 214;
    const widths = [166, 252, 318, 306];
    tableHeader(slide, ctx, x, y, widths, ["Model", "Architecture", "Feature set used", "Role in the thesis"]);
    const rows = [
      ["ZeroChange", "Constant rule", "No features", "Tests whether changes are predictable at all."],
      ["PolicyLagFE_OLS", "Linear fixed-effect OLS", "Policy-change lags + country FE", "Simple pass-through baseline."],
      ["ECM_policy", "Two-stage ECM", "Policy ECT + short-run controls", "Main econometric benchmark."],
      ["ECM_euribor", "Two-stage ECM", "Euribor ECT + short-run controls", "Market-rate robustness benchmark."],
      ["ElasticNet", "Regularized linear ML", "Controls + specified interactions", "Tests rich but disciplined linear structure."],
      ["EBM", "Additive nonlinear ML", "Controls + country indicators", "Interpretable nonlinear benchmark."],
      ["XGBoost", "Boosted trees", "Controls + country indicators", "Black-box nonlinear benchmark."],
      ["LightGBM", "Boosted trees", "Controls + country indicators", "Alternative tree-boosting benchmark."],
    ];
    rows.forEach((r, i) => tableRow(slide, ctx, x, y + 38 + i * 45, widths, r, {
      h: 45,
      size: 12.2,
      fill: i % 2 === 0 ? C.paper : C.faint2,
      boldFirst: true,
    }));
    footer(slide, ctx, "Same pipeline is run for NFC and household targets");
    return slide;
  }

  if (n === 7) {
    title(slide, ctx, "ZeroChange: the no-adjustment benchmark");
    equation(slide, ctx, "prediction_i,t = 0", 86, 196, 360, 86, { size: 25, bold: true, fill: C.paper });
    text(slide, ctx, "Technical meaning", 520, 198, 250, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 520, 234, "No fitting, no features, no country differences.", { w: 560, size: 15 });
    bullet(slide, ctx, 520, 276, "For every country-month, the predicted lending-rate change is exactly zero.", { w: 570, size: 15, color: C.teal });
    text(slide, ctx, "Why it matters", 92, 342, 250, 22, { size: 14, bold: true, color: C.blue });
    text(slide, ctx, "Monthly lending rates often do not move. A serious model must beat this very simple benchmark, especially during policy-action windows.", 92, 374, 500, 74, {
      size: 18,
      bold: true,
      color: C.ink,
    });
    note(slide, ctx, 654, 350, 358, 98, "Interpretation", "If a model cannot beat ZeroChange, its extra complexity is not buying useful predictive signal.", C.red, C.redSoft);
    miniMetrics(slide, ctx, 92, 500, [["ZeroChange", "0.311", "0.144", false]]);
    footer(slide, ctx);
    return slide;
  }

  if (n === 8) {
    title(slide, ctx, "PolicyLagFE_OLS: delayed policy changes plus country effects");
    equation(slide, ctx, "d_rate_i,t = b0 + b1*dpolicy_t + b2*dpolicy_t-1 + b3*dpolicy_t-2 + b4*dpolicy_t-3 + country_i + error_i,t", 78, 184, 1048, 82, { size: 17, bold: true });
    text(slide, ctx, "Intuition", 88, 314, 220, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 88, 350, "The model assumes a linear relationship: the effect of each policy-rate-change lag is a fixed slope.", { w: 514 });
    bullet(slide, ctx, 88, 406, "Country dummy variables act like country-specific intercepts: NL can have a different average adjustment than AT, DE, or ES.", { w: 514, color: C.teal });
    text(slide, ctx, "Architecture in the pipeline", 680, 314, 310, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 680, 350, "OLS is refit in every expanding-window fold.", { w: 420 });
    bullet(slide, ctx, 680, 392, "Inputs are current policy change, three monthly lags, country FE, and missing indicators.", { w: 420, color: C.teal });
    bullet(slide, ctx, 680, 452, "No macro or banking controls are added here; this keeps it a simple benchmark.", { w: 420, color: C.red });
    miniMetrics(slide, ctx, 88, 516, [["PolicyLagFE_OLS", "0.288", "0.123", true], ["ZeroChange", "0.311", "0.144", false]]);
    footer(slide, ctx);
    return slide;
  }

  if (n === 9) {
    title(slide, ctx, "ECM_policy and ECM_euribor: long-run gap plus short-run adjustment");
    flowBox(slide, ctx, 80, 184, 324, 116, "Stage 1: long-run relation", "lending_rate_i,t = a_i + beta * reference_rate_t + residual_i,t", C.blue);
    arrow(slide, ctx, 418, 242, 82, C.faint);
    flowBox(slide, ctx, 520, 184, 324, 116, "Construct ECT", "ECT_i,t = actual lending rate - fitted long-run lending rate", C.teal);
    arrow(slide, ctx, 858, 242, 82, C.faint);
    flowBox(slide, ctx, 960, 184, 190, 116, "Lag it", "Use ECT_i,t-1 in the short-run equation.", C.red);
    equation(slide, ctx, "d_rate_i,t = policy-change lags + ECT_i,t-1 + macro controls + banking controls + market controls + country_i + error_i,t", 90, 344, 1036, 74, { size: 17, bold: true });
    const x = 94;
    const y = 464;
    const widths = [180, 220, 278, 130, 130];
    tableHeader(slide, ctx, x, y, widths, ["Model", "Reference rate", "Purpose", "NFC RMSE", "HH RMSE"]);
    tableRow(slide, ctx, x, y + 38, widths, ["ECM_policy", "ECB policy_rate", "Main ECM benchmark", "0.287", "0.126"], { h: 48, size: 13.2, fill: C.paper, boldFirst: true });
    tableRow(slide, ctx, x, y + 86, widths, ["ECM_euribor", "euribor_3m", "Market-rate robustness", "0.278", "0.123"], { h: 48, size: 13.2, fill: C.faint2, boldFirst: true });
    text(slide, ctx, "Important implementation point: the long-run ECT is estimated inside each outer training fold, not once on the full sample.", 96, 610, 1020, 24, {
      size: 15,
      bold: true,
      color: C.red,
    });
    footer(slide, ctx);
    return slide;
  }

  if (n === 10) {
    title(slide, ctx, "ElasticNet: regularized linear machine learning");
    equation(slide, ctx, "fit = minimize prediction error + alpha * penalty", 84, 182, 464, 78, { size: 22, bold: true });
    text(slide, ctx, "Penalty mixes L1 and L2", 612, 190, 260, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 612, 226, "L1 can shrink weak coefficients toward zero.", { w: 470 });
    bullet(slide, ctx, 612, 266, "L2 keeps correlated predictors stable instead of letting coefficients explode.", { w: 470, color: C.teal });
    text(slide, ctx, "Feature engineering used here", 92, 326, 340, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 92, 362, "Base controls: policy lags, lagged target/rate dynamics, macro controls, banking controls, sovereign spread, Euribor, country indicators.", { w: 520 });
    bullet(slide, ctx, 92, 440, "Pre-specified interactions: policy lags x ZLB era, sovereign spread, NPL ratio, capital ratio, and HHI.", { w: 520, color: C.teal });
    text(slide, ctx, "Why these interactions?", 682, 326, 280, 22, { size: 14, bold: true, color: C.blue });
    text(slide, ctx, "They encode the thesis idea that policy pass-through may differ by regime, sovereign risk, bank balance-sheet health, and banking-sector structure. ElasticNet then shrinks unhelpful terms.", 682, 362, 390, 96, {
      size: 16,
      bold: true,
      color: C.ink,
    });
    note(slide, ctx, 682, 486, 390, 64, "Tuning", "alpha in {0.001, 0.01, 0.1}; l1_ratio in {0.2, 0.8}; selected inside each outer fold.", C.teal, C.greenSoft);
    miniMetrics(slide, ctx, 92, 536, [["ElasticNet", "0.267", "0.136", true], ["Best baseline", "0.278", "0.123", false]]);
    footer(slide, ctx);
    return slide;
  }

  if (n === 11) {
    title(slide, ctx, "EBM: nonlinear shapes that remain interpretable");
    equation(slide, ctx, "prediction = intercept + f1(x1) + f2(x2) + ... + selected pairwise interactions", 84, 180, 980, 78, { size: 20, bold: true });
    text(slide, ctx, "Architecture", 94, 310, 220, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 94, 346, "Learns one curve per feature using boosted shallow trees.", { w: 470 });
    bullet(slide, ctx, 94, 392, "Continuous variables are discretized into up to 128 bins, so the model learns stable stepwise shapes.", { w: 470, color: C.teal });
    bullet(slide, ctx, 94, 452, "Candidate settings allowed either no interactions or five selected pairwise interactions.", { w: 470, color: C.red });
    text(slide, ctx, "Role in the thesis", 662, 310, 260, 22, { size: 14, bold: true, color: C.blue });
    text(slide, ctx, "EBM is the main glass-box nonlinear model. It tests whether nonlinear feature shapes help prediction while still giving plots that can be discussed directly.", 662, 346, 390, 94, {
      size: 17,
      bold: true,
      color: C.ink,
    });
    note(slide, ctx, 662, 462, 390, 72, "Interpretation caveat", "Current interpretation figures explain the final 2025-fold model unless I extend the code to pool interpretation across folds.", C.red, C.redSoft);
    miniMetrics(slide, ctx, 94, 536, [["EBM", "0.281", "0.138", false], ["Best model", "0.267", "0.123", true]]);
    footer(slide, ctx);
    return slide;
  }

  if (n === 12) {
    title(slide, ctx, "XGBoost: boosted decision trees as a nonlinear benchmark");
    equation(slide, ctx, "prediction = tree_1(x) + tree_2(x) + ... + tree_M(x)", 86, 184, 820, 76, { size: 22, bold: true });
    text(slide, ctx, "How it works", 96, 312, 220, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 96, 348, "Builds many small trees sequentially.", { w: 492 });
    bullet(slide, ctx, 96, 390, "Each new tree focuses on the remaining prediction errors from earlier trees.", { w: 492, color: C.teal });
    bullet(slide, ctx, 96, 444, "Captures nonlinear splits and interactions without manually specifying them.", { w: 492, color: C.red });
    text(slide, ctx, "Panel handling", 674, 312, 220, 22, { size: 14, bold: true, color: C.blue });
    text(slide, ctx, "XGBoost treats rows as supervised observations. The thesis therefore uses country indicators, lagged features, annual expanding windows, and date-based tuning.", 674, 348, 410, 96, {
      size: 17,
      bold: true,
      color: C.ink,
    });
    note(slide, ctx, 674, 470, 410, 64, "Limitation", "It is powerful but less transparent, and the panel is small for unconstrained nonlinear learning.", C.red, C.redSoft);
    miniMetrics(slide, ctx, 96, 536, [["XGBoost", "0.288", "0.144", false], ["ZeroChange", "0.311", "0.144", false]]);
    footer(slide, ctx);
    return slide;
  }

  if (n === 13) {
    title(slide, ctx, "LightGBM: alternative boosted-tree implementation");
    equation(slide, ctx, "Same supervised-learning objective: predict monthly rate changes from the feature matrix", 84, 184, 900, 76, { size: 21, bold: true });
    text(slide, ctx, "Why include it?", 94, 306, 220, 22, { size: 14, bold: true, color: C.blue });
    bullet(slide, ctx, 94, 342, "It is a second strong gradient-boosting benchmark, not a different economic model.", { w: 520 });
    bullet(slide, ctx, 94, 396, "It uses efficient histogram-based tree growth, so the learned tree structure can differ from XGBoost.", { w: 520, color: C.teal });
    bullet(slide, ctx, 94, 456, "It uses the same base feature allowlist and country indicators as EBM and XGBoost.", { w: 520, color: C.red });
    text(slide, ctx, "Interpretation", 694, 306, 220, 22, { size: 14, bold: true, color: C.blue });
    text(slide, ctx, "If LightGBM and XGBoost both fail to dominate simple baselines, the conclusion is stronger: the issue is not one specific tree implementation.", 694, 342, 392, 96, {
      size: 17,
      bold: true,
      color: C.ink,
    });
    note(slide, ctx, 694, 466, 392, 68, "Limitation", "Like XGBoost, it is not inherently a panel-data estimator.", C.red, C.redSoft);
    miniMetrics(slide, ctx, 94, 536, [["LightGBM", "0.284", "0.146", false], ["Best model", "0.267", "0.123", true]]);
    footer(slide, ctx);
    return slide;
  }

  if (n === 14) {
    title(slide, ctx, "NFC results: ElasticNet is best on policy-action windows");
    text(slide, ctx, "Action-window RMSE, pooled out-of-sample predictions from 2013 to 2025; 986 action-window observations.", 84, 156, 980, 22, {
      size: 13.5,
      color: C.muted,
      bold: true,
    });
    barChart(slide, ctx, 92, 226, 360, NFC, 0.32, "ElasticNet");
    rect(slide, ctx, 760, 212, 318, 112, C.greenSoft, { line: ctx.line("#A7D6CA", 1) });
    text(slide, ctx, "Best NFC model", 784, 234, 180, 20, { size: 13, bold: true, color: C.teal });
    text(slide, ctx, "ElasticNet\nRMSE 0.267", 784, 264, 210, 44, { size: 23, bold: true, color: C.ink });
    rect(slide, ctx, 760, 360, 318, 120, C.paper, { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Interpretation", 784, 382, 180, 20, { size: 13, bold: true, color: C.blue });
    text(slide, ctx, "Regularized linear structure with selected interactions generalized better than unconstrained nonlinear flexibility for NFC.", 784, 412, 248, 54, {
      size: 15,
      bold: true,
      color: C.ink,
    });
    rect(slide, ctx, 760, 516, 318, 68, C.paper, { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Improvement vs ZeroChange", 784, 534, 210, 18, { size: 12.5, color: C.muted, bold: true });
    text(slide, ctx, "14.1 percent lower RMSE", 784, 558, 250, 24, { size: 17, bold: true, color: C.teal });
    footer(slide, ctx);
    return slide;
  }

  if (n === 15) {
    title(slide, ctx, "Household results: the simple policy-lag baseline is strongest");
    text(slide, ctx, "Action-window RMSE, same folds and same 986 action-window observations as NFC.", 84, 156, 980, 22, {
      size: 13.5,
      color: C.muted,
      bold: true,
    });
    barChart(slide, ctx, 92, 226, 360, HH, 0.15, "PolicyLagFE_OLS");
    rect(slide, ctx, 760, 212, 336, 112, C.greenSoft, { line: ctx.line("#A7D6CA", 1) });
    text(slide, ctx, "Best household model", 784, 234, 210, 20, { size: 13, bold: true, color: C.teal });
    text(slide, ctx, "PolicyLagFE_OLS\nRMSE 0.123", 784, 264, 248, 44, { size: 23, bold: true, color: C.ink });
    rect(slide, ctx, 760, 360, 336, 124, C.paper, { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Interpretation", 784, 382, 180, 20, { size: 13, bold: true, color: C.blue });
    text(slide, ctx, "For household rates, a simple delayed policy-lag structure with country fixed effects is hard to beat. ECM_euribor is very close.", 784, 412, 270, 60, {
      size: 15,
      bold: true,
      color: C.ink,
    });
    rect(slide, ctx, 760, 520, 336, 68, C.paper, { line: ctx.line(C.faint, 1) });
    text(slide, ctx, "Improvement vs ZeroChange", 784, 538, 210, 18, { size: 12.5, color: C.muted, bold: true });
    text(slide, ctx, "14.8 percent lower RMSE", 784, 562, 250, 24, { size: 17, bold: true, color: C.teal });
    footer(slide, ctx);
    return slide;
  }

  if (n === 16) {
    title(slide, ctx, "Decisions I want to make with your feedback");
    const x = 94;
    const y = 184;
    vline(slide, ctx, x, y + 8, 360, C.faint, 2);
    const items = [
      ["Writing audience", "How much monetary-policy and banking background should be explained for a Data Science thesis reader?"],
      ["Robustness priority", "Should the next pass focus on a learning-curve check, wider hyperparameter grids, or period-specific performance?"],
      ["Interpretation standard", "Are final-fold SHAP/EBM explanations acceptable if labeled clearly, or should I produce pooled fold-level interpretation?"],
      ["Results framing", "Is it defensible to write that regularized/simple models generalize better than unconstrained nonlinear models in this panel?"],
    ];
    items.forEach((item, i) => {
      const yy = y + i * 88;
      rect(slide, ctx, x - 7, yy + 4, 16, 16, i === 0 ? C.blue : i === 1 ? C.teal : i === 2 ? C.red : C.amber);
      text(slide, ctx, item[0], x + 28, yy, 260, 22, { size: 14, bold: true, color: C.ink });
      text(slide, ctx, item[1], x + 306, yy, 720, 48, { size: 16, color: C.ink });
    });
    note(slide, ctx, 94, 574, 940, 58, "Planned next work after the meeting", "Lock one targeted robustness check, refresh final interpretation figures with exact wording, and write the methodology/results chapters around the predictive benchmark finding.", C.teal, C.greenSoft);
    footer(slide, ctx);
    return slide;
  }

  footer(slide, ctx);
  return slide;
}
