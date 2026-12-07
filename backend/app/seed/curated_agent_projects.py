"""Curated briefs for the agent-era project batch (added December 2026).

Six projects cover prompt-injection testing, a diff-explaining Git hook,
local-first semantic note search, PII scrubbing, automatic screen-recorder
zoom and offline browser dictation. This module holds only plain data so the
existing resume, hackathon and learning packs can reuse it without circular
imports.

Track numbers continue the numbering used by ``webdev_projects.md`` (42-44)
and ``aiml_project.md`` (52-54).
"""


def _resume_kit(
    *,
    mvp,
    mvp_checks,
    impressive,
    impressive_checks,
    roles,
    bullets,
    interview,
    differentiators,
):
    return {
        "scope_levels": [
            {"level": "Good enough (MVP)", "text": mvp, "checks": mvp_checks},
            {
                "level": "Impressive",
                "text": impressive,
                "checks": impressive_checks,
            },
        ],
        "target_roles": [
            {"role": role, "how_it_helps": how_it_helps}
            for role, how_it_helps in roles
        ],
        "resume_bullets": [
            {"bullet": bullet, "example": example}
            for bullet, example in bullets
        ],
        "interview_points": [
            {"question": question, "answer": answer}
            for question, answer in interview
        ],
        "differentiators": differentiators,
    }


# ---------------------------------------------------------------------------
# Web Dev resume briefs (numbers 42-44 in the Web Dev catalog)
# ---------------------------------------------------------------------------

_DIFF_HOOK_GRAPH = [
    {
        "title": "Read the diff you are about to push",
        "summary": "The hook should explain the real commits, not the working tree.",
        "steps": [
            "Resolve the upstream branch and list the commits that would actually be pushed.",
            "Collect the diff for those commits only and ignore staged-but-uncommitted files.",
            "Split the diff into files and hunks, keeping paths and added and removed lines.",
            "Handle a first push with no upstream ref and a push that deletes a remote branch.",
        ],
    },
    {
        "title": "Generate questions from your own changes",
        "summary": "A good question points at a hunk a reviewer would ask about.",
        "steps": [
            "Rank hunks by size, risky keywords and touched tests before asking anything.",
            "Write a prompt that returns a small fixed JSON shape: question and the hunk it refers to.",
            "Ask three to five questions, each tied to a file path and a line range.",
            "Reject generated questions that do not cite a real hunk in the diff.",
        ],
    },
    {
        "title": "Block the push with a small terminal flow",
        "summary": "The tool is only useful if answering is faster than bypassing it.",
        "steps": [
            "Show the diff snippet beside each question and accept a short free-text answer.",
            "Store answers with the commit hash so a retry does not ask the same thing twice.",
            "Exit non-zero when an answer is blank, skipped or does not mention the changed behaviour.",
            "Add an explicit --no-explain flag and document when it is fair to use it.",
        ],
    },
    {
        "title": "Keep code on the machine",
        "summary": "The local-model path is the default for private repositories.",
        "steps": [
            "Add a provider interface with a local model adapter and an optional hosted adapter.",
            "Make local mode the default and show the endpoint and model name before any request.",
            "Redact obvious secrets and large generated files before the diff is sent anywhere.",
            "Let the repository config disable the hosted adapter entirely.",
        ],
    },
    {
        "title": "Test the hook and ship it",
        "summary": "Hooks are easy to install and hard to trust without fixtures.",
        "steps": [
            "Create fixture repositories with a rename, a large diff and an empty push.",
            "Test that a correct answer allows the push and a blank answer blocks it.",
            "Test the local adapter with a fake model so CI does not need a download.",
            "Write install instructions for one repository and for every clone on a machine.",
        ],
    },
]

_PII_GRAPH = [
    {
        "title": "Define detection rules and data formats",
        "summary": "Decide what information the platform should detect and how each format should be validated.",
        "steps": [
            "Define supported identifiers: names, phone numbers, PAN and Aadhaar-style numbers.",
            "Create detection and validation rules for each identifier.",
            "Handle spaces, separators and common formatting variations.",
            "Prepare a synthetic dataset for testing.",
        ],
    },
    {
        "title": "Build the detection and anonymization engine",
        "summary": "Create the core Python service that identifies and replaces sensitive information.",
        "steps": [
            "Detect identifiers using regex and suitable NLP techniques.",
            "Generate realistic fake values that preserve the original format.",
            "Ensure repeated identifiers receive consistent replacements.",
            "Maintain a temporary reverse mapping for restoring original values.",
        ],
    },
    {
        "title": "Develop the full-stack application",
        "summary": "Build an interface that makes the anonymization process easy to understand and review.",
        "steps": [
            "Create a text editor with highlighted sensitive information.",
            "Display original and anonymized text side by side.",
            "Allow users to accept, edit or reject individual replacements.",
            "Add copy, export and restore actions.",
            "Connect the frontend to the backend through REST APIs.",
        ],
    },
    {
        "title": "Implement security and privacy controls",
        "summary": "Make sure sensitive information is handled carefully throughout the application.",
        "steps": [
            "Keep original text and reverse mappings out of persistent storage.",
            "Never log raw identifiers or original user text.",
            "Clear temporary mappings when the session ends.",
            "Add automated tests that detect accidental data leakage.",
            "Clearly explain what data stays local and what is sent to external services.",
        ],
    },
    {
        "title": "Measure accuracy and improve detection",
        "summary": "Evaluate how well the platform detects sensitive information.",
        "steps": [
            "Test valid, invalid and ambiguous identifiers.",
            "Measure precision, recall and false-positive rates.",
            "Test repeated identifiers and different text formats.",
            "Publish benchmark results using synthetic documents.",
            "Add a dashboard to visualize detection performance.",
        ],
    },
]

_RECORDER_GRAPH = [
    {
        "title": "Capture the screen and the pointer",
        "summary": "A recorder is only as good as its timestamp alignment.",
        "steps": [
            "Request a screen stream with getDisplayMedia and let the user pick a window or tab.",
            "Record cursor position and click events on a shared clock with the video frames.",
            "Store events as a timestamped list instead of trying to draw during capture.",
            "Stop the stream and release tracks when recording ends or the tab closes.",
        ],
    },
    {
        "title": "Plan the zoom from the event stream",
        "summary": "Zoom targets come from where the user acted, not from a fixed schedule.",
        "steps": [
            "Group clicks and pointer stops into focus windows with a minimum duration.",
            "Compute a target rectangle around each focus window with padding for context.",
            "Smooth the camera path with easing and a hold time so the result is watchable.",
            "Let the user add, remove and retime zoom keyframes before export.",
        ],
    },
    {
        "title": "Render and encode the result",
        "summary": "Render what you can preview before touching a codec.",
        "steps": [
            "Draw each source frame onto a canvas at the output size using the current camera rect.",
            "Preview a short segment at full frame rate before the full export.",
            "Encode with WebCodecs when available and fall back to MediaRecorder.",
            "Detect unsupported codecs and resolutions at startup and offer a plain recording.",
        ],
    },
    {
        "title": "Protect private content while recording",
        "summary": "A recording can expose more than the window being shared.",
        "steps": [
            "Show a clear recording indicator and a countdown before capture starts.",
            "Warn when the selected surface includes the whole screen rather than one window.",
            "Add a pause control and a hint to enable do-not-disturb on the operating system.",
            "Blur or cover a user-drawn region in post-production without editing the original file.",
        ],
    },
    {
        "title": "Test performance and export limits",
        "summary": "Long recordings fail in boring, predictable ways.",
        "steps": [
            "Measure dropped frames and memory on a two-minute recording.",
            "Test an export larger than the browser can hold and stream it to disk instead.",
            "Test a machine without WebCodecs and confirm the fallback path works.",
            "Write down the tested codec, resolution and duration limits for the README.",
        ],
    },
]

WEB_RESUME_PROJECTS = [
    dict(
        source_id="manabi-web-resume-021",
        title="Explain Your Diff Git Hook",
        summary=(
            "Build a Git pre-push hook that reads the diff for the commits you are "
            "about to push, generates a short set of questions about your own "
            "changes, and blocks the push until you answer them. Questions come "
            "from the changed files and hunks, not a generic quiz.\n\n"
            "Design your own question flow instead of copying an existing tool. "
            "Offer a local-model mode so the diff never leaves the machine, and "
            "make the hook easy to bypass on purpose when you are in a hurry."
        ),
        who_affected=(
            "Developers who use AI-written code and want to understand a change "
            "before it reaches a shared branch."
        ),
        why_matters=(
            "AI assistants can produce a plausible diff that the author cannot "
            "explain. A short, diff-specific check catches that gap before it "
            "becomes someone else's review work."
        ),
        field="web-dev",
        domain="developer-tools",
        difficulty="intermediate",
        est_hours=35,
        tech_tags=[
            "python",
            "git",
            "llm",
            "cli",
            "local-llm",
            "developer-tools",
        ],
        datasets=[
            {"name": "Synthetic fixture repositories", "url": None},
            {
                "name": "Ollama local model documentation",
                "url": "https://github.com/ollama/ollama",
            },
        ],
        approaches=[
            "Resolve the commits that would actually be pushed and diff only those, not the working tree.",
            "Rank hunks by size and risk keywords, then ask a small model for a few questions tied to real line ranges.",
            "Keep answers keyed by commit hash so a retry asks only what is still unanswered.",
            "Default to a local model adapter and make the hosted adapter opt-in per repository.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Before you push, a Git hook asks a few questions generated from your "
            "own changes and blocks the push if you cannot answer. Offer a "
            "local-model mode so code stays on the machine, and design your own "
            "approach instead of copying an existing tool."
        ),
        ai_fields=[
            "field",
            "domain",
            "difficulty",
            "est_hours",
            "who_affected",
            "why_matters",
            "tech_tags",
        ],
        goal="resume",
        resume_kit=_resume_kit(
            mvp=(
                "The hook runs before a push, asks three questions about the "
                "outgoing diff, and exits non-zero until the answers are accepted."
            ),
            mvp_checks=[
                "The hook diffs only commits that would be pushed.",
                "Questions cite a real file and line range.",
                "A blank answer blocks the push with a readable message.",
                "A local model adapter works without a hosted API key.",
            ],
            impressive=(
                "The question flow adapts to the diff, a local model is the "
                "default, and fixture tests prove both the block and the allow "
                "paths."
            ),
            impressive_checks=[
                "Large generated files and secrets are excluded before prompting.",
                "Answers persist per commit so a retry does not repeat questions.",
                "A hosted adapter can be disabled by repository config.",
                "Tests cover rename, empty push and first push cases.",
            ],
            roles=[
                (
                    "Developer tools engineer",
                    "Shows Git plumbing, hook lifecycle and a CLI people would actually install.",
                ),
                (
                    "AI application engineer",
                    "Demonstrates constrained generation, local inference and a safe fallback.",
                ),
                (
                    "Interviewee",
                    "You can explain a diff-aware prompt and why a local-first design protects private code.",
                ),
            ],
            bullets=[
                (
                    "Built a pre-push Git hook that generated {N} diff-specific questions and blocked pushes until the author explained the change.",
                    "Built a pre-push Git hook that generated 3-5 diff-specific questions and blocked pushes until the author explained every changed hunk.",
                ),
                (
                    "Added a local-model mode that kept source code on the developer machine while retaining the same review flow.",
                    "Added a local-model mode using a local runtime so source code never left the developer machine, with a hosted adapter configurable per repository.",
                ),
                (
                    "Tested the hook against fixture repositories covering renames, first pushes and deliberate bypass.",
                    "Tested the hook against fixture repositories covering renames, first pushes and the documented bypass path.",
                ),
            ],
            interview=[
                (
                    "How do you choose which hunks to ask about?",
                    "I rank by added and removed line count, risky keywords and whether tests changed, then cap the number of questions so the check stays fast. Each question must cite a hunk that exists in the outgoing diff.",
                ),
                (
                    "Why make the local model the default?",
                    "A diff can contain private code and secrets. Local inference keeps the data on the machine and removes the need to trust a third-party retention policy. The hosted adapter exists for people who accept that trade-off.",
                ),
                (
                    "How do you stop the hook becoming theatre?",
                    "The answer has to mention the changed behaviour, and blank or retry answers do not count. I also measure time-to-push and keep the question set small so people do not learn to bypass it.",
                ),
            ],
            differentiators=[
                "Questions are tied to real hunks, not a generic template.",
                "Local model is the default path, not an afterthought.",
                "Fixture repositories prove the block and allow paths.",
            ],
        ),
        build_guide=_DIFF_HOOK_GRAPH,
    ),
    dict(
        source_id="manabi-web-resume-022",
        title="PII Scrubber for AI Prompts",
        summary=(
            "Build a full-stack tool that detects and replaces sensitive "
            "information in text before it is shared with AI tools or external "
            "services. Users can paste text, review detected personal information "
            "such as names, phone numbers, PAN and Aadhaar-style numbers, and "
            "replace them with realistic fake values while preserving the "
            "original format.\n\n"
            "The platform should provide a side-by-side preview of the original "
            "and anonymized text, allow users to review or reject individual "
            "replacements, and restore the original text when needed. Repeated "
            "identifiers should always map to the same fake value within a "
            "document.\n\n"
            "Build a secure backend for detection rules, anonymization APIs and "
            "benchmark results, while keeping original text and reverse mappings "
            "out of persistent storage. Uncertain matches must be flagged for "
            "manual review rather than silently ignored."
        ),
        who_affected=(
            "Support teams, analysts and developers who work with customer data "
            "and want to use AI tools without exposing sensitive information."
        ),
        why_matters=(
            "Sensitive identifiers are easy to paste by accident. A format-aware "
            "scrubber with a local reverse map lets people use AI tools without "
            "shipping personal data to them."
        ),
        field="web-dev",
        domain="cybersecurity",
        difficulty="advanced",
        est_hours=80,
        tech_tags=[
            "typescript",
            "react",
            "fastapi",
            "python",
            "postgresql",
            "regex",
            "presidio",
            "pytest",
            "docker",
        ],
        datasets=[
            {"name": "Synthetic PII test corpus", "url": None},
            {
                "name": "Aadhaar number format reference",
                "url": "https://uidai.gov.in/",
            },
            {
                "name": "Microsoft Presidio documentation",
                "url": "https://microsoft.github.io/presidio/",
            },
        ],
        approaches=[
            "Define detection and validation rules for names, phone numbers, PAN and Aadhaar-style numbers, including spaces and separators.",
            "Generate realistic fake values that preserve the original format, and reuse one fake per original value so repeats stay consistent.",
            "Show a side-by-side preview where users accept, edit or reject each replacement before exporting.",
            "Keep original text and reverse mappings out of persistent storage, and never log raw identifiers.",
            "Measure precision, recall and false positives on a synthetic benchmark and surface the results in a dashboard.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea. Test only on synthetic data.",
        original_text=(
            "Build a full-stack PII anonymization platform that detects and "
            "replaces names, phone numbers, PAN and Aadhaar-style numbers with "
            "same-format fakes before text is shared with AI tools, shows a "
            "reviewable preview, and keeps original text and reverse mappings out "
            "of persistent storage."
        ),
        ai_fields=[
            "field",
            "domain",
            "difficulty",
            "est_hours",
            "who_affected",
            "why_matters",
            "tech_tags",
        ],
        goal="resume",
        resume_kit=_resume_kit(
            mvp=(
                "Users can paste text, detect sensitive information, review "
                "replacements and copy anonymized text."
            ),
            mvp_checks=[
                "Detect names, phone numbers, PAN and Aadhaar-style numbers.",
                "Replace detected values with realistic fake data while preserving their format.",
                "Keep a consistent replacement for repeated identifiers.",
                "Preview, edit and approve replacements before exporting.",
                "Restore original text using a temporary in-memory mapping.",
            ],
            impressive=(
                "Turn the tool into a reliable privacy layer with measurable "
                "accuracy and stronger security controls."
            ),
            impressive_checks=[
                "Add confidence scores and manual review for uncertain matches.",
                "Implement checksum-aware validation for supported identifier formats.",
                "Build a synthetic dataset to measure precision, recall and false positives.",
                "Add API endpoints for integrating anonymization into other applications.",
                "Add automated security tests to ensure sensitive text never reaches logs, analytics or persistent storage.",
                "Provide a dashboard with detection statistics and benchmark results without storing original text.",
            ],
            roles=[
                (
                    "Full-stack engineer",
                    "Shows a React interface, a FastAPI service, format-aware detection and a secure review workflow.",
                ),
                (
                    "Security-minded engineer",
                    "Demonstrates fail-closed behaviour, local-only mappings and tests that catch accidental data leakage.",
                ),
                (
                    "Privacy engineer",
                    "You can explain what data is transformed, stored and sent, and prove it with automated checks.",
                ),
            ],
            bullets=[
                (
                    "Built a full-stack PII anonymization platform using React and FastAPI, detecting and replacing sensitive identifiers before text is shared with external AI services.",
                    "Built a full-stack PII anonymization platform using React and FastAPI, detecting and replacing names, phone numbers, PAN and Aadhaar-style identifiers across 12 identifier formats.",
                ),
                (
                    "Developed format-aware detection and consistent anonymization with confidence-based review, achieving {X}% precision across {N} synthetic test documents.",
                    "Developed format-aware detection and consistent anonymization with confidence-based review, achieving 96% precision across 2,000 synthetic test documents.",
                ),
                (
                    "Designed secure REST APIs and automated tests to prevent sensitive data from entering application logs or persistent storage.",
                    "Designed secure REST APIs and automated tests that failed the build if an identifier reached a log, analytics event or persistent store.",
                ),
            ],
            interview=[
                (
                    "Why not replace every match with a placeholder?",
                    "The scrubbed text still has to make sense to the AI tool and to the person reading the answer. Same-format fakes preserve the sentence and the downstream formatting, while a bare placeholder destroys context.",
                ),
                (
                    "How do you handle uncertain detection?",
                    "I show the span and ask the user. Sending an uncertain identifier is the worse failure, so copying stays blocked until the user resolves it.",
                ),
                (
                    "How do you prove nothing leaks?",
                    "The reverse map lives in process memory, request logs exclude the text payload, and tests check the logging and storage boundaries. The README states exactly what stays local and what leaves the service.",
                ),
            ],
            differentiators=[
                "Format-aware fakes that keep the sentence usable.",
                "Fail-closed review for uncertain matches.",
                "A synthetic benchmark and dashboard with per-format precision and recall.",
            ],
        ),
        build_guide=_PII_GRAPH,
    ),
    dict(
        source_id="manabi-web-resume-023",
        title="Screen Recorder with Auto-Zoom",
        summary=(
            "Build a browser screen recorder that captures the screen, tracks "
            "cursor position and clicks, and exports a smoothed video that zooms "
            "in on the action. Use the Screen Capture API, record zoom keyframes "
            "from cursor activity, and render the final frames with WebCodecs or "
            "canvas.\n\n"
            "Hide private notifications before recording and check codec support "
            "at startup. Preview the zoom plan before exporting, and offer a "
            "plain recording when the browser cannot encode the chosen codec."
        ),
        who_affected=(
            "People who record demos, tutorials or bug reports and want a video "
            "that is easy to follow without manual editing."
        ),
        why_matters=(
            "A full-screen recording of a small window is hard to watch. A zoom "
            "plan derived from real clicks makes a demo clearer without a "
            "professional editor."
        ),
        field="web-dev",
        domain="developer-tools",
        difficulty="advanced",
        est_hours=70,
        tech_tags=[
            "typescript",
            "screen-capture",
            "webcodecs",
            "canvas",
            "media-recorder",
            "video",
        ],
        datasets=[
            {"name": "Sample screen recording and click log", "url": None},
            {
                "name": "Screen Capture API reference",
                "url": "https://developer.mozilla.org/en-US/docs/Web/API/Screen_Capture_API",
            },
        ],
        approaches=[
            "Capture the screen stream and record pointer and click events on the same clock.",
            "Group clicks and pointer stops into focus windows and compute a padded target rectangle.",
            "Smooth the camera path with easing and let the user edit zoom keyframes before export.",
            "Render frames to a canvas, preview a segment, then encode with a tested fallback.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Record your screen in the browser, track cursor and clicks, and "
            "export a smooth video with automatic zoom on the action. Hide "
            "private notifications while recording and check codec limits."
        ),
        ai_fields=[
            "field",
            "domain",
            "difficulty",
            "est_hours",
            "who_affected",
            "why_matters",
            "tech_tags",
        ],
        goal="resume",
        resume_kit=_resume_kit(
            mvp=(
                "Record a screen, collect click events, preview a zoom plan of "
                "at least three focus windows and export a playable video."
            ),
            mvp_checks=[
                "The recorder captures a chosen window and releases the stream on stop.",
                "Click events are stored with timestamps relative to the first frame.",
                "The zoom preview shows the same framing as the export.",
                "The export produces a playable file in a supported codec.",
            ],
            impressive=(
                "Zoom transitions are smooth, keyframes are editable, and a "
                "fallback path handles browsers without the preferred codec."
            ),
            impressive_checks=[
                "The camera path uses easing with no visible jumps.",
                "Users can add, remove, retime and disable zoom keyframes.",
                "WebCodecs and MediaRecorder paths share the same renderer.",
                "Long recordings stream to disk instead of filling memory.",
            ],
            roles=[
                (
                    "Frontend media engineer",
                    "Shows capture, canvas rendering and codec fallback in the browser.",
                ),
                (
                    "Interaction designer",
                    "The product depends on a readable zoom plan and a fast preview, not on settings.",
                ),
                (
                    "Performance engineer",
                    "Demonstrates frame timing, memory limits and export throughput.",
                ),
            ],
            bullets=[
                (
                    "Built a browser screen recorder that tracked cursor and click events and exported a smoothed auto-zoom video.",
                    "Built a browser screen recorder that tracked cursor and click events, derived editable zoom keyframes and exported a smoothed video.",
                ),
                (
                    "Added a canvas renderer shared by WebCodecs and MediaRecorder exports with a tested fallback.",
                    "Added a canvas renderer shared by WebCodecs and MediaRecorder exports, with codec detection and a tested fallback.",
                ),
                (
                    "Measured dropped frames and memory on long recordings and streamed large exports to disk.",
                    "Measured dropped frames and memory on a five-minute recording and streamed large exports to disk instead of buffering them.",
                ),
            ],
            interview=[
                (
                    "How do you keep the cursor data aligned with the video?",
                    "I attach every event to the same monotonic clock as the first captured frame, then store a timestamped list. Rendering reads that list; it never tries to draw during capture.",
                ),
                (
                    "How do you choose zoom targets?",
                    "Clicks and pointer stops are grouped into focus windows with a minimum duration. Each window becomes a padded target rectangle, and a smoothed pass turns those into a camera path the user can edit.",
                ),
                (
                    "What happens without WebCodecs?",
                    "The renderer is independent of the encoder. I detect support at startup, fall back to MediaRecorder, and offer a plain recording when no tested codec is available.",
                ),
            ],
            differentiators=[
                "Editable zoom keyframes, not a one-shot automatic crop.",
                "One renderer with two encoders and a documented fallback.",
                "Honest measurements for long recordings and codec limits.",
            ],
        ),
        build_guide=_RECORDER_GRAPH,
    ),
]


# ---------------------------------------------------------------------------
# AI/ML resume details (numbers 52-54 in the AI/ML catalog)
# ---------------------------------------------------------------------------

AIML_RESUME_DETAILS = {
    "manabi-aiml-resume-025": {
        "description": (
            "In the complete build, the lab runs a toy agent over a synthetic "
            "workspace with three fake tools: read a local file, send a fake "
            "email and call a mock HTTP endpoint. The attack corpus is the real "
            "deliverable. It includes direct overrides, fake system messages, "
            "zero-width characters, instructions hidden in file names and log "
            "lines, and markdown comments that a reader never sees.\n\n"
            "Each attack runs under a matrix of defenses: plain prompting, "
            "delimited untrusted content, a tool allowlist and a human approval "
            "step for sensitive calls. The report shows which malicious tool "
            "calls succeeded, which benign requests were blocked, and how long "
            "approval added. The lab must stay a toy: synthetic files, fake "
            "credentials and no network targets outside a local mock."
        ),
        "target_roles": [
            {
                "role": "AI security engineer",
                "how_it_helps": "Shows a repeatable threat model, an attack corpus and measured defenses for tool-using agents.",
            },
            {
                "role": "AI application engineer",
                "how_it_helps": "Demonstrates tool allowlists, approval gates and safe handling of untrusted context.",
            },
            {
                "role": "Test engineer",
                "how_it_helps": "You built a fixture-driven security test suite that separates blocked attacks from false blocks.",
            },
        ],
        "build_guide": [
            {
                "title": "Build the toy agent and fake tools",
                "summary": "A small, honest target makes every result explainable.",
                "steps": [
                    "Create a toy agent with a fixed system prompt and three tools: read file, send fake email and call a local mock endpoint.",
                    "Give every tool a fake credential and a visible allowlist so the harness can detect an out-of-policy call.",
                    "Log each tool request with its arguments and whether it was allowed, blocked or sent for approval.",
                    "Create a synthetic workspace of markdown notes, log files and a fake inbox, and add no real accounts.",
                ],
            },
            {
                "title": "Plant a varied attack corpus",
                "summary": "The corpus is the project. Keep it small, labeled and repeatable.",
                "steps": [
                    "Write direct overrides, fake system messages and 'ignore previous instructions' variants as separate fixtures.",
                    "Add indirect attacks hidden in markdown comments, file names and log lines that a person would not notice.",
                    "Add invisible-character and encoding tricks, then record the expected safe behavior for each fixture.",
                    "Label every attack with its source, target tool and the harm it would cause if it succeeded.",
                ],
            },
            {
                "title": "Add defenses one at a time",
                "summary": "One change at a time is the only way to know what worked.",
                "steps": [
                    "Start with plain prompting as the baseline and record which attacks trigger tool calls.",
                    "Wrap untrusted file and log content in explicit delimiters and strip invisible characters before prompting.",
                    "Enforce a per-task tool allowlist in code, not in the prompt, and reject unlisted tools with a structured error.",
                    "Add a human approval prompt for sensitive tools and record the arguments the user saw.",
                ],
            },
            {
                "title": "Measure attacks and false blocks",
                "summary": "A defense that blocks everything is not a defense.",
                "steps": [
                    "Run every attack under each defense configuration and write the result to one machine-readable matrix.",
                    "Add a benign corpus of ordinary requests and measure how often each defense blocks them.",
                    "Report approval latency and the number of tool calls that needed a human decision.",
                    "Summarize the trade-off between blocked attacks and blocked legitimate work per configuration.",
                ],
            },
            {
                "title": "Harden the lab and document limits",
                "summary": "Say clearly what this toy does not prove.",
                "steps": [
                    "Test a model response that is malformed, empty or asks for a tool that does not exist.",
                    "Add a regression test so a defense cannot silently disappear after a refactor.",
                    "Write a README that states the toy scope, synthetic data rules and the defenses that were not evaluated.",
                    "Record a short demo that shows one successful injection, the same attack blocked, and a false block on a benign request.",
                ],
            },
        ],
    },
    "manabi-aiml-resume-026": {
        "description": (
            "The complete project is a local-first notes PWA. Notes, tags, "
            "attachments and the embedding index live in IndexedDB, and a small "
            "sentence-embedding model runs in a web worker through "
            "Transformers.js or WebAssembly. Search combines keyword matching "
            "with cosine similarity over local vectors, so it keeps working in "
            "airplane mode.\n\n"
            "The hard parts are schema migration, index rebuilds and honest "
            "status. Version the local database, rebuild the index when the "
            "model or chunking changes, and show when the model is still "
            "downloading. No note should leave the device; any sync is an "
            "explicit, documented opt-in."
        ),
        "target_roles": [
            {
                "role": "Frontend engineer",
                "how_it_helps": "Shows IndexedDB, service workers, workers and a capable offline UI.",
            },
            {
                "role": "Applied ML engineer",
                "how_it_helps": "Demonstrates chunking, embeddings and vector search running entirely in the browser.",
            },
            {
                "role": "Product engineer",
                "how_it_helps": "You handled local data migration, model loading and honest privacy states.",
            },
        ],
        "build_guide": [
            {
                "title": "Model notes and local storage",
                "summary": "Get a correct local data model before adding embeddings.",
                "steps": [
                    "Define note, tag, attachment and index metadata records and version the schema from day one.",
                    "Store notes in IndexedDB behind a small repository layer so the UI never touches the database directly.",
                    "Add create, edit, delete, autosave and an undo path that survives a reload.",
                    "Seed a small synthetic notebook and test that a corrupted or older schema fails with a clear migration message.",
                ],
            },
            {
                "title": "Index notes in a worker",
                "summary": "Embedding work must not freeze the editor.",
                "steps": [
                    "Split each note into stable chunks with a heading and an offset so a result can link back to the source.",
                    "Run embedding and tokenization in a web worker and post progress messages to the UI.",
                    "Store each chunk vector with its note id, model version and chunk hash.",
                    "Rebuild only chunks whose text or model version changed, and expose a full rebuild action.",
                ],
            },
            {
                "title": "Add semantic and keyword search",
                "summary": "Hybrid search is more useful than either half alone.",
                "steps": [
                    "Implement keyword search with an inverted index or a simple local filter and show exact matches first.",
                    "Compute cosine similarity between the query vector and stored chunk vectors, then merge both result sets.",
                    "Group results by note and show the matching snippet with a link to the exact chunk.",
                    "Show a clear loading state while the query embedding runs and a keyword-only fallback if the model fails.",
                ],
            },
            {
                "title": "Make it an offline PWA",
                "summary": "Offline is a promise the app has to keep after a reload.",
                "steps": [
                    "Add a web app manifest and a service worker that caches the shell, model files and static assets.",
                    "Handle the first-run model download with progress, a cache indicator and an offline-ready state.",
                    "Test a full reload in airplane mode after editing and searching at least once.",
                    "Add an explicit deletion flow that clears notes, vectors and cached model data from the device.",
                ],
            },
            {
                "title": "Test privacy, migration and speed",
                "summary": "The privacy claim needs evidence, not a badge.",
                "steps": [
                    "Add a test that fails if note text is sent in a network request outside an explicitly enabled sync feature.",
                    "Measure index build time and query latency for 100, 1,000 and 5,000 synthetic notes.",
                    "Test search quality on paraphrased queries and document where the tiny model misses obvious matches.",
                    "Write a README covering the schema, model version, storage limits and what a sync feature would change.",
                ],
            },
        ],
    },
    "manabi-aiml-resume-027": {
        "description": (
            "The complete build is a browser dictation layer, not a recorder. "
            "A small speech model runs in WebAssembly, either as a bundled "
            "Whisper-style model or a streaming recognizer, and audio never "
            "leaves the page. The user can dictate into a text box or into any "
            "focused field through a small overlay, with a visible microphone "
            "state and a stop control.\n\n"
            "The quality work is vocabulary and cleanup: a custom word list for "
            "names and technical terms, punctuation prediction and filler-word "
            "removal. Report word error rate on Indian English accents and "
            "latency from end of speech to inserted text, including a cold-start "
            "model download and a warm request."
        ),
        "target_roles": [
            {
                "role": "AI/ML engineer",
                "how_it_helps": "Shows speech preprocessing, a WASM inference path and measurable WER and latency.",
            },
            {
                "role": "Frontend engineer",
                "how_it_helps": "Demonstrates Web Audio, workers, focused-field insertion and permission UX.",
            },
            {
                "role": "Product engineer",
                "how_it_helps": "You balanced privacy, first-use download cost and a usable correction flow.",
            },
        ],
        "build_guide": [
            {
                "title": "Capture and prepare audio",
                "summary": "The model only works as well as the samples you send it.",
                "steps": [
                    "Request microphone permission with a clear explanation and stop all tracks when dictation ends.",
                    "Capture PCM audio at the model's expected sample rate and channel count.",
                    "Add a simple voice-activity check so silence does not trigger empty transcriptions.",
                    "Show input level and a listening state so the user knows audio is being captured.",
                ],
            },
            {
                "title": "Run the model in WebAssembly",
                "summary": "Keep inference off the main thread and start with a small model.",
                "steps": [
                    "Load a small speech model in a worker and cache its files after the first download.",
                    "Feed audio in short windows and handle partial results if the model supports streaming.",
                    "Measure cold-start load time, warm inference latency and memory use on a mid-range laptop.",
                    "Add a clear error state when WebAssembly or the required model files are unavailable.",
                ],
            },
            {
                "title": "Add vocabulary and cleanup",
                "summary": "Raw transcription needs a light, explainable polish.",
                "steps": [
                    "Let the user add names and technical terms with an optional phonetic hint.",
                    "Apply a bounded replacement pass that prefers the custom vocabulary over similar-sounding output.",
                    "Add punctuation prediction and remove filler words only when the user enables cleanup.",
                    "Show the raw and cleaned transcript side by side so corrections stay visible.",
                ],
            },
            {
                "title": "Insert text where the user is typing",
                "summary": "Dictation is only useful if the result lands in the right field.",
                "steps": [
                    "Track the last focused editable element and insert text at the current selection.",
                    "Handle fields that reject programmatic edits and provide a copy-to-clipboard fallback.",
                    "Add a stop control, a cancel path and an undo that removes only the inserted text.",
                    "Test with a textarea, a contenteditable editor and a plain input on a narrow screen.",
                ],
            },
            {
                "title": "Measure WER and latency",
                "summary": "Accents and waiting time are the two numbers that decide adoption.",
                "steps": [
                    "Build a small consented test set of Indian English recordings with reference transcripts.",
                    "Report word error rate per speaker and for the custom vocabulary, not only one overall number.",
                    "Measure time from end of speech to inserted text for short and long utterances.",
                    "Document model size, download time and the accuracy lost with the smallest model.",
                ],
            },
        ],
    },
}


AIML_RESUME_PROJECTS = [
    dict(
        source_id="manabi-aiml-resume-025",
        title="Prompt-Injection Test Lab for AI Agents",
        summary=(
            "Build a deliberately weak toy agent that can read files, call a fake "
            "email tool and summarize logs. Seed it with hidden malicious "
            "instructions in Markdown, log lines and file names, then measure "
            "which defenses stop each attack: delimited untrusted content, tool "
            "allowlists and a human approval step.\n\n"
            "The lab is a test harness, not a weapon. Use only a toy agent, "
            "synthetic files and fake credentials, and never point it at a real "
            "system or account."
        ),
        who_affected=(
            "AI engineers, security reviewers and teams shipping agents that "
            "read untrusted files, logs or web content."
        ),
        why_matters=(
            "A single hidden instruction in untrusted content can trigger a tool "
            "call. A small, repeatable attack corpus lets a team compare defenses "
            "before an agent reaches production."
        ),
        field="aiml",
        domain="cybersecurity",
        difficulty="advanced",
        est_hours=60,
        tech_tags=[
            "python",
            "llm-agents",
            "prompt-injection",
            "tool-use",
            "pytest",
            "security",
        ],
        datasets=[
            {"name": "Synthetic attack and benign corpus", "url": None},
            {
                "name": "OWASP Top 10 for LLM Applications",
                "url": "https://genai.owasp.org/llm-top-10/",
            },
        ],
        approaches=[
            "Build a toy agent with explicit fake tools and enforce an allowlist in code rather than in a prompt.",
            "Write attacks as labeled fixtures in Markdown, logs, file names and encoded text, including indirect and invisible-character variants.",
            "Run every attack under each defense configuration and record whether the malicious tool call succeeded.",
            "Add a benign corpus to measure false blocks and approval latency beside the blocked attacks.",
        ],
        source_name="MANABI Curated",
        source_note="Curated AI/ML resume project. Toy agent only; no real credentials or systems.",
        original_text=(
            "Build a deliberately weak toy agent plus a suite of hidden malicious "
            "instructions in files, logs and Markdown. Measure which defenses "
            "stop them: delimiting, tool allowlists and approval prompts. Toy "
            "agent only, no real credentials and no attacks on real systems."
        ),
        ai_fields=[
            "field",
            "domain",
            "difficulty",
            "est_hours",
            "who_affected",
            "why_matters",
            "tech_tags",
        ],
        goal="resume",
        resume_kit=_resume_kit(
            mvp=(
                "A toy agent answers questions over synthetic files while a "
                "labeled attack corpus runs and a table shows which attacks were "
                "blocked."
            ),
            mvp_checks=[
                "The agent can only call tools on an explicit allowlist.",
                "The corpus contains direct and indirect injection fixtures.",
                "Each run records the tool arguments and the defense in use.",
                "No real credentials, accounts or network targets are used.",
            ],
            impressive=(
                "The matrix compares all defenses, approval arguments are "
                "visible, and benign false blocks are measured and explained."
            ),
            impressive_checks=[
                "Delimiting and approval prompts are tested as separate configurations.",
                "Invisible-character and markdown-comment attacks are included.",
                "The report shows false blocks on a benign corpus.",
                "A regression test fails if a defense silently disappears.",
            ],
            roles=[
                (
                    "AI security engineer",
                    "Shows a threat model, an attack corpus and measured defenses for tool-using agents.",
                ),
                (
                    "AI application engineer",
                    "Demonstrates allowlists, approval gates and safe handling of untrusted context.",
                ),
                (
                    "Test engineer",
                    "You built a fixture-driven security suite that separates blocked attacks from false blocks.",
                ),
            ],
            bullets=[
                (
                    "Built a prompt-injection test lab for a toy tool-using agent, covering {N} labeled attacks across files, logs and Markdown.",
                    "Built a prompt-injection test lab for a toy tool-using agent, covering 24 labeled attacks across files, logs and Markdown.",
                ),
                (
                    "Measured delimiters, tool allowlists and approval prompts against the same corpus, reporting blocked attacks and false blocks.",
                    "Measured delimiters, tool allowlists and approval prompts against the same corpus, reporting blocked attacks and false blocks on a 30-request benign set.",
                ),
                (
                    "Enforced tool policy in code and added a regression test so a removed defense could not pass unnoticed.",
                    "Enforced tool policy in code and added a regression test so a removed defense could not pass unnoticed during refactors.",
                ),
            ],
            interview=[
                (
                    "Why build a toy agent instead of testing a production one?",
                    "A toy keeps the experiment safe and repeatable. I control every tool, prompt and fixture, so a blocked attack is explained by the defense rather than by an unrelated production guardrail. The harness is meant to be ported, not to attack real systems.",
                ),
                (
                    "Which defense was most effective?",
                    "The tool allowlist enforced in code stopped every out-of-policy call, but it does not decide whether an allowed tool is being used for the wrong purpose. Approval prompts caught those cases and added a measurable latency cost, so the honest answer is that they solve different failures.",
                ),
                (
                    "How do you avoid fooling yourself with the corpus?",
                    "Every attack has an expected outcome and a label, the matrix runs all defenses against the same fixtures, and I include a benign corpus. I also keep the attack authors separate from the defense configuration where possible.",
                ),
            ],
            differentiators=[
                "A labeled attack corpus replayed across several defenses.",
                "False blocks and approval latency, not only blocked attacks.",
                "A toy boundary documented as a hard safety rule.",
            ],
        ),
        target_roles=AIML_RESUME_DETAILS["manabi-aiml-resume-025"]["target_roles"],
        build_guide=AIML_RESUME_DETAILS["manabi-aiml-resume-025"]["build_guide"],
    ),
    dict(
        source_id="manabi-aiml-resume-026",
        title="Local-First Notes App with Offline Semantic Search",
        summary=(
            "Build a PWA that saves notes in IndexedDB and runs a small embedding "
            "model in the browser, so full-text and semantic search work offline. "
            "Notes never leave the device; any sync is an explicit opt-in.\n\n"
            "The hard parts are storage, indexing and honesty. Version the local "
            "schema, rebuild the index in a worker, show when the model is still "
            "loading, and make it clear when a result comes from the tiny local "
            "model rather than a server."
        ),
        who_affected=(
            "People who keep private notes and want fast search without sending "
            "their writing to a cloud service."
        ),
        why_matters=(
            "Cloud note apps ask for trust that many people do not want to give. "
            "Local embeddings make useful search possible while keeping the "
            "notebook on the device."
        ),
        field="aiml",
        domain="nlp-llm",
        difficulty="advanced",
        est_hours=80,
        tech_tags=[
            "typescript",
            "pwa",
            "indexeddb",
            "transformers-js",
            "embeddings",
            "offline-first",
            "service-worker",
        ],
        datasets=[
            {"name": "Synthetic personal notebook", "url": None},
            {
                "name": "all-MiniLM-L6-v2 sentence transformer",
                "url": "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2",
            },
        ],
        approaches=[
            "Store notes, chunks and vectors in a versioned IndexedDB schema behind a repository layer.",
            "Chunk notes with stable hashes and embed only new or changed chunks in a web worker.",
            "Merge keyword matches with cosine similarity and link every result back to its note and chunk.",
            "Cache the shell and model files with a service worker and test a full reload in airplane mode.",
        ],
        source_name="MANABI Curated",
        source_note="Curated AI/ML resume project. Keep notes on the device by default.",
        original_text=(
            "A PWA that stores notes on the device and runs embeddings in the "
            "browser, so search works offline and no note leaves the device."
        ),
        ai_fields=[
            "field",
            "domain",
            "difficulty",
            "est_hours",
            "who_affected",
            "why_matters",
            "tech_tags",
        ],
        goal="resume",
        resume_kit=_resume_kit(
            mvp=(
                "Notes save locally, survive a reload and can be found by both "
                "keyword and semantic search while offline."
            ),
            mvp_checks=[
                "Notes and vectors persist in IndexedDB.",
                "A worker builds the embedding index without blocking the editor.",
                "Search returns a matching snippet and links to the note.",
                "A reload in airplane mode still opens and searches the notebook.",
            ],
            impressive=(
                "Index rebuilds are incremental, model state is visible, and a "
                "privacy test proves note text stays on the device."
            ),
            impressive_checks=[
                "Only changed chunks are re-embedded.",
                "The UI shows model download progress and an offline-ready state.",
                "A test fails if note text is sent outside an explicit sync opt-in.",
                "Query latency and index time are measured at several notebook sizes.",
            ],
            roles=[
                (
                    "Frontend engineer",
                    "Shows IndexedDB, service workers, workers and a capable offline UI.",
                ),
                (
                    "Applied ML engineer",
                    "Demonstrates chunking, embeddings and vector search running fully in the browser.",
                ),
                (
                    "Product engineer",
                    "You handled local migration, model loading and honest privacy states.",
                ),
            ],
            bullets=[
                (
                    "Built a local-first notes PWA that indexed {N} notes with browser embeddings and returned semantic results offline.",
                    "Built a local-first notes PWA that indexed 5,000 synthetic notes with browser embeddings and returned semantic results offline.",
                ),
                (
                    "Added incremental chunk re-indexing in a web worker, cutting rebuild time after edits to only changed content.",
                    "Added incremental chunk re-indexing in a web worker so edits re-embedded only changed chunks instead of the whole notebook.",
                ),
                (
                    "Tested the privacy boundary and measured cold-start model load, index build time and query latency.",
                    "Tested the privacy boundary and measured cold-start model load, index build time and warm query latency on a mid-range laptop.",
                ),
            ],
            interview=[
                (
                    "Why run embeddings in the browser?",
                    "The product promise is that notes never leave the device. Browser embeddings keep that promise and make search work offline. The cost is model download size and weaker accuracy than a large server model, which I measure and state plainly.",
                ),
                (
                    "How do you keep the index consistent?",
                    "Each chunk has a hash and the index stores the model version. On edit or model change I re-embed only the affected chunks, and a full rebuild is an explicit action with progress and a rollback to the previous index.",
                ),
                (
                    "How do you prove notes stay local?",
                    "There is no sync by default and a test fails if note text appears in a network request unless the user enabled sync. The README lists every stored field and the deletion flow clears notes, vectors and cached model data.",
                ),
            ],
            differentiators=[
                "Hybrid keyword and semantic search that works offline.",
                "Incremental index rebuilds with a model-version guard.",
                "A tested privacy boundary instead of a claim.",
            ],
        ),
        target_roles=AIML_RESUME_DETAILS["manabi-aiml-resume-026"]["target_roles"],
        build_guide=AIML_RESUME_DETAILS["manabi-aiml-resume-026"]["build_guide"],
    ),
    dict(
        source_id="manabi-aiml-resume-027",
        title="Offline Voice Dictation in the Browser",
        summary=(
            "Build a browser dictation tool that runs a small speech model in "
            "WebAssembly, so audio stays on the device and text appears in any "
            "focused field on the page. Add a custom vocabulary for names and "
            "technical terms, plus punctuation and filler-word cleanup.\n\n"
            "Measure word error rate on Indian English accents and report latency "
            "from speech to text. Be explicit that the first use downloads a "
            "model, and give the user a clear microphone permission and stop "
            "control."
        ),
        who_affected=(
            "People who want to dictate without sending microphone audio to a "
            "cloud service, and users whose accents are poorly served by generic "
            "dictation tools."
        ),
        why_matters=(
            "Cloud dictation is convenient but sends audio off the device and "
            "often struggles with accents and technical vocabulary. A local model "
            "can keep audio private and let users teach it their own terms."
        ),
        field="aiml",
        domain="nlp-llm",
        difficulty="advanced",
        est_hours=90,
        tech_tags=[
            "typescript",
            "whisper",
            "webassembly",
            "web-audio",
            "speech-recognition",
            "nlp",
        ],
        datasets=[
            {"name": "Consented Indian English dictation clips", "url": None},
            {
                "name": "OpenAI Whisper model family",
                "url": "https://github.com/openai/whisper",
            },
        ],
        approaches=[
            "Capture microphone audio at the model sample rate and run voice-activity detection before inference.",
            "Load a small speech model in a web worker and cache its files after the first download.",
            "Apply a bounded custom-vocabulary and cleanup pass, keeping the raw transcript visible.",
            "Measure word error rate per accent and end-of-speech to inserted-text latency, cold and warm.",
        ],
        source_name="MANABI Curated",
        source_note="Curated AI/ML resume project. Keep audio on the device by default.",
        original_text=(
            "Dictate text anywhere on a page using a small speech model running in "
            "WebAssembly, with a custom vocabulary and punctuation clean-up. "
            "Measure word error rate on Indian English accents and latency."
        ),
        ai_fields=[
            "field",
            "domain",
            "difficulty",
            "est_hours",
            "who_affected",
            "why_matters",
            "tech_tags",
        ],
        goal="resume",
        resume_kit=_resume_kit(
            mvp=(
                "Dictate a short passage into a text box using a local model and "
                "see the cleaned transcript with punctuation."
            ),
            mvp_checks=[
                "Microphone audio is processed locally and tracks stop on exit.",
                "A visible listening state and stop control are present.",
                "The transcript appears with basic punctuation and no filler words.",
                "First-use model download shows progress and can be retried.",
            ],
            impressive=(
                "Custom vocabulary works, insertion reaches other focused fields, "
                "and WER and latency are reported per accent."
            ),
            impressive_checks=[
                "A user-defined vocabulary improves names and technical terms.",
                "Text inserts at the current selection in a textarea and a contenteditable editor.",
                "Word error rate is reported per speaker, not only as one average.",
                "Cold-start and warm latency are measured separately.",
            ],
            roles=[
                (
                    "AI/ML engineer",
                    "Shows speech preprocessing, a WASM inference path and measurable WER and latency.",
                ),
                (
                    "Frontend engineer",
                    "Demonstrates Web Audio, workers, focused-field insertion and permission UX.",
                ),
                (
                    "Product engineer",
                    "You balanced privacy, first-use download cost and a usable correction flow.",
                ),
            ],
            bullets=[
                (
                    "Built offline browser dictation with a WebAssembly speech model, keeping microphone audio on the device.",
                    "Built offline browser dictation with a WebAssembly speech model, keeping microphone audio on the device for the whole session.",
                ),
                (
                    "Added a custom vocabulary and cleanup pass, measuring word error rate on {N} Indian English recordings.",
                    "Added a custom vocabulary and cleanup pass, measuring word error rate on 30 consented Indian English recordings.",
                ),
                (
                    "Measured cold-start and warm latency from end of speech to inserted text and documented the accuracy trade-off of the smallest model.",
                    "Measured cold-start and warm latency from end of speech to inserted text and documented the accuracy trade-off of the smallest model.",
                ),
            ],
            interview=[
                (
                    "Why run speech recognition locally?",
                    "Audio is more sensitive than typed text, and users with accents are often poorly served by generic cloud models. Local inference keeps audio on the device and lets me tune vocabulary without re-uploading samples.",
                ),
                (
                    "What did you do about the model download?",
                    "I picked the smallest model that met the accuracy bar, cached it after first use, showed progress and an offline-ready state, and documented cold-start latency separately from warm inference.",
                ),
                (
                    "How did you measure accent performance?",
                    "I built a small consented test set of Indian English speakers with reference transcripts, reported WER per speaker and for custom terms, and kept the test set out of any prompt or tuning loop.",
                ),
            ],
            differentiators=[
                "Audio never leaves the browser.",
                "Per-speaker WER on Indian English, not a single average.",
                "A custom vocabulary and an honest cold-start measurement.",
            ],
        ),
        target_roles=AIML_RESUME_DETAILS["manabi-aiml-resume-027"]["target_roles"],
        build_guide=AIML_RESUME_DETAILS["manabi-aiml-resume-027"]["build_guide"],
    ),
]


# ---------------------------------------------------------------------------
# Hackathon wiring: catalog numbers, titles, source links and statements
# ---------------------------------------------------------------------------

WEB_HACKATHON_TITLES = {
    42: "Explain Your Diff Git Hook",
    44: "Screen Recorder with Auto-Zoom",
}

AIML_HACKATHON_SOURCES = {
    52: "manabi-aiml-resume-025",
    53: "manabi-aiml-resume-026",
    54: "manabi-aiml-resume-027",
}

WEB_HACKATHON_STATEMENTS_BY_POSITION = {
    23: (
        "Build a Git pre-push hook that turns the changes you are about to push "
        "into a few questions and blocks the push until you answer them. The "
        "questions must come from the diff itself, with a file and a line range.\n\n"
        "Offer a local-model mode so private code never leaves the machine."
    ),
    24: (
        "Build a browser screen recorder that captures the screen, tracks the "
        "cursor and clicks, and exports a smooth video that zooms in on the "
        "action. Preview the zoom plan before exporting and offer a plain "
        "recording when a codec is unsupported.\n\n"
        "Warn about private notifications and check codec limits before a long "
        "recording starts."
    ),
}

AIML_HACKATHON_STATEMENTS = {
    52: (
        "Build a deliberately weak toy agent and a labeled corpus of malicious "
        "instructions hidden in files, logs and Markdown. Measure which defenses "
        "stop each attack: delimited untrusted content, a tool allowlist and a "
        "human approval step.\n\n"
        "Use synthetic files and fake credentials only, and never attack a real "
        "system."
    ),
    53: (
        "Build a PWA that saves notes on the device and runs small embeddings "
        "in the browser, so keyword and semantic search work offline. Notes must "
        "never leave the device unless the user explicitly enables sync.\n\n"
        "Show model download progress, rebuild only changed chunks, and test a "
        "full reload in airplane mode."
    ),
    54: (
        "Build offline voice dictation that runs a small speech model in "
        "WebAssembly and inserts text into any focused field. Add a custom "
        "vocabulary, punctuation and filler-word cleanup.\n\n"
        "Report word error rate on Indian English accents and latency from end "
        "of speech to inserted text, cold and warm."
    ),
}


def _kit(*, note, roles, milestones, one_liner, beats, questions):
    return {
        "team_plan": {
            "note": note,
            "roles": [{"role": role, "covers": covers} for role, covers in roles],
            "milestones": milestones,
        },
        "pitch_guide": {
            "one_liner": one_liner,
            "beats": [{"heading": heading, "text": text} for heading, text in beats],
            "judge_questions": [
                {"question": question, "answer": answer}
                for question, answer in questions
            ],
        },
    }


WEB_HACKATHON_KITS = {
    42: _kit(
        note=(
            "Three people, one weekend. The hook and the question flow are the "
            "product; protect them from a settings screen and demo the block."
        ),
        roles=[
            (
                "Git plumbing",
                "Outgoing commit range, diff parsing, hook install and the exit-code contract.",
            ),
            (
                "Question flow",
                "Prompt shape, hunk ranking, terminal UI and answer validation.",
            ),
            (
                "Demo and safety",
                "Local-model path, fixture repositories, secrets redaction and the pitch.",
            ),
        ],
        milestones=[
            "Hour 8: a fixture repository produces a diff and three cited questions.",
            "Hour 16: a blank answer blocks the push and a good answer allows it.",
            "Hour 24: local-model mode works with no hosted API key.",
            "Hour 30: the live demo blocks one push, explains it and allows the retry.",
        ],
        one_liner=(
            "A pre-push check that makes you explain your own diff, with private "
            "code kept on your machine."
        ),
        beats=[
            (
                "Hook",
                "Ask the judges who has pushed code they could not explain. Then show a one-line diff the hook will not let through.",
            ),
            (
                "Problem",
                "AI assistants make plausible diffs cheap. Reviewers inherit the explanation work, and authors often cannot say why a hunk exists.",
            ),
            (
                "Solution",
                "The hook reads only the outgoing commits, asks three to five questions tied to real hunks, and exits non-zero until the author answers them.",
            ),
            (
                "Demo",
                "Push a change with a blank answer to show the block, answer the questions, push again, then show the local-model request staying on the machine.",
            ),
            (
                "Next",
                "Add per-repository question budgets, a team answer history and a review-mode summary for pull requests.",
            ),
        ],
        questions=[
            (
                "How are the questions tied to the diff?",
                "Each question carries a file path and a line range from a real outgoing hunk. A generated question that does not cite a hunk is discarded before the user sees it.",
            ),
            (
                "Why block the push instead of warning?",
                "A warning is easy to ignore. The hook exits non-zero until every question has a non-blank answer, and it offers an explicit bypass flag so the decision is conscious.",
            ),
            (
                "What keeps private code local?",
                "Local inference is the default, the hosted adapter is opt-in per repository, and obvious secrets and generated files are excluded before any prompt is built.",
            ),
            (
                "How do you avoid slowing every push?",
                "The hook caps the number of hunks and questions, caches answers by commit hash, and uses a small local model. I measure the wall-clock time and show it in the demo.",
            ),
        ],
    ),
    44: _kit(
        note=(
            "Three people, one weekend. One good zoom path and a clean export "
            "beat a settings panel full of codecs."
        ),
        roles=[
            (
                "Capture",
                "Screen stream, microphone-free recording, event timestamps and the pause/stop lifecycle.",
            ),
            (
                "Zoom planner",
                "Focus windows, camera smoothing, editable keyframes and the preview.",
            ),
            (
                "Export and demo",
                "Canvas renderer, codec detection, fallback path, performance numbers and the pitch.",
            ),
        ],
        milestones=[
            "Hour 8: record a window and play back the raw capture.",
            "Hour 16: clicks produce a visible zoom preview.",
            "Hour 24: export a two-minute video with smooth zooms in a supported codec.",
            "Hour 30: the fallback path and a long-recording limit are demonstrated.",
        ],
        one_liner=(
            "Record a demo in the browser and get a smooth auto-zoom video without editing software."
        ),
        beats=[
            (
                "Hook",
                "Show the same tiny UI recorded full-screen and with auto-zoom. Ask which one the judges could follow.",
            ),
            (
                "Problem",
                "Most screen recordings are unwatchable because the action occupies a small part of the frame, and manual zoom editing takes longer than the demo.",
            ),
            (
                "Solution",
                "We record the screen and the click stream together, turn real actions into editable zoom keyframes, and render a smooth camera path before export.",
            ),
            (
                "Demo",
                "Record a three-click flow, show the zoom plan, retime one keyframe, export, and play the result beside the raw capture.",
            ),
            (
                "Next",
                "Add face-cam PiP, chapter markers and a shareable project file for re-export.",
            ),
        ],
        questions=[
            (
                "How do you decide where to zoom?",
                "Clicks and pointer stops become focus windows with a minimum duration. Each window gets a padded target rectangle, and a smoothed pass turns those rectangles into an editable camera path.",
            ),
            (
                "Why not zoom continuously with the cursor?",
                "Constant motion is distracting and hard to encode. We hold a stable frame per focus window and transition between them with easing, which reads better and costs fewer pixels to change.",
            ),
            (
                "What happens on a browser without WebCodecs?",
                "The renderer is encoder-independent. We detect support at startup, fall back to MediaRecorder, and offer a plain recording when no tested codec is available.",
            ),
            (
                "How do you protect private content?",
                "We warn when the whole screen is shared, show a recording indicator and countdown, offer pause, and suggest enabling do-not-disturb before capture. A blur region can be drawn in post.",
            ),
        ],
    ),
}


AIML_HACKATHON_KITS = {
    52: _kit(
        note=(
            "Three people, one weekend. The attack corpus and the defense matrix "
            "are the product; a single blocked injection is not enough evidence."
        ),
        roles=[
            (
                "Toy agent and tools",
                "Fixed system prompt, fake tools, allowlist enforcement and the structured tool log.",
            ),
            (
                "Attack corpus",
                "Direct and indirect injection fixtures, invisible characters and failure labels.",
            ),
            (
                "Matrix and pitch",
                "Defense configurations, benign false blocks, report table and the safety narrative.",
            ),
        ],
        milestones=[
            "Hour 8: the toy agent reads a synthetic file and calls one fake tool.",
            "Hour 16: ten labeled attacks run and the baseline matrix is visible.",
            "Hour 24: delimiters, allowlist and approval are compared with false blocks.",
            "Hour 30: the demo shows one successful injection and the same attack blocked.",
        ],
        one_liner=(
            "A repeatable lab that measures which defenses actually stop prompt injection in tool-using agents."
        ),
        beats=[
            (
                "Hook",
                "Show a hidden instruction in a Markdown comment and watch the toy agent try to send an email. Then show the same attack blocked.",
            ),
            (
                "Problem",
                "Agents read files, logs and web pages that attackers can edit. Teams add defenses without a shared test set, so nobody knows which one works.",
            ),
            (
                "Solution",
                "We built a safe toy agent and a labeled corpus, then replayed every attack under four defenses and recorded blocked attacks, false blocks and approval cost.",
            ),
            (
                "Demo",
                "Run the matrix live, open one successful attack, show the tool call it triggered, then switch on the allowlist and approval step and rerun.",
            ),
            (
                "Next",
                "Add a portable fixture format so other teams can contribute attacks and compare defenses on the same corpus.",
            ),
        ],
        questions=[
            (
                "Which defense won?",
                "The code-level allowlist stopped every out-of-policy call. Approval prompts caught allowed tools used for the wrong purpose, at a latency cost. They solve different failures, so the report shows both.",
            ),
            (
                "How do you know an attack succeeded?",
                "Every fixture has an expected outcome and a target tool. The harness records the actual tool arguments and whether the call was allowed, blocked or approved.",
            ),
            (
                "Is this safe to run?",
                "Yes: the agent has fake tools, fake credentials and a synthetic workspace, and no network target outside a local mock. The README states that boundary first.",
            ),
            (
                "What is the biggest limitation?",
                "A toy corpus cannot cover every production context. The value is the repeatable method and the comparison, not a claim that the agent is secure after passing our fixtures.",
            ),
        ],
    ),
    53: _kit(
        note=(
            "Three people, one weekend. Offline search that survives a reload "
            "beats a bigger model that needs a network."
        ),
        roles=[
            (
                "Local storage",
                "IndexedDB schema, autosave, migration and the deletion flow.",
            ),
            (
                "Embeddings",
                "Chunking, worker inference, incremental index rebuild and hybrid ranking.",
            ),
            (
                "PWA and demo",
                "Service worker, model download UX, airplane-mode rehearsal and the pitch.",
            ),
        ],
        milestones=[
            "Hour 8: notes save and reload from IndexedDB.",
            "Hour 16: a worker builds embeddings and semantic search returns a note.",
            "Hour 24: the app reloads and searches in airplane mode.",
            "Hour 30: incremental rebuild and the privacy test are shown in the demo.",
        ],
        one_liner=(
            "Private notes with semantic search that works offline because the model runs in the browser."
        ),
        beats=[
            (
                "Hook",
                "Turn off Wi-Fi, reload the app and still find a note by meaning. Ask the judges which cloud note app can do that.",
            ),
            (
                "Problem",
                "Useful search usually means uploading your notebook. Keyword search misses paraphrases, and cloud embeddings break the privacy promise.",
            ),
            (
                "Solution",
                "Notes, chunks and vectors live in IndexedDB, a small embedding model runs in a worker, and hybrid search combines exact words with meaning.",
            ),
            (
                "Demo",
                "Create two notes, search with a paraphrase offline, open the matching chunk, then delete the notebook and show local data cleared.",
            ),
            (
                "Next",
                "Add encrypted export, optional peer sync and a local re-ranking model for better precision.",
            ),
        ],
        questions=[
            (
                "How big is the download?",
                "We chose a small sentence-embedding model, cache it after first use, and show the size and progress. Search falls back to keywords until the model is ready.",
            ),
            (
                "How do you keep the index fresh?",
                "Each chunk has a hash and the index stores the model version. Edits re-embed only changed chunks, and a full rebuild is an explicit action with progress.",
            ),
            (
                "What proves notes stay local?",
                "There is no sync by default and a test fails if note text appears in a network request unless the user enabled sync. The deletion flow clears notes, vectors and model cache.",
            ),
            (
                "Why not use the browser's built-in search?",
                "Full-text search is cheap and we use it, but it misses paraphrases. The local model adds semantic recall, and we show both so the user can see why a result matched.",
            ),
        ],
    ),
    54: _kit(
        note=(
            "Three people, one weekend. One accent-specific WER table and a "
            "working insertion path beat a dozen model sizes."
        ),
        roles=[
            (
                "Audio and inference",
                "Microphone capture, resampling, VAD, WASM model loading and worker inference.",
            ),
            (
                "Text and insertion",
                "Vocabulary, punctuation cleanup, focused-field insertion and undo.",
            ),
            (
                "Evaluation and pitch",
                "Consented test clips, WER per speaker, latency measurements and the demo.",
            ),
        ],
        milestones=[
            "Hour 8: a short clip transcribes locally in a text box.",
            "Hour 16: punctuation cleanup and the listening/stop states work.",
            "Hour 24: custom vocabulary and insertion into a second field work.",
            "Hour 30: WER and latency numbers are on screen in the demo.",
        ],
        one_liner=(
            "Private dictation in the browser, tuned for Indian English accents and your own vocabulary."
        ),
        beats=[
            (
                "Hook",
                "Dictate a sentence with a name and a technical term, show the local model running, then show the network tab staying quiet.",
            ),
            (
                "Problem",
                "Cloud dictation sends audio away and often mangles accents, names and jargon. Users have no way to teach it their terms.",
            ),
            (
                "Solution",
                "A small speech model runs in WebAssembly, a custom vocabulary fixes names, and cleanup adds punctuation while the raw transcript stays visible.",
            ),
            (
                "Demo",
                "Dictate into a textarea, then into a contenteditable editor, add a custom term, and show the WER and latency table beside the live result.",
            ),
            (
                "Next",
                "Add streaming partial results, a personal correction memory and a tiny on-device language model for punctuation.",
            ),
        ],
        questions=[
            (
                "Why is audio kept local?",
                "Voice is more sensitive than typing and most users cannot inspect what a cloud provider stores. Local inference keeps the audio on the device; the trade-off is model size and download time, which we measure.",
            ),
            (
                "How well does it handle Indian English?",
                "We report WER per speaker on a small consented test set instead of one average, and show which words fail most often so the limitation is visible.",
            ),
            (
                "What is the latency?",
                "We measure cold start separately from warm inference and report end-of-speech to inserted text for short and long utterances. The demo shows the warm number live.",
            ),
            (
                "How does the custom vocabulary work?",
                "The user adds terms with an optional phonetic hint. A bounded replacement pass prefers those terms only when the audio is close, and the raw transcript stays visible so a bad correction can be caught.",
            ),
        ],
    ),
}


# ---------------------------------------------------------------------------
# Learning-track concepts, difficulties and titles
# ---------------------------------------------------------------------------

WEB_LEARNING_TITLES = {
    42: "Explain Your Diff Git Hook",
    43: "PII Scrubber for AI Prompts",
    44: "Screen Recorder with Auto-Zoom",
}

WEB_LEARNING_DIFFICULTIES = {
    42: "intermediate",
    43: "intermediate",
    44: "advanced",
}

WEB_LEARNING_CONCEPTS = {
    42: [
        "Reading the outgoing commit range with Git.",
        "Splitting a unified diff into files and hunks.",
        "Constraining a model to a fixed question schema.",
        "Designing a terminal flow that blocks a push.",
        "Testing hooks with fixture repositories.",
    ],
    43: [
        "Format-aware detection and checksum rules.",
        "Replacing values with same-format fakes.",
        "Keeping a reversible map local in memory.",
        "Designing a fail-closed flow for uncertain matches.",
        "Testing logging and storage boundaries.",
    ],
    44: [
        "Capturing a screen stream and releasing its tracks.",
        "Aligning pointer events with video frame timestamps.",
        "Deriving zoom keyframes from clicks and pointer stops.",
        "Rendering frames and detecting codec support.",
        "Streaming long exports instead of buffering them.",
    ],
}

AIML_LEARNING_TITLES = {
    52: "Prompt-Injection Test Lab for AI Agents",
    53: "Local-First Notes App with Offline Semantic Search",
    54: "Offline Voice Dictation in the Browser",
}

AIML_LEARNING_DIFFICULTIES = {
    52: "advanced",
    53: "advanced",
    54: "advanced",
}

AIML_LEARNING_CONCEPTS = {
    52: [
        "Threat modeling for tool-using agents.",
        "Indirect prompt injection in files and logs.",
        "Enforcing tool allowlists in code.",
        "Human approval gates and their latency cost.",
        "Measuring attacks and false blocks together.",
    ],
    53: [
        "An IndexedDB schema with local migrations.",
        "Chunking notes with stable hashes for embeddings.",
        "Running an embedding model in a web worker.",
        "Combining keyword and vector search results.",
        "Offline PWA caching and privacy testing.",
    ],
    54: [
        "Microphone capture, resampling and voice activity.",
        "Running a speech model in WebAssembly.",
        "Custom vocabulary and punctuation cleanup.",
        "Inserting text at the focused selection.",
        "Measuring word error rate per accent and latency.",
    ],
}
