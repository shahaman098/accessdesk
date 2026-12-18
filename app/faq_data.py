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
    mock_action: str


FAQ_ENTRIES: tuple[FaqEntry, ...] = (
    FaqEntry(
        intent="adjustments",
        label="Reasonable adjustments",
        keywords=(
            "adjustment", "disability", "disabled", "dyslexi", "adhd", "autis",
            "neurodiverg", "dsa", "extra time", "exam", "extension", "learning support",
        ),
        answer=(
            "You can ask for reasonable adjustments (for example extra exam time, rest breaks, "
            "lecture recordings or alternative formats) through Disability and Neurodiversity "
            "Services. You do not need a formal diagnosis to start the conversation. Your "
            "request has been flagged so an adviser contacts you within two working days."
        ),
        plain=(
            "You can ask for changes that help you study. For example: more time in exams. "
            "You do not need a diagnosis to ask. An adviser will contact you in 2 working days."
        ),
        route_to="disability_services",
        mock_action="open_adjustment_request",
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
        mock_action="send_access_map",
    ),
    FaqEntry(
        intent="communication_access",
        label="Captions, BSL and hearing access",
        keywords=(
            "bsl", "sign language", "interpreter", "caption", "subtitle", "deaf",
            "hard of hearing", "hearing", "transcript", "loop", "lip read",
        ),
        answer=(
            "Society events can book a BSL interpreter or live captioner with 5 working days' "
            "notice, paid from the Students' Union access fund. Recorded talks get captions and "
            "a transcript. Main lecture theatres have hearing loops."
        ),
        plain=(
            "We can book a BSL interpreter or live captions for events. Please ask 5 working "
            "days before. Recorded talks will have captions and a written transcript."
        ),
        route_to="events_access_coordinator",
        mock_action="request_interpreter",
    ),
    FaqEntry(
        intent="sensory_quiet_space",
        label="Quiet spaces and sensory needs",
        keywords=(
            "quiet", "quiet room", "sensory", "overwhelm", "noisy", "loud", "anxiety", "anxious",
            "crowd", "calm", "busy", "low light",
        ),
        answer=(
            "Every society event has a marked quiet room nearby, and event pages list expected "
            "noise, lighting and crowd levels in advance. You can leave and come back at any "
            "time, no explanation needed."
        ),
        plain=(
            "There is a quiet room near every event. Event pages tell you how loud and busy "
            "it will be. You can leave and come back at any time."
        ),
        route_to="events_access_coordinator",
        mock_action="share_sensory_guide",
    ),
    FaqEntry(
        intent="accessible_formats",
        label="Accessible formats",
        keywords=(
            "screen reader", "large print", "braille", "easy read", "format",
            "blind", "visually impaired", "low vision", "font", "colour", "color",
        ),
        answer=(
            "Any society document can be sent as large print, easy read, plain text for screen "
            "readers, or Braille (allow 10 working days for Braille). Tell us the format and "
            "the document."
        ),
        plain=(
            "We can send any document in large print, easy read, plain text or Braille. "
            "Tell us which document and which format."
        ),
        route_to="committee_inbox",
        mock_action="queue_format_conversion",
    ),
    FaqEntry(
        intent="membership",
        label="Membership",
        keywords=("join", "member", "signup", "sign up", "fee", "hardship"),
        answer=(
            "Membership is open all year. Fill the Students' Union form and pay the £5 fee. "
            "If cost is a barrier, the hardship waiver makes it free, no questions asked."
        ),
        plain="You can join at any time. It costs £5. If you cannot pay, you can join for free.",
        route_to="membership_bot",
        mock_action="hold_signup_slot",
    ),
    FaqEntry(
        intent="events",
        label="Events",
        keywords=("event", "workshop", "talk", "when", "next", "calendar", "meetup"),
        answer=(
            "We run weekly study sessions on Wednesdays at 6pm and a monthly industry talk. "
            "Every event page lists step-free access, captions and quiet-room details."
        ),
        plain=(
            "Study sessions are every Wednesday at 6pm. There is a talk every month. "
            "Each event page says how to get in and what support is there."
        ),
        route_to="events_team",
        mock_action="send_event_digest",
    ),
    FaqEntry(
        intent="room_booking",
        label="Room booking",
        keywords=("book", "room", "venue", "hall", "location", "where"),
        answer=(
            "Room bookings go through the Students' Union portal. Filter by 'step-free' and "
            "'hearing loop' when you book. For urgent changes, email the committee."
        ),
        plain=(
            "Book rooms on the Students' Union website. You can choose rooms with no steps "
            "and with hearing loops."
        ),
        route_to="committee_inbox",
        mock_action="mock_room_hold",
    ),
    FaqEntry(
        intent="welfare",
        label="Welfare and safety",
        keywords=(
            "complaint", "harass", "unsafe", "welfare", "discriminat", "bullied",
            "emergency", "support",
        ),
        answer=(
            "Your message is treated confidentially. A welfare officer will contact you within "
            "one working day. In an emergency call campus security or 999."
        ),
        plain=(
            "Your message is private. A welfare officer will contact you in 1 working day. "
            "In an emergency, call 999."
        ),
        route_to="welfare_officer",
        mock_action="escalate_priority",
    ),
    FaqEntry(
        intent="general",
        label="General",
        keywords=("hello", "hi", "who", "about", "society"),
        answer=(
            "AccessDesk answers questions about access, adjustments, events and membership, "
            "and sends anything it cannot answer to a person. Try asking about step-free "
            "routes, captions, quiet rooms or extra exam time."
        ),
        plain=(
            "Ask me about getting into buildings, captions, quiet rooms, or help with exams. "
            "If I cannot answer, a person will."
        ),
        route_to="general_inbox",
        mock_action="log_interaction",
    ),
)


def as_json_records() -> list[dict]:
    return [{**asdict(e), "keywords": list(e.keywords)} for e in FAQ_ENTRIES]
