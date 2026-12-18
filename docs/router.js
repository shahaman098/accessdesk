// Same scoring as app/router.py, so the site works on static hosting with no server.
(function (global) {
  "use strict";

  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function normalize(t) { return (t || "").trim().toLowerCase().replace(/\s+/g, " "); }
  function matches(q, kw) { return new RegExp("\\b" + escapeRe(kw)).test(q); }

  function scoreEntry(q, entry) {
    const matched = entry.keywords.filter((kw) => matches(q, kw));
    if (!matched.length) return [0, []];
    const base = matched.length / Math.max(entry.keywords.length, 1);
    const boost = Math.min(0.35, 0.15 * matched.length);
    return [Math.min(1, base + boost), matched];
  }

  function result(entry, conf, matched, answer) {
    return {
      intent: entry.intent, label: entry.label,
      confidence: Math.round(conf * 100) / 100,
      answer: answer || entry.answer, plain: answer || entry.plain,
      route_to: entry.route_to, mock_action: entry.mock_action,
      matched_keywords: matched,
    };
  }

  function routeQuestion(question, faq) {
    const general = faq.find((e) => e.intent === "general");
    const q = normalize(question);
    if (!q) return result(general, 0.2, [], "Please type a question, or press the microphone button and speak.");
    let best = [0, null, []];
    for (const entry of faq) {
      if (entry.intent === "general") continue;
      const [score, matched] = scoreEntry(q, entry);
      if (score > best[0]) best = [score, entry, matched];
    }
    const [score, entry, matched] = best;
    if (!entry) {
      const [gs, gm] = scoreEntry(q, general);
      return result(general, gm.length ? Math.max(0.25, gs) : 0.3, gm);
    }
    return result(entry, Math.min(0.95, 0.4 + score), matched);
  }

  global.AccessDeskRouter = { routeQuestion };
  if (typeof module !== "undefined") module.exports = { routeQuestion };
})(typeof window !== "undefined" ? window : globalThis);
