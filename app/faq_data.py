"""Campus help corpus: access-first answers with plain-language versions.

Each entry has a standard answer and a plain-language answer (short sentences,
common words) for readers with dyslexia, learning disabilities, or English as
an additional language. `docs/faq.json` is generated from this file by
`scripts/export_faq.py` so the static site and the API share one source.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class FaqEntry:
    intent: str
    label: str
    keywords: tuple[str, ...]
    answer: str
    plain: str
    route_to: str
    # Phrases that mean someone may be in danger. If any of them appears, this entry
    # answers, whatever else the question mentions (exams, lectures, deadlines).
    urgent: tuple[str, ...] = ()


FAQ_ENTRIES: tuple[FaqEntry, ...] = (
    FaqEntry(
        intent="adjustments",
        label="Reasonable adjustments",
        keywords=(
            "adjustment", "disability", "disabled", "dyslexi", "adhd", "autis",
            "neurodiverg", "dsa", "extra time", "exam", "extension", "learning support",
            "presentation", "oral", "viva", "stammer", "stutter", "speech", "more time",
            "assistance dog", "guide dog",
        ),
        answer=(
            "You can ask for reasonable adjustments (for example extra exam time, rest breaks, "
            "coursework extensions, an alternative to an oral presentation, lecture recordings "
            "or alternative formats) through Disability and Neurodiversity "
            "Services. You do not need a formal diagnosis to start the conversation. This page "
            "does not send anything: contact Disability and Neurodiversity Services yourself to "
            "start a request."
        ),
        plain=(
            "You can ask for changes that help you study. For example: more time in exams or "
            "for coursework, or another way to do a presentation. "
            "You do not need a diagnosis to ask. Contact Disability Services to ask."
        ),
        route_to="disability_services",
    ),
    FaqEntry(
        intent="step_free_access",
        label="Step-free access and routes",
        keywords=(
            "wheelchair", "step-free", "step free", "lift", "elevator", "ramp", "stairs",
            "steps", "accessible entrance", "accessible toilet", "mobility", "parking", "route",
        ),
        answer=(
            "Every teaching building has a step-free entrance. If a lift is out of service, "
            "the estates team posts it on the access map and will move your session to an "
            "accessible room on request. Blue-badge bays are next to each main entrance."
        ),
        plain=(
            "All teaching buildings have a way in with no steps. If a lift is broken, "
            "we can move your class to another room. Blue-badge parking is by each main door."
        ),
        route_to="estates_access_team",
    ),
    FaqEntry(
        intent="language_support",
        label="English as an additional language",
        keywords=(
            "english", "first language", "second language", "language", "translat", "eal",
            "international student", "don't understand", "dont understand",
        ),
        answer=(
            "The Academic English team runs free drop-ins and one-to-one sessions on reading "
            "assignment briefs and academic writing. You can also paste your brief into "
            "'Understand an assignment brief' on this page to get a shorter, plainer version "
            "with the deadline and tasks pulled out."
        ),
        plain=(
            "The Academic English team can help you for free. You can also paste your assignment "
            "brief into the box at the top of this page. It makes the brief shorter and clearer."
        ),
        route_to="academic_english_team",
    ),
    FaqEntry(
        intent="digital_access",
        label="Internet, devices and offline study",
        keywords=(
            "internet", "wifi", "wi-fi", "offline", "connection", "bandwidth", "mobile data",
            "laptop", "device", "old phone", "computer",
        ),
        answer=(
            "Students can borrow a laptop or a mobile data dongle from the library for the term. "
            "Lecture recordings and readings can be downloaded on campus Wi-Fi to use offline. "
            "This page also keeps working without a connection once it has loaded."
        ),
        plain=(
            "You can borrow a laptop or a data dongle from the library. You can download lectures "
            "to watch offline. This page works offline after it loads once."
        ),
        route_to="library_it_desk",
    ),
    FaqEntry(
        intent="communication_access",
        label="Captions, BSL and hearing access",
        keywords=(
            "bsl", "sign language", "interpreter", "caption", "subtitle", "deaf",
            "hard of hearing", "hear", "transcript", "loop", "lip read",
        ),
        answer=(
            "Disability Services can book a BSL interpreter or live captioner for lectures, "
            "seminars, vivas and exams, ideally with 5 working days' notice. Recorded lectures "
            "get captions and a transcript. Main lecture theatres have hearing loops."
        ),
        plain=(
            "You can get a BSL interpreter or live captions for classes, vivas and exams. Ask "
            "5 working days before if you can. Recorded lectures have captions and a transcript."
        ),
        route_to="disability_services",
    ),
    FaqEntry(
        intent="sensory_quiet_space",
        label="Quiet spaces and sensory needs",
        keywords=(
            "quiet", "quiet room", "sensory", "overwhelm", "noisy", "loud", "anxiety", "anxious",
            "crowd", "calm", "busy", "low light",
        ),
        answer=(
            "The library has bookable quiet study rooms and a low-light zone. For exams, you can "
            "ask for a smaller, quieter room as a reasonable adjustment. In a lecture or seminar "
            "you can step out and come back at any time, no explanation needed."
        ),
        plain=(
            "The library has quiet rooms you can book. You can ask to sit exams in a smaller, "
            "quieter room. You can leave a class and come back at any time."
        ),
        route_to="library_it_desk",
    ),
    FaqEntry(
        intent="accessible_formats",
        label="Accessible formats",
        keywords=(
            "screen reader", "large print", "braille", "easy read", "format",
            "blind", "visually impaired", "low vision", "partially sighted", "sight loss",
            "audiobook", "audio version", "audio format", "font", "colour", "color",
        ),
        answer=(
            "Reading lists, slides and handouts can be provided as large print, easy read, "
            "screen-reader-friendly files, or Braille (allow 10 working days for Braille). Ask "
            "the library's alternative formats service and name the document and format."
        ),
        plain=(
            "You can get readings and slides in large print, easy read or Braille. Ask the "
            "library. Say which document and which format."
        ),
        route_to="library_it_desk",
    ),
    FaqEntry(
        intent="lecture_access",
        label="Keeping up with lectures",
        keywords=(
            "lecture", "recorded", "recording", "too fast", "keep up", "slides",
            "lecture notes", "notes", "replay", "missed a lecture", "missed the lecture",
        ),
        answer=(
            "Most lectures are recorded and appear on the module page within 24 hours, with "
            "automatic captions. Slides are posted before the lecture so you can read ahead or "
            "enlarge them. If a lecture you need was not recorded, ask the module leader; a "
            "reasonable adjustment can make recording a requirement for your modules."
        ),
        plain=(
            "Most lectures are recorded. You can watch them again within 1 day, with captions. "
            "Slides go online before the lecture. If a lecture was not recorded, ask your lecturer."
        ),
        route_to="module_leader",
    ),
    FaqEntry(
        intent="attendance_health",
        label="Health, attendance and missed classes",
        keywords=(
            "chronic", "fatigue", "illness", "ill", "sick", "condition", "pain", "hospital",
            "missing", "miss", "attendance", "absence", "absent", "morning", "9am",
        ),
        answer=(
            "If a health condition makes you miss classes, you can ask for adjustments such as "
            "recorded seminars, flexible attendance or later sessions, through Disability and "
            "Neurodiversity Services. For a short illness, tell your module leader and use the "
            "extenuating circumstances process if it affects a deadline."
        ),
        plain=(
            "If your health makes you miss classes, you can ask for changes. For example: "
            "recordings, or later classes. Contact Disability Services. If you are ill near a "
            "deadline, tell your lecturer."
        ),
        route_to="disability_services",
    ),
    FaqEntry(
        intent="reading_load",
        label="Reading lists and study skills",
        keywords=(
            "too much to read", "readings", "study skills", "note-taking", "plan my reading",
            "essay", "writing", "organise", "organize", "focus",
        ),
        answer=(
            "Study skills advisers run free one-to-one sessions on planning reading, note-taking "
            "and essay structure. Ask your module leader which readings are essential. Text-to-"
            "speech software is free on library computers, and this page can read a brief aloud."
        ),
        plain=(
            "Study skills advisers can help you plan your reading, for free. Ask your lecturer "
            "which readings matter most. Library computers can read text aloud to you."
        ),
        route_to="academic_english_team",
    ),
    FaqEntry(
        intent="mental_health",
        label="Mental health and crisis support",
        keywords=(
            "suicid", "self-harm", "self harm", "kill myself", "end my life", "want to die",
            "mental health", "depress", "crisis", "can't cope", "cant cope", "hopeless",
            "end it all", "alive anymore", "alive any more", "don't want to live", "dont want to live",
            "hurt myself", "overdose", "not safe",
        ),
        answer=(
            "If you are in danger or thinking about suicide, call 999 now, or Samaritans free on "
            "116 123 at any time, day or night. For ongoing support, contact the university "
            "wellbeing service; mental health conditions can also count for reasonable "
            "adjustments, such as extensions, through Disability and Neurodiversity Services."
        ),
        plain=(
            "If you are in danger or thinking about suicide, call 999 now. Or call Samaritans "
            "for free on 116 123, any time. You can also contact the wellbeing service."
        ),
        route_to="welfare_officer",
        urgent=(
            "suicid", "self-harm", "self harm", "kill myself", "killing myself",
            "end my life", "ending my life", "end my own life", "take my life", "take my own life",
            "taking my life", "want to die", "wanna die", "end it all", "ending it all",
            "alive anymore", "alive any more", "don't want to live", "dont want to live",
            "do not want to live", "hurt myself", "hurting myself", "harm myself", "overdose",
            "too many pills", "better off dead", "better off without me", "no reason to live",
            "nothing to live for", "don't want to be here anymore", "dont want to be here anymore",
            "if i was gone", "if i were gone",
        ),
    ),
    FaqEntry(
        intent="welfare",
        label="Welfare and safety",
        keywords=(
            "complaint", "harass", "unsafe", "welfare", "discriminat", "bullied", "racis",
            "emergency", "support",
        ),
        answer=(
            "Contact the student welfare team directly; this page does not send messages. "
            "Reports are treated confidentially. In an emergency call campus security or 999; "
            "Samaritans are free on 116 123, day or night."
        ),
        plain=(
            "Contact the welfare team. They keep it private. This page does not send messages. "
            "In an emergency, call 999."
        ),
        route_to="welfare_officer",
    ),
    FaqEntry(
        intent="general",
        label="General",
        keywords=("hello", "hi", "who", "about"),
        answer=(
            "I can't answer that one yet. I answer questions about access to learning: extra "
            "exam time, lectures, health and attendance, captions, formats, quiet spaces and "
            "English support. For anything else, contact Student Services directly. If you "
            "are in danger, call 999; Samaritans are free on 116 123."
        ),
        plain=(
            "I can't answer that yet. Ask me about exams, lectures, captions or quiet rooms. "
            "Or contact Student Services. If you are in danger, call 999. Samaritans: 116 123."
        ),
        route_to="general_inbox",
    ),
)


def as_json_records() -> list[dict]:
    return [{**asdict(e), "keywords": list(e.keywords), "urgent": list(e.urgent)} for e in FAQ_ENTRIES]
