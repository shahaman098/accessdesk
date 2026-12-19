// Assignment-brief simplifier. Deterministic rules, no AI and no server:
// it runs offline in the browser and every change it makes is listed in
// "Words to know", so the learner sees (and learns) the original term.
(function (global) {
  "use strict";

  // [academic phrase, plain replacement]. Longer phrases are tried first.
  const GLOSSARY = [
    ["will be dealt with under the academic misconduct procedure", "counts as cheating and will be investigated"],
    ["students should ensure that", "make sure"],
    ["you should ensure that", "make sure"],
    ["students should", "you should"],
    ["students must", "you must"],
    ["peer-reviewed sources", "peer-reviewed sources (research checked by other experts before it is published)"],
    ["peer-reviewed", "peer-reviewed (checked by other experts)"],
    ["a minimum of", "at least"],
    ["a maximum of", "no more than"],
    ["drawing on", "using"],
    ["will be capped at", "can get no more than"],
    ["in length", "long"],
    ["adolescent", "teenage"],
    ["students are required to", "you need to"],
    ["you are required to", "you need to"],
    ["it is recommended that you", "you should"],
    ["submissions must be made", "hand in your work"],
    ["will be subject to a penalty", "will lose marks"],
    ["demonstrate an understanding of", "show you understand"],
    ["familiarise yourself with", "read"],
    ["familiarize yourself with", "read"],
    ["critically evaluate", "judge the strengths and weaknesses of"],
    ["critically analyse", "look closely at and judge"],
    ["critically analyze", "look closely at and judge"],
    ["should not exceed", "must be no longer than"],
    ["must not exceed", "must be no longer than"],
    ["academic literature", "published research (journal articles and books)"],
    ["academic misconduct", "breaking the rules on honest work"],
    ["generative ai tools", "AI tools such as ChatGPT"],
    ["marking rubric", "marking guide (how marks are given)"],
    ["in accordance with", "following"],
    ["with reference to", "using"],
    ["no later than", "by"],
    ["has been approved", "was agreed"],
    ["inherent in", "that come with"],
    ["prior to", "before"],
    ["trade-offs", "pros and cons"],
    ["plagiarism", "copying someone else's work without saying where it came from"],
    ["rubric", "marking guide"],
    ["appendices", "extra sections at the end"],
    ["appendix", "extra section at the end"],
    ["commencing", "starting"],
    ["commence", "start"],
    ["utilising", "using"],
    ["utilizing", "using"],
    ["utilise", "use"],
    ["utilize", "use"],
    ["furthermore", "also"],
    ["moreover", "also"],
    ["demonstrate", "show"],
    ["justify", "give reasons for"],
    ["evaluate", "judge"],
    ["appropriate", "suitable"],
    ["inappropriate", "wrong"],
    ["excluding", "not counting"],
    ["approximately", "about"],
    ["subsequently", "then"],
    ["therefore", "so"],
    ["however", "but"],
    ["sufficient", "enough"],
    ["obtain", "get"],
    ["ascertain", "find out"],
    ["facilitate", "help"],
    ["methodology", "method"],
    ["synthesise", "combine"],
    ["synthesize", "combine"],
    ["formative", "practice (not marked)"],
    ["summative", "marked"],
    ["regulations", "rules"],
  ].sort((a, b) => b[0].length - a[0].length);

  const TASK = /\b(you need to|you should|you must|make sure|judge|use|read|show|give reasons|hand in|write|include|compare|explain|describe|discuss|create|build|design|present|submit|look closely|plan|choose|test)\b/i;
  const ADDRESSED = /\byou\b|^(make sure|hand in|write|read|include|submit|use|give|show)\b/i;
  const WARN = /\b(lose marks|penalty|copying|cheating|late|after the deadline|no more than \d+\s?%)/i;
  const MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december";
  const DATE = new RegExp(
    "(\\b(?:\\d{1,2}(?::\\d{2})?\\s?(?:am|pm)|12 noon|noon|midday|midnight),?\\s+(?:on\\s+)?)?" +
    "(\\b(?:mon|tues|wednes|thurs|fri|satur|sun)day,?\\s+)?" +
    "\\b\\d{1,2}(?:st|nd|rd|th)?\\s+(?:" + MONTHS + ")(?:\\s+\\d{4})?" +
    "(\\s+(?:at|by)\\s+\\d{1,2}(?::\\d{2})?\\s?(?:am|pm))?", "i");
  const LENGTH = /\b\d[\d,]*(?:\s*(?:-|to)\s*\d[\d,]*)?\s*words\b/i;
  const WEIGHT = /\b\d{1,3}\s?%/;

  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  function sentences(text) {
    const parts = text.replace(/\r/g, "").split(/\n+|(?<=[.!?])\s+(?=[A-Z0-9(])/);
    const out = [];
    for (let p of parts) {
      p = p.trim();
      if (!p) continue;
      if (p.split(/\s+/).length > 22) {
        p.split(/;\s+|,\s+(?=and\b|unless\b|including\b|excluding\b|but\b)/).forEach((x) => x.trim() && out.push(x.trim()));
      } else out.push(p);
    }
    return out;
  }

  function capitalise(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

  // Leading words of a split-off clause, rewritten so the clause stands alone.
  const LEADS = [[/^using\b/i, "Use"], [/^including\b/i, "This includes"], [/^not counting\b/i, "This does not count"]];

  function splitLong(s) {
    if (s.split(/\s+/).length <= 18) return [s];
    const parts = s.split(/,\s+(?=using\b|not counting\b)|\s+and\s+(?=give\b|show\b|use\b|read\b|write\b|include\b)/i);
    return parts.map((x, i) => {
      x = x.trim().replace(/[,;]$/, "");
      if (i > 0) for (const [re, rep] of LEADS) x = x.replace(re, rep);
      if (!/[.!?:)]$/.test(x)) x += ".";
      return capitalise(x);
    });
  }

  function simplifySentence(s, used) {
    let out = s;
    for (const [hard, easy] of GLOSSARY) {
      const re = new RegExp("\\b" + escapeRe(hard) + "\\b", "gi");
      if (re.test(out)) {
        used.set(hard, easy);
        out = out.replace(re, easy);
      }
    }
    out = out.replace(/^(and|but|unless|including)\s+/i, "").trim();
    if (!/[.!?:)]$/.test(out)) out += ".";
    return capitalise(out);
  }

  function syllables(word) {
    const w = word.toLowerCase().replace(/[^a-z]/g, "");
    if (!w) return 0;
    if (w.length <= 3) return 1;
    const groups = w.replace(/(?:[^laeiouy]es|ed|[^laeiouy]e)$/, "").replace(/^y/, "").match(/[aeiouy]{1,2}/g);
    return Math.max(1, groups ? groups.length : 1);
  }

  function readability(sents) {
    const words = sents.join(" ").split(/\s+/).filter((w) => /[a-z]/i.test(w));
    if (!words.length) return { wordsPerSentence: 0, longWordShare: 0, ease: 0 };
    const syl = words.reduce((a, w) => a + syllables(w), 0);
    const long = words.filter((w) => syllables(w) >= 3).length;
    const wps = words.length / sents.length;
    const ease = 206.835 - 1.015 * wps - 84.6 * (syl / words.length);
    return {
      wordsPerSentence: Math.round(wps * 10) / 10,
      longWordShare: Math.round((long / words.length) * 100),
      ease: Math.round(Math.max(0, Math.min(100, ease))),
    };
  }

  function easeLabel(score) {
    if (score >= 70) return "easy";
    if (score >= 50) return "fairly hard";
    if (score >= 30) return "hard";
    return "very hard";
  }

  function simplifyBrief(text) {
    const original = sentences(text || "");
    const used = new Map();
    const plain = original.flatMap((s) => splitLong(simplifySentence(s, used)));
    const find = (re) => { const m = (text || "").match(re); return m ? m[0].trim() : null; };
    const deadline = find(DATE);
    const steps = plain.filter((s) => TASK.test(s) && ADDRESSED.test(s) && !WARN.test(s));
    const warnings = plain.filter((s) => WARN.test(s));
    const before = readability(original);
    const after = readability(plain);
    return {
      facts: { deadline, length: find(LENGTH), weight: find(WEIGHT) },
      steps, warnings, plain,
      words: Array.from(used, ([term, meaning]) => ({ term, meaning }))
        .sort((a, b) => (text || "").toLowerCase().indexOf(a.term) - (text || "").toLowerCase().indexOf(b.term)),
      before: { ...before, label: easeLabel(before.ease) },
      after: { ...after, label: easeLabel(after.ease) },
    };
  }

  const SAMPLE = [
    "CS2001 Coursework 2: Critical Evaluation of a Software Design (40% of the module mark).",
    "Students are required to critically evaluate the architecture of the case-study system provided on the module page, utilising at least two of the design principles discussed in Weeks 3 to 6.",
    "Your report should not exceed 2,000 words, excluding references and appendices.",
    "Prior to commencing the report, it is recommended that you familiarise yourself with the marking rubric.",
    "Furthermore, you must demonstrate an understanding of the trade-offs inherent in the chosen architecture and justify any recommendations with reference to appropriate academic literature.",
    "Submissions must be made via the module page no later than 2pm on Friday 15 January 2027.",
    "Late submissions will be subject to a penalty in accordance with university regulations unless an extension has been approved.",
    "Plagiarism, including the inappropriate use of generative AI tools, will be dealt with under the academic misconduct procedure.",
  ].join(" ");

  global.AccessDeskBrief = { simplifyBrief, SAMPLE };
  if (typeof module !== "undefined") module.exports = { simplifyBrief, SAMPLE };
})(typeof window !== "undefined" ? window : globalThis);
