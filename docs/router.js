// Same scoring as app/router.py, so the site works on static hosting with no server.
(function (global) {
  "use strict";

  const WEAK = new Set(["when", "next", "where", "talk", "hall", "location", "calendar", "notes", "slides", "language", "computer"]);
  const MIN_SCORE = 0.8;
  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function normalize(t) { return (t || "").trim().toLowerCase().replace(/\u2019/g, "'").replace(/\s+/g, " "); }
  function weight(kw) { return WEAK.has(kw) ? 0.4 : 1 + 0.2 * (kw.split(" ").length - 1); }
  function matches(q, kw) { return new RegExp("\\b" + escapeRe(kw)).test(q); }

  function scoreEntry(q, entry) {
    const matched = entry.keywords.filter((kw) => matches(q, kw));
    const score = matched.reduce((a, kw) => a + weight(kw), 0);
    return [Math.round(score * 10000) / 10000, matched];
  }

  function result(entry, conf, matched, answer) {
    return {
      intent: entry.intent, label: entry.label,
      confidence: Math.round(conf * 100) / 100,
      answer: answer || entry.answer, plain: answer || entry.plain,
      route_to: entry.route_to,
      matched_keywords: matched,
    };
  }

  function routeQuestion(question, faq) {
    const general = faq.find((e) => e.intent === "general");
    const q = normalize(question);
    if (!q) return result(general, 0.2, [], "Please type a question, or press the microphone button and speak.");
    // Safety first: an urgent phrase ("end it all") answers before any scoring.
    for (const entry of faq) {
      const urgent = (entry.urgent || []).filter((kw) => matches(q, kw));
      if (urgent.length) return result(entry, 0.95, urgent);
    }
    let best = [0, null, []];
    for (const entry of faq) {
      if (entry.intent === "general") continue;
      const [score, matched] = scoreEntry(q, entry);
      if (score > best[0]) best = [score, entry, matched];
    }
    const [score, entry, matched] = best;
    if (!entry || score < MIN_SCORE) {
      const gm = scoreEntry(q, general)[1];
      return result(general, 0.3, gm);
    }
    return result(entry, Math.min(0.95, 0.35 + 0.2 * score), matched);
  }

  global.AccessDeskRouter = { routeQuestion };
  if (typeof module !== "undefined") module.exports = { routeQuestion };
})(typeof window !== "undefined" ? window : globalThis);
