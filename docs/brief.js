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
    ["grading rubric", "marking guide (how marks are given)"],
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
    ["the relevant scholarly discourse", "what other scholars have written"],
    ["scholarly discourse", "what other scholars have written"],
    ["having due regard to", "following"],
    ["with due regard to", "following"],
    ["unattributed reproduction of published material", "copying published work without saying where it came from"],
    ["collusion", "collusion (working with others on work that must be your own)"],
    ["addressing the following proposition", "answering this statement"],
    ["the following proposition", "this statement"],
    ["regulations", "rules"],
    // Wider coverage, checked against briefs written in other styles (UK, US, school).
    ["students are expected to", "you need to"],
    ["you are expected to", "you need to"],
    ["you will be expected to", "you need to"],
    ["extenuating circumstances", "extenuating circumstances (serious problems outside your control, like illness)"],
    ["literature review", "literature review (a summary of what published research already says)"],
    ["scholarly sources", "scholarly sources (books and journal articles by experts)"],
    ["argumentative essay", "argumentative essay (an essay that argues for one side)"],
    ["will be penalised by deduction of", "will lose"],
    ["will be penalized by deduction of", "will lose"],
    ["will be penalised by", "will lose"],
    ["will be penalized by", "will lose"],
    ["will be penalized", "will lose marks"],
    ["will be penalised", "will lose marks"],
    ["critically discuss", "discuss the strengths and weaknesses of"],
    ["critically assess", "judge the strengths and weaknesses of"],
    ["critically reflect on", "look back honestly at"],
    ["programming paradigms", "programming styles"],
    ["proficiency in", "skill in"],
    ["pertaining to", "about"],
    ["applicable to", "that works for"],
    ["in conjunction with", "together with"],
    ["in order to", "to"],
    ["adhere to", "follow"],
    ["elaborate on", "explain more about"],
    ["incorporate", "include"],
    ["comprehensive", "full"],
    ["contemporary", "current"],
    ["constitutes", "makes up"],
    ["consult", "check with"],
    ["conduct", "do"],
    ["hypothesis", "hypothesis (your best guess at what will happen)"],
    ["articulate", "explain"],
    ["formulate", "work out"],
    ["concise", "short and clear"],
    ["succinct", "short and clear"],
    ["coherent", "clear and well organised"],
    ["rationale", "reasons"],
    ["mandatory", "required"],
    ["compulsory", "required"],
    ["pertinent", "relevant"],
    ["illustrate", "show"],
    ["additionally", "also"],
    ["consequently", "so"],
    ["nevertheless", "but"],
    ["thereby", "so"],
    ["deemed", "seen as"],
    ["ensure that", "make sure"],
    ["ensure", "make sure"],
    ["historiographical context", "historical context (when, why and by whom it was written)"],
    ["primary sources", "primary sources (documents from the time itself)"],
    ["conventions", "rules"],
    ["code of conduct", "code of conduct (rules on how to behave)"],
    ["malpractice", "malpractice (cheating or breaking assessment rules)"],
    ["it is incumbent upon candidates to", "you must"],
    ["it is incumbent upon you to", "you must"],
    ["candidates are invited to", "you need to"],
    ["candidates are required to", "you need to"],
    ["candidates must", "you must"],
    ["candidates should", "you should"],
    ["epistemological assumptions", "assumptions about how we know things"],
    ["epistemological", "about how we know things"],
    ["secondary literature", "secondary literature (what other scholars have written about it)"],
    ["engage substantively with", "work in depth with"],
    ["substantively", "in depth"],
    ["monographs", "monographs (whole books on one topic)"],
    ["monograph", "monograph (a whole book on one topic)"],
    ["interrogate", "question closely"],
    ["underpinning", "behind"],
    ["inclusive of", "including"],
    ["exclusive of", "not counting"],
    ["situating", "placing"],
    ["constituting", "making up"],
  ].sort((a, b) => b[0].length - a[0].length);

  // Verbs that start an instruction ("Write a hypothesis", "List your variables").
  const VERBS = "make sure|hand in|write|read|include|submit|use|give|show|judge|design|list|record|draw|create|build|plan|choose|test|explain|describe|discuss|compare|present|complete|answer|find|research|prepare|produce|follow|check|suggest|propose|summarise|summarize|identify|outline|reflect|collect|measure|label|calculate|do|look|analyse|analyze|situate|evaluate|assess|critique|explore|investigate|justify|refer|remember|bring|upload|deliver|contribute|maintain|keep|state|define|apply|cite|attach|advise|don't forget to|do not forget to|remember to|please|derive|plot|pick|select|sketch|annotate|engage|work|consider|address|question|speak|photograph|implement|measure|place|prove|solve|deduce|compute|estimate|interpret|examine|demonstrate|perform|conduct|carry out|synthesise|synthesize|review|fit|simulate|model";
  const TASK = new RegExp("\\b(you need to|you should|you must|you will|make sure|give reasons|look closely|structured|" + VERBS + ")\\b", "i");
  // An instruction may open with a short label ("Tasks:") or a framing phrase ("In groups of three,").
  const LEAD_IN = "(?:[^:]{1,40}:\\s*)?(?:[^,]{1,40},\\s*)?";
  const IMPERATIVE = new RegExp("^" + LEAD_IN + "(?:" + VERBS + ")\\b", "i");
  const ADDRESSED = new RegExp("\\byou\\b|^(?:[^,]{1,60},\\s*)?(?:your|the) (?:report|essay|work|portfolio|assignment|project|presentation|answers?|poster|video)\\b.*\\b(?:must|should|needs? to)\\b|^(?:[^,]{1,60},\\s*)?(?:each|every|the|your) (?:team|student|group|member|candidate|paper|essay|report|lab book)s? (?:must|should|needs? to|will)\\b", "i");
  const WARN = /\b(lose marks|will lose|penalty|penalties|copying|cheating|late|after the deadline|no more than \d+\s?%|capped|reduced|deduct\w*|letter grade|referred|referral|reported to|malpractice|won't be marked|won't be read|will not be read|investigated|(?<!pass\/)fail|breach|misconduct|zero|disqualif\w*|not be (?:accepted|marked|assessed|considered)|rejected|no credit|lose|loses|(?:receive|get|be given|awarded)\s+(?:a\s+)?0)\b/i;
  const MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december";
  const SHORT_MONTHS = "jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec";
  const ANY_MONTH = "(?:" + MONTHS + "|(?:" + SHORT_MONTHS + ")\\.?)";
  const TIME = "(?:\\d{1,2}(?:[:.]\\d{2})?\\s?(?:am|pm|a\\.m\\.|p\\.m\\.)|\\d{1,2}:\\d{2}|12 noon|noon|midday|midnight)";
  const TZ = "(?:GMT|BST|UTC|EST|EDT|CST|CDT|MST|MDT|PST|PDT|ET|CT|MT|PT|AoE|CET|CEST|AEDT|AEST|NZDT|IST)";
  const DAYNAMES = "(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)";
  const DAY_DATE =
    "(?:\\d{1,2}(?:st|nd|rd|th)?\\s+(?:of\\s+)?" + ANY_MONTH + "(?![a-z])(?:\\s+\\d{4})?" +    // 15 January 2027, 8 Feb
    "|" + ANY_MONTH + "\\s+\\d{1,2}(?:st|nd|rd|th)?\\b(?:,?\\s+\\d{4})?" +         // January 29, 2027
    "|\\d{1,2}[/.]\\d{1,2}[/.]\\d{2,4}" +                                              // 12/02/2027, 03.03.2027
    "|(?<=on\\s|day\\s|day,\\s)\\d{1,2}/\\d{1,2}(?![/\\d]))";                                           // on 3/15                                              // 12/02/2027, 03.03.2027                                                    // 12/02/2027
  const DATE = new RegExp(
    "(\\b" + TIME + "(?:\\s+" + TZ + ")?,?\\s+(?:on\\s+)?)?" +
    "(\\b(?:mon|tues?|wed|wednes|thu|thur|thurs|fri|sat|satur|sun)(?:day)?\\.?,?\\s+)?" +
    "\\b" + DAY_DATE +
    "(,?\\s+(?:(?:at|by)\\s+)?\\(?" + TIME + "\\)?(?:\\s+" + TZ + "\\b)?)?" +
    "|\\b(?:" + TIME + "\\s+on\\s+)?(?:the\\s+(?:" + DAYNAMES + "|final day|last day)\\s+of\\s+)?week\\s+\\d{1,2}\\b", "i");
  const LENGTH = /\b\d[\d,]*(?:\s*(?:-|–|to|and)\s*\d[\d,]*)?[\s-]*(?:words?|pages?|slides?)\b|\bword (?:count|limit)(?:\s+(?:is|of))?:?\s*\d[\d,]*|\b\d+(?:\.\d)?k\s*words?\b|\b(?:one|two|three|four|\d+)\s+sides?\s+of\s+A4\b/i;
  const MINUTES = /\b\d{1,3}(?:\s*(?:-|–|to|and)\s*\d{1,3})?[\s-]*(?:minutes?|mins?)\b/i;
  const MINUTES_HINT = /\b(present|presentation|video|film|cut|talk|conversation|recording|oral|viva|podcast|format|length|duration|documentary|pitch|speech)\b/i;
  const WEIGHT = /\b(?:\d{1,3}|ten|fifteen|twenty(?:-five)?|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)\s?(?:%|per ?cent\b)/i;
  // Sentences that usually hold the real deadline or the real weighting.
  const DUE_HINT = /\b(due|deadline|submit|submission|hand[ -]in|no later than|upload|deliver)\b/i;
  const LENGTH_HINT = /\b(length|limit|maximum|max|no more than|not exceed|exceed|up to|at most|long|word count|between|should be|must be)\b/i;
  const PART_ONLY = /\b(abstract|summary|each|per|bio)\b/i;
  const DUE_HINT_WEAK = /\b(date|by)\b/i;
  const PART = "thesis|argument|figures?|tables?|graphs?|charts?|sources|references|citations|report|essay|work|portfolio|assignment|project|presentation|answers?|poster|video|introduction|methods?|methodology|results|discussion|conclusion|analysis|reflection|proposal|submission|paper|dissertation|literature review|code|repository|demo|slides|plan|bibliography|reference list|appendix";
  const DOC_TASK = new RegExp("^(?:[^,]{1,60},\\s*)?(?:(?:the|your|each|every|all)\\s+)?(?:[\\w-]+\\s+){0,2}(?:" + PART + ")\\s+(?:must|should|needs? to|is required to|are required to)\\s+(?!not\\b|exceed\\b|be\\s+(?:no|under|over|between|at most|less|more|a maximum|approximately|about|around|\\d))", "i");
  const WEIGHT_HINT = /\b(worth|weight|weighting|value|of the module|of your|grade|module mark|counts? for|constitutes|makes up)\b/i;

  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  // `bullets` (optional) collects the indexes of lines that were list items.
  function sentences(text, bullets, headings) {
    text = text.trim().replace(/^["“]|["”]$/g, "").replace(/\b(Q\d{1,2}|Question \d{1,2})\.\s+/gi, "$1: ");
    const raw = text.replace(/\r/g, "").split(/(\n+)|(?<=[.!?]["”’]?)\s+(?=["“]?[A-Z0-9(])/).filter((x) => x !== undefined);
    // Re-join a split made after an abbreviation: always after "e.g." or "Dr.", and after a
    // month or day ("Oct.", "Thurs.") only when a number follows ("Oct. 12"), not "Feb. Late".
    const parts = [];
    for (const piece of raw) {
      if (/^\n+$/.test(piece)) { parts.push(""); continue; }
      const prev = parts.length ? parts[parts.length - 1] : "";
      const always = /\b(?:e\.g|i\.e|etc|dr|mr|mrs|ms|no|vs|approx)\.$/i.test(prev);
      const dated = /\b(?:jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec|mon|tues?|wed|thu|thurs?|fri|sat|sun)\.$/i.test(prev) && /^\d/.test(piece);
      const clock = /\b[ap]\.m\.$/i.test(prev) && /^\(/.test(piece);  // "9 a.m. (start of class)"
      const marker = /^\s*(?:\d{1,2}|[a-h]|[ivx]{1,4})[.)]$/i.test(prev);  // "1." split from "Accept the invite"
      if (prev && (always || dated || marker || clock)) parts[parts.length - 1] = prev + " " + piece;
      else parts.push(piece);
    }
    const out = [];
    for (let p of parts) {
      const LIST_MARK = /^\s*(?:[•\-*–▪◦]\s*|\d{1,2}[.)]\s+|\(?[a-h]\)\s+|\((?:i{1,3}|iv|vi{0,3})\)\s+)/;
      const isBullet = LIST_MARK.test(p);
      p = p.replace(LIST_MARK, "").trim();
      if (!p) continue;
      if (isBullet && bullets) bullets.add(out.length);
      if (headings && !isBullet && (/:$/.test(p) || (!/[.!?;)]$/.test(p) && p.split(/\s+/).length <= 8 && !/\b(?:19|20)\d{2}\b|\b(?:am|pm)\b/i.test(p)))) headings.add(out.length);
      if (p.split(/\s+/).length > 22) {
        splitOutside(p, /;\s+|,\s+(?=and\b|unless\b|including\b|excluding\b|but\b)/g).forEach((x) => x.trim() && out.push(x.trim()));
      } else out.push(p);
    }
    return out;
  }

  // Split at `re`, but never inside brackets: "(maximum 1,800 words, excluding references)" stays whole.
  function splitOutside(s, re) {
    const out = [];
    let start = 0;
    for (const m of s.matchAll(re)) {
      const before = s.slice(0, m.index);
      if ((before.match(/\(/g) || []).length > (before.match(/\)/g) || []).length) continue;
      out.push(s.slice(start, m.index));
      start = m.index + m[0].length;
    }
    out.push(s.slice(start));
    return out;
  }

  function capitalise(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

  // Leading words of a split-off clause, rewritten so the clause stands alone.
  const LEADS = [[/^using\b/i, "Use"], [/^including\b/i, "This includes"], [/^not counting\b/i, "This does not count"]];

  const AND_SPLIT = new RegExp(",\\s+(?=using\\b|not counting\\b)|\\s+and\\s+(?=give\\b|show\\b|use\\b|read\\b|write\\b|include\\b)|\\s+and\\s+to\\s+(?=(?:" + VERBS + ")\\b)", "i");
  function splitLong(s) {
    if (s.split(/\s+/).length <= 18) return [s];
    const parts = splitOutside(s, new RegExp(AND_SPLIT.source, "gi"));
    return parts.map((x, i) => {
      x = x.trim().replace(/[,;]$/, "");
      if (i > 0) for (const [re, rep] of LEADS) x = x.replace(re, rep);
      if (!/[.!?:)"”']$/.test(x)) x += ".";
      return capitalise(x);
    });
  }

  // "Write a hypothesis, list your variables and draw a graph." becomes three
  // checklist items, so each one can be ticked off on its own.
  const LIST_SPLIT = new RegExp(",\\s+(?:and\\s+)?(?=(?:" + VERBS + ")\\b)|\\s+and\\s+(?=(?:" + VERBS + ")\\s+(?:a|an|the|your|all|any|it|them)\\b)", "i");
  function splitList(s) {
    const body = s.replace(/^[^:]{1,40}:\s*/, "").replace(/^in [^,]{1,40},\s*/i, "");
    if (!new RegExp("^(?:" + VERBS + ")\\b", "i").test(body)) return [s];
    const parts = body.split(LIST_SPLIT).map((x) => x.trim()).filter(Boolean);
    if (parts.length < 2) return [s];
    return parts.map((x) => capitalise(/[.!?:]$/.test(x) ? x : x + "."));
  }

  // One pass over the sentence (longest phrase first), so a replacement is never re-glossed:
  // "peer-reviewed sources" is explained once, not twice.
  const GLOSS_MAP = new Map(GLOSSARY.map(([hard, easy]) => [hard.toLowerCase(), easy]));
  const GLOSS_RE = new RegExp("\\b(?:" + GLOSSARY.map(([hard]) => escapeRe(hard)).join("|") + ")\\b", "gi");
  // "The essay must be submitted via the VLE by..." -> "Submit the essay via the VLE by..."
  const PASSIVE_HAND_IN = new RegExp("^(The|Your|All|Each)\\s+((?:[\\w-]+\\s+){0,3}?(?:essay|report|work|assignment|portfolio|project|poster|paper|dissertation|code|file|video|slides|presentation|answers?|coursework|reflection|proposal))\\s+(?:must|should|is to|are to|will need to)\\s+be\\s+(submitted|uploaded|handed in|sent|emailed)\\b", "i");
  const HAND_IN_VERB = { submitted: "Submit", uploaded: "Upload", "handed in": "Hand in", sent: "Send", emailed: "Email" };
  function simplifySentence(s, used) {
    let out = s.replace(GLOSS_RE, (m) => {
      const key = m.toLowerCase();
      used.set(key, GLOSS_MAP.get(key));
      const easy = GLOSS_MAP.get(key);
      return "\u0001" + (/^[A-Z][a-z]/.test(m) && s.indexOf(m) > 0 ? capitalise(easy) : easy);
    });
    // Keep "a"/"an" right after a swap ("an appropriate" becomes "a suitable", not "an suitable").
    out = out.replace(/\b(a|an|A|An) \u0001(\w)/g, (m, art, first) => {
      const vowel = /[aeio]/i.test(first);  // "u" words vary ("a useful", "an unusual"): left as "a"
      const fixed = vowel ? (art[0] === "A" ? "An" : "an") : (art[0] === "A" ? "A" : "a");
      return fixed + " " + first;
    }).replace(/\u0001/g, "");
    // "will lose marks" (from "will be penalised") reads "will lose 10% per day" before an amount.
    out = out.replace(/\bwill lose marks(?=\s+(?:\d|one\b|two\b|three\b|a\s+(?:full\s+)?(?:letter|grade|mark)))/gi, "will lose");
    if (/\byou\b/i.test(out)) out = out.replace(/\btheir(?=\s+(?:own\s+)?(?:argument|essay|answers?|work|report|ideas|analysis|discussion|findings|sources|references|reflection)\b)/gi, "your");
    out = out.replace(PASSIVE_HAND_IN, (m, det, noun, verb) => HAND_IN_VERB[verb.toLowerCase()] + " " + (/^your$/i.test(det) ? "your" : det.toLowerCase()) + " " + noun);
    out = out.replace(/^(and|but|unless|including)\s+/i, "").trim().replace(/\s*[;,]$/, "");
    if (!/[.!?:"”']$/.test(out)) out += ".";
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

  // "worth half of the module", "a quarter of your final grade"
  function fraction(text) {
    const m = (text || "").match(/\b(half|(?:a|one)[ -](?:third|quarter|fifth|tenth))\s+of\s+(?:the|your)\b/i);
    if (!m) return null;
    const word = m[1].toLowerCase().replace(/^(a|one)[ -]/, "");
    return { half: "50%", third: "33%", quarter: "25%", fifth: "20%", tenth: "10%" }[word] + " (" + word + ")";
  }

  // ---- words it could not explain: abbreviations and long words left in the plain version
  const NOT_ACRONYM = new Set(["AI", "UK", "US", "USA", "PDF", "PM", "AM", "OK", "ID", "IT", "PC", "CV", "TV",
    "NOTE", "NOTES", "TASK", "DUE", "ALL", "NOT", "MUST", "LATE", "NO", "AND", "OR", "THE", "FOR", "ONLY",
    "ANY", "NEW", "ONE", "TWO", "YOU", "YOUR", "WILL", "BE", "IS", "DO", "DON'T", "BY", "OF", "TO", "IN", "ON",
    "GMT", "BST", "UTC", "EST", "EDT", "CST", "PST", "PDT", "CET", "AEDT", "AEST", "IST", "NB", "PS", "FAQ",
    "DOCX", "DOC", "PPT", "PPTX", "URL", "A4", "WORD", "PASS", "FAIL", "AND/OR"]);
  const COMMON_LONG = new Set(("university universities information individual individually assignment " +
    "assignments assessment assessments assessed presentation presentations introduction conclusion " +
    "conclusions recommendation recommendations understanding community communication organisation " +
    "organization organisations organizations especially immediately particularly necessary additional " +
    "available approximately original originality material materials education educational experience " +
    "experiences alternative alternatives regulations interesting category categories responsibility " +
    "responsibilities technology technologies academic everything anything everyone anyone variety " +
    "evaluation evaluations considerations consideration application applications appropriate " +
    "appropriately opportunity opportunities environment environmental accessibility automatically " +
    "automatic analysis definitely different difference differences documentation identify identified " +
    "independent independently investigation investigated relationship relationships situation situations " +
    "specifically similarity electronic electronically demonstration demonstrations february january " +
    "laboratory laboratories graduation particular participation participants reflective reliability " +
    "visualisation visualization explanation explanations calculation calculations development " +
    "developments generally criteria criterion compulsory secondary primary capability capabilities " +
    "majority minority activity activities calculator calculators professional professionally identifies " +
    "examination examinations dissertation everyday ourselves yourselves conversation conversations vocabulary " +
    "improvement improvements awareness television photography").split(" "));
  function unexplained(text, plainText, used) {
    const out = [];
    const seen = new Set();
    const add = (w) => { const k = w.toLowerCase(); if (!seen.has(k) && out.length < 8) { seen.add(k); out.push(w); } };
    // Capitals not followed by a number (so module codes like "PSY 101" are left out).
    for (const m of (text || "").matchAll(/\b[A-Z]{2,6}s?\b(?!\s?\d)/g)) {
      const w = m[0].replace(/s$/, "");
      if (!NOT_ACRONYM.has(w) && !/^[IVXL]+$/.test(w)) add(w);
    }
    // Leave out the explanations AccessDesk added itself, then look for long words.
    let rest = plainText;
    for (const meaning of used.values()) rest = rest.split(meaning).join(" ");
    const glossed = Array.from(used.keys()).join(" ");
    let long = 0;
    for (const m of rest.matchAll(/\b[a-z][a-z-]{8,}\b/g)) {
      const w = m[0];
      if (long >= 5 || /ing$/.test(w)) continue;  // "-ing" forms are usually a known verb
      if (syllables(w) >= 4 && !COMMON_LONG.has(w) && !glossed.includes(w) && !COMMON_LONG.has(w.replace(/s$/, ""))) { add(w); long++; }
    }
    return out;
  }

  // ---- planning: turn the deadline into a date and spread the steps over the days before it
  const MONTH_WORD = /^(jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|sept?(ember)?|oct(ober)?|nov(ember)?|dec(ember)?)$/i;
  const MONTH_INDEX = { jan: 0, feb: 1, mar: 2, apr: 3, may: 4, jun: 5, jul: 6, aug: 7, sep: 8, oct: 9, nov: 10, dec: 11 };
  function toISO(d) {
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }
  function fromISO(iso) { return new Date(iso + "T12:00:00"); }
  function addDays(iso, n) { const d = fromISO(iso); d.setDate(d.getDate() + n); return toISO(d); }
  function daysBetween(a, b) { return Math.round((fromISO(b) - fromISO(a)) / 86400000); }
  // A deadline phrase ("2pm on Friday 15 January 2027", "11:59pm EST on 3/15") as YYYY-MM-DD,
  // or null when it does not name a day ("Friday of Week 8"). Numeric dates are read as UK
  // day/month unless that is impossible (3/15 can only be 15 March).
  const WEEKDAY = /\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?\b/i;
  const WEEKDAY_INDEX = { sun: 0, mon: 1, tue: 2, wed: 3, thu: 4, fri: 5, sat: 6 };
  const US_ZONE = /\b(EST|EDT|CST|CDT|MST|MDT|PST|PDT|ET|PT|Eastern|Central|Pacific|Mountain)\b/;
  // The calendar date for day d of month m (0-based); with no year, the next such date from today.
  function resolve(d, m, y, todayISO) {
    if (m < 0 || m > 11 || d < 1 || d > 31) return null;
    const today = todayISO || toISO(new Date());
    // No year: the next time that date comes round, unless it passed in the last
    // month (then it is probably this brief's own deadline, already gone, and the
    // page asks for the date instead of planning a year ahead).
    if (!y) {
      y = fromISO(today).getFullYear();
      const iso = toISO(new Date(+y, m, d, 12));
      if (iso < today && daysBetween(iso, today) > 31) y += 1;
    }
    const date = new Date(+y, m, d, 12);
    return date.getMonth() === m ? toISO(date) : null;
  }
  function deadlineDate(phrase, todayISO) {
    if (!phrase) return null;
    let d, m, y;
    for (const r of phrase.matchAll(/\b(\d{1,2})(?:st|nd|rd|th)?(?:\s+of)?\s+([A-Za-z]{3,9})\.?,?(?:\s+(\d{4}))?/g)) {
      if (MONTH_WORD.test(r[2])) { d = +r[1]; m = MONTH_INDEX[r[2].slice(0, 3).toLowerCase()]; y = r[3]; break; }
    }
    if (m === undefined) {
      for (const r of phrase.matchAll(/\b([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b(?:,?\s+(\d{4}))?/g)) {
        if (MONTH_WORD.test(r[1])) { m = MONTH_INDEX[r[1].slice(0, 3).toLowerCase()]; d = +r[2]; y = r[3]; break; }
      }
    }
    if (m === undefined) {
      const r = phrase.match(/\b(\d{1,2})[\/.](\d{1,2})(?:[\/.](\d{2,4}))?\b/);
      if (!r) return null;
      const a = +r[1], b = +r[2];
      y = r[3] && r[3].length === 2 ? "20" + r[3] : r[3];
      if (a > 12 || b > 12 || a === b) {
        if (a > 12 || b <= 12) { d = a; m = b - 1; } else { m = a - 1; d = b; }
      } else {
        // Both readings are possible (2/9). A weekday in the phrase settles it ("Tuesday 2/9"),
        // then a US time zone; otherwise UK day/month.
        const uk = resolve(a, b - 1, y, todayISO), us = resolve(b, a - 1, y, todayISO);
        const wd = WEEKDAY.exec(phrase);
        const day = wd ? WEEKDAY_INDEX[wd[1].slice(0, 3).toLowerCase()] : -1;
        if (day >= 0 && us && fromISO(us).getDay() === day && !(uk && fromISO(uk).getDay() === day)) return us;
        if (day >= 0 && uk && fromISO(uk).getDay() === day) return uk;
        return US_ZONE.test(phrase) ? us : uk;
      }
    }
    if (!y) {
      // "Friday, December 10th": a weekday in the phrase picks the year it fits.
      const wd = WEEKDAY.exec(phrase);
      if (wd) {
        const want = WEEKDAY_INDEX[wd[1].slice(0, 3).toLowerCase()];
        const today = todayISO || toISO(new Date());
        const base = fromISO(today).getFullYear();
        const fits = [base, base + 1].map((yy) => resolve(d, m, yy, today))
          .filter((iso) => iso && fromISO(iso).getDay() === want && daysBetween(iso, today) <= 31);
        if (fits.length) return fits.find((iso) => iso >= today) || fits[0];
      }
    }
    return resolve(d, m, y, todayISO);
  }
  const HAND_IN = /\b(hand (?:it |this |your work )?in|submit|upload)\b/i;
  // Spread the steps evenly from the start day to the day before the hand-in date; the
  // hand-in step (or a "check and hand in" step) goes on the hand-in date itself.
  function makePlan(steps, startISO, dueISO) {
    const span = daysBetween(startISO, dueISO);
    if (!steps.length || !(span >= 0)) return [];
    const handIn = steps.filter((s) => HAND_IN.test(s));
    // A step that says it comes first ("Before starting the report, read...") is done first.
    const first = (s) => /^(before|first|start by)\b/i.test(s);
    const rest = steps.filter((s) => !HAND_IN.test(s));
    const work = rest.filter(first).concat(rest.filter((s) => !first(s)));
    const plan = work.map((step, i) => ({ date: span === 0 ? startISO : addDays(startISO, Math.floor(i * span / work.length)), step }));
    (handIn.length ? handIn : ["Check your work against this checklist and hand it in."])
      .forEach((step) => plan.push({ date: dueISO, step }));
    return plan;
  }
  // The plan as a calendar file (all-day events), made on the device: nothing is uploaded.
  function planToICS(plan, now) {
    // Unique per file, so importing a second assignment's plan never replaces the first.
    const t = (now || new Date()).toISOString().replace(/[-:]/g, "").replace(/\.\d+/, "");
    const id = t + "-" + Math.random().toString(36).slice(2, 10);
    const esc = (t) => t.replace(/[\\;,]/g, (c) => "\\" + c);
    const fold = (line) => line.length <= 74 ? line : line.slice(0, 74) + "\r\n " + fold(line.slice(74));
    const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AccessDesk//Plan my time//EN", "CALSCALE:GREGORIAN"];
    plan.forEach((p, i) => {
      const day = p.date.replace(/-/g, "");
      lines.push("BEGIN:VEVENT", "UID:" + id + "-" + i + "@accessdesk", "DTSTAMP:" + t,
        "DTSTART;VALUE=DATE:" + day, "DTEND;VALUE=DATE:" + addDays(p.date, 1).replace(/-/g, ""),
        fold("SUMMARY:" + esc("Assignment step " + (i + 1) + ": " + p.step)), "END:VEVENT");
    });
    lines.push("END:VCALENDAR");
    return lines.join("\r\n") + "\r\n";
  }

  // "Practise the words": pick what each academic phrase means, so the learner keeps the
  // vocabulary for the next brief instead of depending on AccessDesk. Choices are fixed for a
  // given phrase (no randomness), and wrong choices are other glossary meanings.
  function plainMeaning(term, meaning) {
    const m = meaning.match(/^(.*?)\s*\((.+)\)$/);
    return m && m[1].toLowerCase().includes(term.split(/[\s-]/)[0].toLowerCase()) ? m[2] : meaning;
  }
  const same = (a, b) => { const n = (t) => t.toLowerCase().replace(/[^a-z ]/g, "").replace(/s\b/g, ""); return n(a) === n(b); };
  function hash(t) { let h = 7; for (const c of t) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; }
  const POOL = Array.from(new Set(GLOSSARY.map(([hard, easy]) => plainMeaning(hard, easy))))
    .filter((x) => x.split(" ").length >= 2 && !/^you\b/i.test(x));
  // Meanings that would read as a second right answer ("pros and cons" for "judge the
  // strengths and weaknesses of") are never offered as wrong choices.
  const KIN = [/\b(?:strength|weakness|pros|cons|advantage|disadvantage|judge|assess|evaluat|critic|merit)/i,
    /\b(?:read|look at|study|go through|get to know)\b/i, /\b(?:published|research|journal|article|book|source)/i];
  const akin = (a, b) => KIN.some((re) => re.test(a) && re.test(b));
  function practice(words, max = 4) {
    const items = words
      .map((w) => ({ term: w.term, meaning: plainMeaning(w.term, w.meaning) }))
      .filter((w) => w.term.length >= 7 && w.meaning.toLowerCase() !== w.term && !/^(?:candidates|students|you)\b/i.test(w.term) && !/^you\b/i.test(w.meaning))
      .filter((w, i, all) => all.findIndex((x) => same(x.meaning, w.meaning)) === i)  // "appendix" and "appendices": one question
      .filter((w) => !w.term.split(/[\s-]+/).some((t) => t.length > 3 && w.meaning.toLowerCase().includes(t)));  // too easy if the answer repeats the phrase
    // Academic vocabulary worth keeping: short phrases (up to three words) with the most
    // syllables ("academic literature", "critically evaluate"), then back into the brief's order.
    const weight = (t) => t.split(/\s+/).length > 3 ? -1 : t.split(/[\s-]+/).reduce((n, w) => n + syllables(w), 0);
    const keep = new Set(items.slice().sort((a, b) => weight(b.term) - weight(a.term)).slice(0, max).map((w) => w.term));
    items.splice(0, items.length, ...items.filter((w) => keep.has(w.term)));
    return items.map((w) => {
      // One wrong choice from this brief's other phrases (if any), the rest from the glossary,
      // of a similar length so the answer does not stand out.
      const own = items.map((x) => x.meaning).filter((x) => x !== w.meaning);
      const size = w.meaning.split(" ").length;
      const pool = POOL.filter((x) => Math.abs(x.split(" ").length - size) <= 3);
      const cands = (own.length ? [own[hash(w.term) % own.length]] : [])
        .concat(pool.map((_, k) => pool[(hash(w.term) + 7 * k) % pool.length]));
      const wrong = [];
      for (let k = 0; wrong.length < 2 && k < cands.length; k++) {
        const cand = cands[k];
        const close = (x, y) => same(x, y) || (" " + x + " ").toLowerCase().includes(" " + y.toLowerCase() + " ") || (" " + y + " ").toLowerCase().includes(" " + x.toLowerCase() + " ");
        if (!close(cand, w.meaning) && !akin(cand, w.meaning) && !wrong.some((x) => close(x, cand)) && !cand.toLowerCase().includes(w.term)) wrong.push(cand);
      }
      const at = hash(w.term + "*") % 3;
      const options = wrong.slice();
      options.splice(at, 0, w.meaning);
      return { term: w.term, meaning: w.meaning, options, answer: at };
    });
  }

  function simplifyBrief(text) {
    const bullets = new Set();
    const headings = new Set();
    const original = sentences(text || "", bullets, headings);
    const used = new Map();
    const fromBullet = new Set();  // plain sentences that came from a list item
    const fromHeading = new Set();  // plain sentences that were a heading or a list intro
    const warnOriginal = new Set();  // plain sentences whose original wording was a warning
    const plain = original.flatMap((s, i) => {
      const out = splitLong(simplifySentence(s, used));
      if (bullets.has(i)) out.forEach((x) => fromBullet.add(x));
      if (headings.has(i)) out.forEach((x) => fromHeading.add(x));
      if (out.length === 1 && WARN.test(s)) warnOriginal.add(out[0]);
      return out;
    });
    const isWarn = (s) => WARN.test(s) || warnOriginal.has(s);
    // Prefer a match inside a sentence that looks like it is about this fact,
    // so a penalty percentage or a reading-week date is not taken as the answer.
    // Prefer a match inside a sentence that looks like it is about this fact, so a penalty
    // percentage or a reading-week date is not taken as the answer. Without a hinted match,
    // take the first match in any sentence that is not a warning (unless fallback is off).
    const find = (re, hint, skip, opts = {}) => {
      const clean = opts.clean || ((x) => x);
      for (const pass of opts.fallback === false ? [hint] : [hint, null]) {
        for (const raw of original) {
          const s = clean(raw);
          if (pass && !pass.test(s)) continue;
          if (skip && skip.test(s)) continue;
          const m = s.match(re);
          if (m) return m[0].trim().replace(/,$/, "");
        }
      }
      return null;
    };
    let deadline = find(DATE, DUE_HINT, null, { fallback: false }) || find(DATE, DUE_HINT_WEAK);
    if (deadline) deadline = deadline.replace(/(?<!\b[ap]\.m)\.$/i, "");
    if (deadline && /^week/i.test(deadline)) deadline = capitalise(deadline.toLowerCase());
    const total = find(/\b(?:\d{1,2},\d{3}|\d{3,5})(?=\s+(?:words\s+)?in total\b)/, /\bwords?\b/, null, { fallback: false });
    let length = (total && total + " words in total") ||
      find(LENGTH, LENGTH_HINT, PART_ONLY, { fallback: false }) || find(LENGTH, null, PART_ONLY) || find(LENGTH) ||
      find(MINUTES, MINUTES_HINT, null, { fallback: false });
    if (length) {
      length = length.replace(/^word (?:count|limit)(?:\s+(?:is|of))?:?\s*(.*)$/i, "$1 words")
        .replace(/^(\d[\d,]*)\s+and\s+(\d[\d,]*)/i, "$1 to $2")
        .replace(/-(words?|pages?|minutes?)$/i, " $1").replace(/\b(word|page|minute|slide)$/i, "$1s");
    }
    // "±10%" is a word-count tolerance, never the weighting; a fraction in a weighting sentence
    // ("Value: one third of the grade") beats a stray percentage elsewhere.
    const noTolerance = (x) => x.replace(/(?:±|\+\/-|plus or minus)\s?\d{1,3}\s?%/gi, "");
    const weight = find(WEIGHT, WEIGHT_HINT, WARN, { fallback: false, clean: noTolerance }) ||
      fraction(original.filter((x) => WEIGHT_HINT.test(x)).join(" ")) ||
      find(WEIGHT, null, WARN, { clean: noTolerance }) || fraction(text);
    const steps = plain
      .filter((s) => !fromHeading.has(s) && (fromBullet.has(s) || DOC_TASK.test(s) || (TASK.test(s) && (ADDRESSED.test(s) || IMPERATIVE.test(s)))) && !isWarn(s))
      .flatMap(splitList);
    const warnings = plain.filter(isWarn);
    const before = readability(original);
    const after = readability(plain);
    const words = Array.from(used, ([term, meaning]) => ({ term, meaning }))
      .sort((a, b) => (text || "").toLowerCase().indexOf(a.term) - (text || "").toLowerCase().indexOf(b.term));
    return {
      facts: { deadline, length, weight },
      steps, warnings, plain, words,
      practice: practice(words),
      check: unexplained(text, plain.join(" "), used),
      dueDate: deadlineDate(deadline),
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

  global.AccessDeskBrief = { simplifyBrief, SAMPLE, deadlineDate, makePlan, planToICS };
  if (typeof module !== "undefined") module.exports = { simplifyBrief, SAMPLE, deadlineDate, makePlan, planToICS };
})(typeof window !== "undefined" ? window : globalThis);
