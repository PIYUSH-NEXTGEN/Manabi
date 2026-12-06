"""Seed the web development resume projects."""

from app.seed.curated_agent_projects import WEB_RESUME_PROJECTS
from app.seed.runner import seed_problems
from app.seed.webdev_plain import apply_plain_language
from app.seed.webdev_resume_details import DETAILS as RESUME_DETAILS


ALL_PROBLEMS = [
    dict(
        source_id="manabi-web-resume-001",
        title="Offline-First Field Data Collection PWA with Conflict-Free Sync",
        summary=(
            "Build an offline-first field data collection PWA that saves forms, "
            "photos and GPS points in IndexedDB, syncs queued changes without "
            "duplicates, and resolves concurrent edits field by field.\n\n"
            "Field teams often work where connectivity is unreliable, and "
            "traditional web apps can lose submissions, interrupt uploads or "
            "overwrite changes when several people edit the same record.\n\n"
            "The PWA caches its shell, stores forms, drafts, photos and GPS "
            "points in IndexedDB, and queues every change in an outbox that syncs "
            "when connectivity returns, even after a reload. The hard part is "
            "concurrent editing: each record carries a server version and change "
            "log, stale updates return a conflict instead of overwriting, and a "
            "merge screen compares original, local and server values field by "
            "field."
        ),
        who_affected=(
            "Field survey teams, NGOs, research organizations and inspection "
            "crews collecting data where connectivity is unreliable."
        ),
        why_matters=(
            "Lost forms and silent overwrites waste field time and destroy trust "
            "in the collected data."
        ),
        field="web-dev",
        domain="social-impact",
        difficulty="advanced",
        est_hours=140,
        tech_tags=[
            "typescript",
            "react",
            "pwa",
            "service-worker",
            "indexeddb",
            "dexie",
            "offline-first",
            "sync-engine",
            "postgresql",
            "s3",
            "idempotency",
            "optimistic-concurrency",
            "vitest",
            "playwright",
            "pytest",
            "web-app-manifest",
        ],
        datasets=[{"name": "Sample field survey forms", "url": None}],
        approaches=[
            "Cache the app shell and essential assets with a service worker, and store records, drafts, photo blobs and GPS points in IndexedDB.",
            "Write every change to a local outbox with a client-generated idempotency key, base version and changed fields.",
            "Sync automatically on reconnect, app open and manual retry, with exponential backoff and interrupted operations left in the outbox.",
            "Version each record and keep a change log so the server rejects stale writes with a structured conflict response.",
            "Show original, local and server values in a field-by-field merge screen, then submit the merged record against the latest version.",
            "Upload photos independently with progress and resumable retries, and expose sync health in a worker and admin dashboard.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build an offline-first field data collection PWA with IndexedDB "
            "storage, an idempotent sync outbox, versioned records and a "
            "field-by-field conflict-resolution flow."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "An offline-capable data collection app that preserves submissions and syncs them after reconnecting.",
                    "checks": [
                        "A configurable form supports text, number, date, photo and GPS fields.",
                        "The app shell and essential resources load from the service worker cache.",
                        "Drafts, completed forms, photos and location data persist in IndexedDB.",
                        "Users can create, edit and review records without internet access.",
                        "An outbox holds pending synchronization operations.",
                        "Queued records upload automatically when connectivity returns.",
                        "Idempotency keys prevent duplicate submissions during retries.",
                        "The sync screen shows queued, syncing, completed and failed states.",
                        "Unsynchronized records survive page reloads and application restarts.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "A reliable sync system that handles concurrent edits, partial failures and independent photo uploads.",
                    "checks": [
                        "Multiple field workers can edit shared records independently.",
                        "Every record has server-side version checks and change history.",
                        "Conflicting updates are detected instead of silently overwritten.",
                        "A field-by-field merge interface shows original, local and server values.",
                        "Users can resolve conflicts and submit a merged version.",
                        "Photo uploads are resumable or independently retried.",
                        "Background sync uses exponential backoff with manual retry controls.",
                        "Synchronization history, failed operations and conflict details are visible.",
                        "Form templates can be updated without destroying local drafts.",
                        "An administrator dashboard monitors workers, records and sync health.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "You handled IndexedDB, service workers, local state, offline forms and conflict-resolution interfaces.",
                },
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You designed the sync API, versioned records, idempotency, change history and conflict workflow across client and server.",
                },
                {
                    "role": "Mobile web / PWA engineer",
                    "how_it_helps": "Offline caching, local persistence, background sync, photo uploads and network recovery demonstrate practical PWA engineering.",
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": "Optimistic concurrency control, sync endpoints, transaction handling and data integrity are meaningful backend challenges.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built an offline-first field data collection PWA that synchronized {N} records using IndexedDB, queued operations and idempotent API requests.",
                    "example": "Built an offline-first field data collection PWA that queued 1,200 sample records in IndexedDB and synchronized them without duplicate submissions across unreliable connections.",
                },
                {
                    "bullet": "Implemented version-based conflict detection and field-level merging to prevent concurrent offline edits from silently overwriting data.",
                    "example": "Implemented version-based conflict detection and field-level merging so two offline edits of the same survey could be reconciled without losing either worker's changes.",
                },
                {
                    "bullet": "Developed a synchronization engine with automatic retries, upload status tracking and recovery from interrupted network requests.",
                    "example": "Developed a synchronization engine with exponential backoff, operation-level status tracking and recovery from interrupted photo uploads.",
                },
                {
                    "bullet": "Built an offline data collection workflow supporting configurable forms, image capture and GPS coordinates.",
                    "example": "Built an offline data collection workflow with configurable form templates, image capture and GPS coordinates that still works after a page reload.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why not use last-write-wins conflict resolution?",
                    "answer": "Last-write-wins can silently discard important changes made by another field worker. In field data collection, losing a survey response or inspection update may mean repeating an entire visit. I use record versions to detect concurrent edits and present conflicting fields for manual resolution.",
                },
                {
                    "question": "How do you prevent duplicate submissions when a device reconnects?",
                    "answer": "Every queued operation receives a client-generated idempotency key. The server stores the key alongside the result and returns the existing result when it receives the same operation again. The client retries with the original key instead of creating a new one.",
                },
                {
                    "question": "Why use IndexedDB instead of localStorage?",
                    "answer": "IndexedDB supports structured records, asynchronous operations and larger data such as image blobs. It is better suited for complete form drafts, photographs, GPS points and queued sync operations. localStorage is synchronous and designed for small string values.",
                },
                {
                    "question": "How does conflict resolution work?",
                    "answer": "Each record has a server-managed version. A client submits the version its changes were based on. If that version is outdated, the server returns a conflict with the current version and relevant change history. The client compares both versions and lets the user choose a value for each conflicting field.",
                },
                {
                    "question": "What happens if a photo upload fails but the form submission succeeds?",
                    "answer": "Text records and file uploads have separate synchronization states. The record can sync successfully while its photo remains pending. The app retries the photo upload independently and links it to the record once the upload completes.",
                },
            ],
            "differentiators": [
                "A real airplane-mode and two-profile conflict demo, not an offline banner screenshot.",
                "An explicit sync contract with idempotency, version checks and a field-by-field merge screen.",
                "Independent photo uploads so a failed image does not block the text record.",
                "A sync dashboard and admin view that expose queued, failed and conflicting work.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-002",
        title="Civic Issue Tracker with Duplicate Detection",
        summary=(
            "Build a public issue tracker for local civic problems: potholes, "
            "broken streetlights, garbage collection and similar complaints. "
            "Residents submit a photo and a location. The system groups "
            "duplicates, assigns a category and department, and tracks each "
            "issue against a service-level timer.\n\n"
            "Duplicate detection can start simple. Bucket reports by rounded "
            "location, compare their text with a similarity score, and look at "
            "how close the reports are in time. Tune the threshold with a small "
            "labelled set so nearby but different problems do not get merged. "
            "Keep a public status page that shows open, in-progress and resolved "
            "issues without exposing personal details.\n\n"
            "The work is mostly careful product logic: an audit trail for status "
            "changes, clear assignment rules, an SLA clock that pauses or "
            "escalates correctly, and a moderation path for bad reports. Add a "
            "small admin view where staff can merge false splits and split false "
            "merges."
        ),
        who_affected="Residents reporting local problems, municipal staff handling complaints, and ward offices tracking service levels.",
        why_matters="Duplicate reports hide the real backlog, while missed SLAs turn small civic problems into long-running complaints.",
        field="web-dev",
        domain="governance",
        difficulty="intermediate",
        est_hours=80,
        tech_tags=["typescript", "react", "postgres", "geospatial", "rest-api", "moderation"],
        datasets=[{"name": "Sample civic issue reports", "url": None}],
        approaches=[
            "Store reports with location, category, photo and a timestamped status history.",
            "Generate duplicate candidates from nearby location buckets plus text similarity.",
            "Assign departments with configurable category rules and start an SLA timer.",
            "Give staff a merge, split and moderation view so automated grouping can be corrected.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a civic issue tracker that groups duplicate reports, routes them to departments, tracks service-level timers and shows a public status page.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Residents submit reports, staff see a queue, and each report has a category, status and SLA deadline.",
                    "checks": [
                        "A report captures a photo, a location, a category and a short description.",
                        "Staff can move a report through open, in progress and resolved states.",
                        "Each report shows an SLA deadline and whether it is close to breaching.",
                        "A public page lists issues without names, emails or precise addresses.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Nearby reports of the same problem collapse into one issue, and staff can correct the grouping when the automation is wrong.",
                    "checks": [
                        "Location buckets and text similarity propose duplicates with a visible score.",
                        "Staff can merge duplicates and split a bad merge without losing the original reports.",
                        "The audit trail records who changed status, when and why.",
                        "The public page groups resolved issues by ward and shows average resolution time.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Full-stack engineer", "how_it_helps": "You built the data model, public submission flow, staff workflow and status logic end to end."},
                {"role": "Backend engineer", "how_it_helps": "Duplicate matching, SLA timers and audit records are practical backend design work."},
                {"role": "Frontend engineer", "how_it_helps": "The staff queue and moderation screens show form-heavy, state-heavy UI work."},
                {"role": "Product-minded engineer", "how_it_helps": "You can explain the trade-off between false merges and duplicate backlog, which is the real product problem."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a civic issue tracker that grouped duplicate reports and cut the staff queue by {X}%.",
                    "example": "Built a civic issue tracker that grouped duplicate reports by location and text similarity, cutting the ward staff queue by 35% in a pilot dataset.",
                },
                {
                    "bullet": "Tracked {N} issues against SLA timers with an audit trail and a public status page.",
                    "example": "Tracked 4,000 sample issues against service-level timers, with an audit trail for every status change and a public status page.",
                },
                {
                    "bullet": "Added staff merge and split controls so automated duplicate detection could be corrected without losing reports.",
                    "example": "Added staff merge and split controls; false duplicate matches could be corrected without deleting either resident's report.",
                },
            ],
            "interview_points": [
                {
                    "question": "How did you tune duplicate detection?",
                    "answer": "I started with a labelled sample, tried location buckets and text similarity, and looked at false merges separately from missed duplicates. A false merge hides a distinct problem, so I chose a conservative threshold and added a staff correction screen.",
                },
                {
                    "question": "How does the SLA clock work?",
                    "answer": "The clock starts when a report is accepted and enters the right category. Status changes are stored with timestamps. Paused states such as waiting on a resident stop the clock, and the deadline is recalculated from the stored history rather than a single mutable field.",
                },
                {
                    "question": "What is public and what is private?",
                    "answer": "The public page shows category, status, rough area and resolution time. It does not show names, contact details, precise coordinates or photos that could identify someone. Staff can see the full report after signing in.",
                },
            ],
            "differentiators": [
                "A correction path for duplicate detection instead of pretending the classifier is always right.",
                "An SLA model based on an auditable status history, not a mutable due date.",
                "A public page designed around privacy, not just a second admin table.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-003",
        title="Open-Source Contribution Finder",
        summary=(
            "Build a search tool for developers who want a useful first "
            "contribution. It queries GitHub issues labelled for beginners, "
            "filters by language and topic, and ranks repositories by signals "
            "that actually predict a good first experience: recent activity, a "
            "contributing guide, issue response time and how often maintainers "
            "close outside pull requests.\n\n"
            "Use the GitHub search API with pagination and conditional requests. "
            "Cache repository and issue data, respect rate limits, and make "
            "stale results visible instead of pretending they are live. Let "
            "users save issues, mark progress and hide repositories they have "
            "already tried.\n\n"
            "The interesting part is the ranking explanation. Every score should "
            "show its inputs so a user can decide whether a repository is "
            "friendly or just popular. Add filters for language, label, recent "
            "activity and minimum stars, then test the ranking against a small "
            "set of repositories you have actually looked at."
        ),
        who_affected="New contributors looking for a first pull request, maintainers who label beginner issues, and bootcamp mentors.",
        why_matters="A welcoming issue list turns curiosity into a merged pull request; a bad pick wastes days and discourages new contributors.",
        field="web-dev",
        domain="developer-tools",
        difficulty="intermediate",
        est_hours=60,
        tech_tags=["typescript", "react", "github-api", "caching", "postgres", "search"],
        datasets=[{"name": "GitHub public issue and repository data", "url": "https://docs.github.com/en/rest"}],
        approaches=[
            "Search GitHub issues by label, language and recency, then fetch repository metadata in batches.",
            "Cache API responses with ETags and show when cached data was last refreshed.",
            "Rank repositories with explainable signals: activity, contributing guide, response time and issue turnover.",
            "Let users save issues and track their own contribution progress.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a GitHub issue finder that ranks beginner-friendly repositories with explainable signals and tracks saved contribution progress.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Search beginner-labelled issues by language, open a result and save it for later.",
                    "checks": [
                        "The app calls the GitHub search API and shows issue title, repository, labels and language.",
                        "Results paginate and handle an empty result set cleanly.",
                        "A user can save and unsave an issue, and saved items persist.",
                        "API errors and rate-limit responses produce a useful message instead of a blank screen.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Each repository gets a transparent welcome score, and the app stays useful when GitHub rate-limits the client.",
                    "checks": [
                        "The ranking shows the exact signals behind each score, not just a number.",
                        "Conditional requests and caching reduce repeated API calls and display cache age.",
                        "Users can filter by recent activity, stars, labels and language.",
                        "A saved issue shows a simple progress state: saved, opened, first comment, pull request opened.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Full-stack engineer", "how_it_helps": "You combined an external API, caching, ranking and user state in one product."},
                {"role": "Frontend engineer", "how_it_helps": "The filters, result explanations and saved-item states show practical UI work with real data."},
                {"role": "Backend engineer", "how_it_helps": "You handled rate limits, pagination, cache invalidation and third-party API failure modes."},
                {"role": "Developer experience engineer", "how_it_helps": "The project is about making contribution paths clearer, which is core developer-experience work."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a contribution finder that ranked {N} repositories with explainable welcome signals and cached API responses.",
                    "example": "Built a contribution finder that ranked 800 repositories by activity, response time and contributing guidance, with cached responses that cut API calls by 60%.",
                },
                {
                    "bullet": "Cut GitHub API usage by {X}% using ETags, batched requests and a visible cache for stale issue data.",
                    "example": "Cut GitHub API usage by 55% with ETags and batched repository fetches, and labelled cached results with their last refresh time.",
                },
                {
                    "bullet": "Let users track saved issues from bookmark to first pull request in one place.",
                    "example": "Added a saved-issue pipeline with saved, opened, commented and pull-request-opened states for first-time contributors.",
                },
            ],
            "interview_points": [
                {
                    "question": "How do you rank a welcoming repository?",
                    "answer": "I use signals I can explain: recent commits and issue activity, presence of a contributing guide, how quickly maintainers respond on beginner issues, and whether issues get closed rather than left open forever. I show each signal so the user can ignore a score they disagree with.",
                },
                {
                    "question": "How do you handle GitHub rate limits?",
                    "answer": "I cache responses with ETags, batch repository lookups instead of one request per card, page only what the user needs, and back off when the remaining quota is low. The UI shows cached data and its age instead of failing silently.",
                },
                {
                    "question": "What makes a good first issue?",
                    "answer": "A clear scope, a reproducible problem, acceptance criteria and a maintainer who responds. Labels help, but activity and response behavior matter more. The project surfaces those signals because a beginner label alone is not enough.",
                },
            ],
            "differentiators": [
                "Ranking with visible inputs, not a mystery score.",
                "Cache-age labels that keep the product honest under API limits.",
                "A saved-issue pipeline that follows the contribution from bookmark to pull request.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-004",
        title="Disaster Response Coordination Hub",
        summary=(
            "Build a disaster response coordination hub where responders and "
            "community members post needs and offers on a shared map, match "
            "nearby resources, track deliveries, and keep working offline with "
            "SMS or WhatsApp updates.\n\n"
            "During a disaster, urgent needs and offers arrive through "
            "different channels, overlap or go unnoticed. Coordinators struggle "
            "to see which requests are open, which offers can help and whether a "
            "delivery was completed.\n\n"
            "The hub should support the full fulfilment process, from matching an "
            "offer to a request through assignment, pickup and delivery. "
            "Duplicate reports stay visible until a coordinator reviews and "
            "links or merges them, and private contact details stay hidden from "
            "public views.\n\n"
            "Start with a shared map and filterable board, nearby matching, "
            "coordinator-driven assignment, role-based access and real-time "
            "updates. Then add offline sync with conflict detection, stale-data "
            "indicators, a fulfilment timeline, partial fulfilment and "
            "operational reports."
        ),
        who_affected=(
            "Disaster response coordinators, relief organizations, field "
            "volunteers, and community members reporting urgent needs."
        ),
        why_matters=(
            "Reports arrive through different channels, overlap or go unnoticed, "
            "so requests stay open while nearby supplies sit idle and deliveries "
            "lose their trail."
        ),
        field="web-dev",
        domain="disaster-management",
        difficulty="advanced",
        est_hours=140,
        tech_tags=[
            "typescript",
            "react",
            "leaflet",
            "maplibre",
            "fastapi",
            "node.js",
            "postgresql",
            "postgis",
            "websockets",
            "server-sent-events",
            "pwa",
            "service-workers",
            "indexeddb",
            "sms",
            "whatsapp-business-api",
            "redis",
            "celery",
            "bullmq",
            "pytest",
            "vitest",
            "playwright",
        ],
        datasets=[{"name": "Sample disaster need and offer records", "url": None}],
        approaches=[
            "Model needs, offers, matches, deliveries and fulfilment events with category, quantity, urgency, location and status.",
            "Use PostGIS distance and category rules to rank nearby complementary needs and offers.",
            "Run a real-time board over WebSockets or SSE, with polling as a fallback.",
            "Cache the board in IndexedDB, queue offline actions with idempotency keys and detect conflicts on sync.",
            "Send SMS or WhatsApp fallback notifications and keep private contact details behind role checks.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build an offline-first disaster response coordination hub with a "
            "shared map, nearby need-offer matching, fulfilment tracking, "
            "duplicate review and SMS or WhatsApp fallbacks."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A shared map and board where coordinators and community members report needs, offer resources and complete a delivery.",
                    "checks": [
                        "Users create needs and offers with category, quantity, location, urgency and status.",
                        "Categories cover food, water, shelter, medical supplies and transport.",
                        "Records appear on a shared map and in a filterable list.",
                        "Nearby matching suggests complementary needs and offers by location, category and available quantity.",
                        "Coordinators can propose, accept, assign and complete matches.",
                        "Role-based access keeps private contact details out of public views.",
                        "The board updates in real time when records or fulfilment statuses change.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The hub stays dependable on poor connections, keeps an auditable fulfilment trail, and gives coordinators duplicate review and operational reports.",
                    "checks": [
                        "The last known board is cached, and users can prepare updates while offline.",
                        "Offline actions queue and sync with conflict detection and duplicate-submission protection.",
                        "A stale-data indicator shows when cached information was last updated.",
                        "SMS or WhatsApp notifications send critical updates through an integrated provider.",
                        "A fulfilment timeline records who proposed, accepted, assigned, picked up and delivered each resource.",
                        "Duplicate reports stay visible, and coordinators can link or merge them without losing history.",
                        "Partial fulfilment keeps unmatched quantities visible when one offer cannot satisfy a request.",
                        "Operational reports show open needs, unmatched offers, active deliveries and completed requests.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You built the complete coordination workflow: resource matching, fulfilment tracking, offline synchronization and role-based access.",
                },
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "The interactive map, real-time board, offline states and conflict-resolution interface demonstrate practical frontend engineering.",
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": "Geospatial queries, matching logic, authorization, event history and reliable synchronization are meaningful backend challenges.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a disaster response coordination platform that matched {N} resource needs and offers using geospatial queries and category-based matching.",
                    "example": "Built a disaster response coordination platform that matched 600 sample needs and offers using location and resource categories, with delivery tracking and offline update synchronization.",
                },
                {
                    "bullet": "Implemented offline-first synchronization using IndexedDB and idempotent API operations, allowing queued updates to sync when connectivity returned.",
                    "example": "",
                },
                {
                    "bullet": "Developed a fulfilment tracking system with role-based access, partial delivery support, and an auditable event history.",
                    "example": "",
                },
                {
                    "bullet": "Integrated SMS/WhatsApp notifications to deliver critical updates when users could not reliably access the web application.",
                    "example": "",
                },
            ],
            "interview_points": [
                {
                    "question": "How do you prevent two coordinators from assigning the same offer?",
                    "answer": "Matching alone is not enough. When an offer is assigned, the backend must reserve its available quantity and verify that it has not already been allocated. Database transactions and appropriate constraints help prevent conflicting assignments.",
                },
                {
                    "question": "Why keep duplicate reports instead of automatically removing them?",
                    "answer": "Two similar reports may represent two separate people or locations. The system can suggest possible duplicates using location, category and reporting time, but a coordinator decides whether to link or merge them. Original reports and their history remain traceable.",
                },
                {
                    "question": "How does offline synchronization work?",
                    "answer": "The browser stores the last known board and queues user actions locally. Each queued action has a unique idempotency key so retrying it does not create duplicate records. When the connection returns, the client sends pending actions to the server. If the underlying record has changed, the system flags a conflict instead of blindly overwriting newer information.",
                },
                {
                    "question": "Why use SMS or WhatsApp if the application is already a PWA?",
                    "answer": "A PWA helps when a user has intermittent internet access, but it cannot guarantee communication when the device loses connectivity or the user cannot keep the application open. SMS and WhatsApp provide an additional notification channel and should be treated as fallbacks, not guaranteed delivery mechanisms.",
                },
                {
                    "question": "How do you protect sensitive information?",
                    "answer": "Public users should see only the information needed to understand a request, such as its category, approximate location and status. Precise addresses, phone numbers and sensitive details should be restricted to authorized responders. Access to private details should be logged.",
                },
            ],
            "differentiators": [
                "A fulfilment lifecycle with an auditable event history, not a single status field.",
                "Offline-first sync with idempotency keys and explicit conflict review.",
                "Duplicate reports stay visible so coordinators can link or merge them without losing history.",
                "SMS or WhatsApp fallbacks for users who cannot reliably reach the web app.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-005",
        title="Export Readiness Assistant for Small Businesses",
        summary=(
            "Build an export-readiness platform that turns official customs and "
            "trade sources into a cited checklist for a product, origin and "
            "destination market, with a source-grounded assistant that refuses "
            "unsupported questions.\n\n"
            "Exporting a product requires customs documents, product regulations, "
            "certificates, labeling rules and duties, and small businesses often "
            "cannot find trustworthy answers across scattered government "
            "websites.\n\n"
            "Users choose a product category, origin country and destination "
            "market, then get a structured checklist with plain-language "
            "explanations, official source links and verification dates. They can "
            "track progress, save export plans and generate a shareable report. "
            "Requirements are stored as structured, versioned records, and a "
            "retrieval assistant answers only from approved source passages with "
            "citations or refuses when evidence is missing."
        ),
        who_affected=(
            "Small exporters, manufacturers, small-business owners and trade "
            "consultants preparing international shipments."
        ),
        why_matters=(
            "One missing document, certificate or duty can stop a shipment, and "
            "scattered unofficial advice makes a first export expensive and risky."
        ),
        field="web-dev",
        domain="industry",
        difficulty="advanced",
        est_hours=130,
        tech_tags=[
            "typescript",
            "react",
            "python",
            "fastapi",
            "postgresql",
            "sqlalchemy",
            "pgvector",
            "rag",
            "llm",
            "citations",
            "full-text-search",
            "pymupdf",
            "beautifulsoup",
            "celery",
            "pytest",
            "playwright",
        ],
        datasets=[
            {
                "name": "Official customs and trade guidance for three markets",
                "url": None,
            }
        ],
        approaches=[
            "Model products, HS codes, countries, requirements, sources, source versions and coverage as structured records.",
            "Link every requirement to the exact source version and passage, with publication and last-reviewed dates.",
            "Generate checklists from structured records and expose gaps in a coverage matrix instead of hiding them.",
            "Version sources and flag dependent requirements when a source changes, with reviewer approval before publication.",
            "Retrieve approved passages for the assistant and require citations, refusing when evidence is missing or conflicting.",
            "Test source traceability, citation validity, refusal behavior and a simulated regulation update.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build an export-readiness platform with source-linked, versioned "
            "regulatory checklists for a product and destination market, plus a "
            "retrieval-grounded assistant that cites approved passages or refuses "
            "unsupported questions."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A guided, cited checklist for a limited set of products and destination markets.",
                    "checks": [
                        "Users select an origin country, product category and destination country.",
                        "A checklist covers documents, duties, labeling and regulatory requirements.",
                        "Every requirement shows a plain-language explanation and an official source link.",
                        "Source verification dates are visible and stale items are flagged.",
                        "Users can track progress and add notes.",
                        "A printable report includes the citations.",
                        "The platform states that it provides guidance, not legal or customs advice.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "A traceable regulatory knowledge platform with versioned sources, coverage tracking and a source-grounded assistant.",
                    "checks": [
                        "Product-specific requirements use structured classifications such as HS codes.",
                        "Source documents and requirement records are versioned.",
                        "The system tracks which checklist items depend on each source and flags affected items when a source changes.",
                        "The assistant retrieves answers only from approved source passages.",
                        "Factual claims require citations, and unsupported questions are refused.",
                        "A reviewer workflow approves updates before they reach published checklists.",
                        "A coverage dashboard shows verified product-origin-destination combinations.",
                        "Source freshness, review status and information gaps are visible.",
                        "Users can save multiple export plans and compare destination markets.",
                        "Downloadable reports include checklist status, source references and verification dates.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You built guided workflows, structured regulatory data, source management and export planning in one platform.",
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": "Versioned records, source dependencies, validation, coverage checks and document processing are practical backend work.",
                },
                {
                    "role": "AI application engineer",
                    "how_it_helps": "You can explain retrieval pipelines, source-grounded answers, citation enforcement, refusal behavior and evaluation.",
                },
                {
                    "role": "Data engineer",
                    "how_it_helps": "You designed a pipeline for collecting, processing, indexing, versioning and updating regulatory documents.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built an export-readiness platform covering {P} product categories and {C} destination markets, with source-linked regulatory checklists.",
                    "example": "Built an export-readiness platform covering 3 product categories and 3 destination markets, with official source references and verification dates for every checklist item.",
                },
                {
                    "bullet": "Developed a versioned regulatory knowledge base that tracks source updates and identifies affected export requirements.",
                    "example": "Developed a versioned regulatory knowledge base that flagged dependent checklist items whenever a source document changed.",
                },
                {
                    "bullet": "Implemented a retrieval-grounded AI assistant that generates cited answers from approved documents and refuses unsupported questions.",
                    "example": "Implemented a retrieval-grounded assistant that cited approved passages for every factual claim and refused questions the sources could not support.",
                },
                {
                    "bullet": "Created a source coverage dashboard to identify incomplete product-market combinations and outdated regulatory information.",
                    "example": "Created a coverage dashboard that surfaced missing and outdated product-market combinations before a checklist was published.",
                },
            ],
            "interview_points": [
                {
                    "question": "How do you prevent the AI assistant from inventing regulations?",
                    "answer": "The assistant can only use retrieved passages from approved sources. Each answer must cite the exact source passages supporting its claims. If retrieval does not find sufficient evidence, the assistant refuses and explains that the available information is insufficient. Important regulatory requirements also live in structured records instead of generated text.",
                },
                {
                    "question": "Why store requirements as structured data instead of extracting everything through RAG?",
                    "answer": "A checklist needs predictable, verifiable information. Structured records let the app filter requirements by product and destination, track review dates, compare versions and identify incomplete coverage. RAG complements this by helping users ask questions about the supporting documents.",
                },
                {
                    "question": "How do you handle changing regulations?",
                    "answer": "Every source has a version, publication date where available, last-reviewed date and review status. Requirements reference specific source versions. When a source changes, the system identifies dependent requirements and marks them for review instead of silently replacing previously verified information.",
                },
                {
                    "question": "How do you know whether a product-country checklist is complete?",
                    "answer": "Each supported product and destination combination has a coverage record. Requirements are grouped by category, and the system tracks whether the relevant categories have been researched and reviewed. Missing or unverified information appears as a gap instead of being presented as complete.",
                },
                {
                    "question": "What happens when two official sources provide conflicting information?",
                    "answer": "The system does not silently choose one. It records both sources, flags the conflict for review and tells the user that the requirement needs confirmation. A reviewer resolves the conflict using source authority, publication dates, jurisdiction and applicable context.",
                },
            ],
            "differentiators": [
                "Source dates, citations and version history on every claim, including printable reports.",
                "Structured regulatory records with dependency tracking, not a RAG-only answer machine.",
                "A refusal path and conflict flag for unsupported or contradictory evidence.",
                "A coverage dashboard that shows gaps instead of pretending every checklist is complete.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-006",
        title="Public Transit Journey Planner",
        summary=(
            "Build a public transit journey planner that uses real GTFS data to "
            "compare bus and train journeys from an origin to a destination by "
            "travel time, transfers and walking distance, with each route shown "
            "on an interactive map.\n\n"
            "Public transportation often involves multiple buses, trains, "
            "transfers and waiting periods, making convenient routes hard to "
            "find. Existing planners can also produce unreliable results when "
            "they do not account for departure times, service calendars or "
            "transfer constraints.\n\n"
            "Use timetable-aware routing such as RAPTOR or Connection Scan to "
            "produce valid multi-leg journeys. Each result shows vehicle routes, "
            "departure and arrival times, transfer points and waiting periods.\n\n"
            "Users can save favourite routes, revisit recent searches and receive "
            "service updates when supported transit data is available. The "
            "planner must stay accurate through schedule changes, overnight "
            "journeys and unavailable services, combining real-world data with "
            "an intuitive planning experience."
        ),
        who_affected=(
            "Commuters finding practical bus and train connections, transit "
            "agencies exploring route connectivity and service coverage, and "
            "city planners understanding journey times and network "
            "accessibility."
        ),
        why_matters=(
            "A planner that ignores departure times, service calendars, or "
            "transfer constraints can suggest journeys that are not actually "
            "possible."
        ),
        field="web-dev",
        domain="transport",
        difficulty="advanced",
        est_hours=150,
        tech_tags=[
            "typescript",
            "react",
            "fastapi",
            "postgresql",
            "postgis",
            "gtfs",
            "gtfs-realtime",
            "raptor",
            "connection-scan",
            "maplibre-gl",
            "leaflet",
            "celery",
            "redis",
            "pytest",
            "vitest",
        ],
        datasets=[{"name": "Public GTFS transit feeds", "url": "https://gtfs.org/"}],
        approaches=[
            "Import and validate GTFS stops, routes, trips, stop times, and service calendars.",
            "Implement RAPTOR or Connection Scan over timetable events instead of static edge weights.",
            "Compare fastest-arrival and fewest-transfer journeys as separate objectives.",
            "Render transit legs, walking transfers, and waiting periods on an interactive map.",
            "Add saved journeys, favourite stops, recent searches, and feed freshness handling.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build a GTFS-based public transit journey planner with "
            "timetable-aware routing, fastest and fewest-transfer options, "
            "an interactive map, and feed management."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A user can import one GTFS feed and get a valid, timetable-aware journey with transfers, waiting periods, and a map.",
                    "checks": [
                        "Import and validate a GTFS feed containing stops, routes, trips, and schedules.",
                        "Search journeys using origin, destination, date, and departure time.",
                        "Implement RAPTOR or Connection Scan for timetable-aware routing.",
                        "Return fastest and fewest-transfer journey options.",
                        "Display vehicle legs, walking transfers, departure times, and waiting periods.",
                        "Show complete itineraries on an interactive map.",
                        "Handle unavailable services, overnight trips, and invalid schedules.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The planner becomes a multi-network product with saved journeys, service alerts, accessibility filters, and measured routing performance.",
                    "checks": [
                        "Support multiple GTFS feeds and transit networks.",
                        "Add user accounts, saved journeys, favourite stops, and search history.",
                        "Compare routes based on arrival time, number of transfers, and total walking distance.",
                        "Implement nearby-stop discovery using the user's location.",
                        "Add accessibility filters for wheelchair-accessible stops and vehicles where feed data supports them.",
                        "Provide service alerts and schedule disruption information when a supported GTFS-Realtime feed is available.",
                        "Build an admin dashboard for managing feeds, monitoring imports, and checking feed freshness.",
                        "Benchmark routing performance against a baseline algorithm.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "Interactive maps, route search, itinerary visualization, and responsive interfaces are the visible core of the product.",
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": "Timetable-aware routing, REST APIs, scheduling logic, and database design carry the correctness of every journey.",
                },
                {
                    "role": "Data engineer",
                    "how_it_helps": "GTFS ingestion, feed validation, calendar processing, and data indexing turn a raw feed into a usable timetable.",
                },
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You connected transit data, routing algorithms, user accounts, and journey management in one system.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a GTFS-based journey planner supporting {N} stops and {N} routes using RAPTOR or Connection Scan.",
                    "example": "Built a GTFS-based journey planner using RAPTOR to find fastest and fewest-transfer routes across a city's transit network.",
                },
                {
                    "bullet": "Implemented timetable-aware routing handling service calendars, overnight journeys, and walking transfers.",
                    "example": "",
                },
                {
                    "bullet": "Optimized route searches to achieve {N} ms average response time across {N} benchmark queries.",
                    "example": "",
                },
                {
                    "bullet": "Developed an interactive map interface displaying transit legs, transfer points, and estimated journey times.",
                    "example": "",
                },
                {
                    "bullet": "Implemented GTFS feed management with automated validation and schedule updates.",
                    "example": "",
                },
            ],
            "interview_points": [
                {
                    "question": "Why not use Dijkstra on a normal graph?",
                    "answer": "Transit routes depend on departure times and service availability. A static graph ignores these constraints and can suggest journeys that aren't possible. RAPTOR and Connection Scan account for timetable events.",
                },
                {
                    "question": "How do you handle overnight journeys?",
                    "answer": "GTFS allows times beyond 24:00. I preserve these values relative to the service day instead of treating midnight as the end of a trip.",
                },
                {
                    "question": "How do you find the fastest and fewest-transfer routes?",
                    "answer": "I maintain separate routing objectives and return both results. This allows users to understand the trade-off instead of hiding it inside one combined score.",
                },
                {
                    "question": "How do you keep schedules updated?",
                    "answer": "The feed ingestion process checks for updated GTFS data, validates it, and refreshes the timetable index without exposing partially imported data to route queries.",
                },
            ],
            "differentiators": [
                "Timetable-aware routing with RAPTOR or Connection Scan instead of a static shortest-path graph.",
                "Fastest and fewest-transfer journeys returned as separate, comparable options.",
                "Real GTFS ingestion with feed validation, service calendars, and overnight trips handled explicitly.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-007",
        title="Universal Payment QR Platform",
        summary=(
            "A unified platform to scan, understand, validate, generate, and "
            "route payment QR codes across different payment standards. It adds "
            "merchant QR management and a sandbox checkout, without processing "
            "real payments. It is a parsing, validation, and routing layer for "
            "shoppers, merchants, and fintech developers.\n\n"
            "Payment QR codes don't all work the same way. Different providers "
            "and payment systems use different formats, and users can run into "
            "problems when their payment app doesn't recognize a QR code or "
            "interprets its details incorrectly.\n\n"
            "Build a platform that understands multiple payment QR formats and "
            "provides a consistent experience for users and merchants. Users "
            "should be able to scan, upload, or paste a QR code, inspect its "
            "payment details, and continue through a supported payment app or "
            "a sandbox checkout. Merchants should also be able to generate QR "
            "codes, manage their payment profiles, and view their generated "
            "codes and test activity.\n\n"
            "The platform acts as a parsing, validation, and routing layer. It "
            "does not process real payments or store card information."
        ),
        who_affected=(
            "Shoppers who want to understand a payment QR code before opening "
            "an app, small merchants who want to generate and manage payment "
            "codes from one place, and fintech developers who need a "
            "consistent interface for different payment formats."
        ),
        why_matters=(
            "Payment QR formats are fragmented, so a clear parser, strong "
            "validation and safe routing prevent failed payments and "
            "accidental exposure of payment details."
        ),
        field="web-dev",
        domain="fintech",
        difficulty="advanced",
        est_hours=110,
        tech_tags=[
            "typescript",
            "react",
            "tailwind-css",
            "fastapi",
            "postgresql",
            "jwt-auth",
            "qr-scanning",
            "qr-generation",
            "rest-api",
            "pytest",
            "vitest",
        ],
        datasets=[{"name": "Synthetic payment QR payloads", "url": None}],
        approaches=[
            "Scan, upload, or paste a payment payload and explain the detected format before showing any payment details.",
            "Keep one validated parser module per format behind a shared payment object, so routing and UI code never branch on format.",
            "Validate merchant, amount, currency, and destination, and require manual confirmation for ambiguous payloads.",
            "Route to a supported payment app or a clearly labelled sandbox checkout without processing real money.",
            "Let merchants generate, manage, and round-trip QR codes through the same parser pipeline, and keep test activity free of credentials.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a payment QR platform that scans, parses, validates, generates, and routes multiple payment formats without processing real payments or storing card details.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A user can scan or upload a payment QR code, understand its contents, and safely continue to a supported payment flow.",
                    "checks": [
                        "Scan QR codes using a device camera or upload an image.",
                        "Paste payment links or raw QR payloads as an alternative to scanning.",
                        "Detect and parse at least two payment formats, such as UPI and EMV-based merchant QR.",
                        "Display merchant name, amount, currency, payment reference, and supported payment method.",
                        "Validate inputs and reject malformed, unsupported, or suspicious payloads.",
                        "Route users to a supported payment app or a clearly labelled sandbox checkout.",
                        "Provide a responsive interface with useful loading, permission, success, and error states.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Turn the application into a multi-user platform with merchant management and a complete testing workflow.",
                    "checks": [
                        "User authentication with separate shopper and merchant experiences.",
                        "Merchant dashboard to create, edit, disable, and manage payment QR codes.",
                        "Support multiple formats through independent, reusable parser modules.",
                        "QR generation with custom merchant details, downloadable codes, and format selection.",
                        "Payment simulation in a sandbox, including success, failure, cancellation, and pending states.",
                        "Activity dashboard showing scan attempts, generated QR codes, and simulated transactions.",
                        "API endpoints that allow other applications to validate and interpret payment QR payloads.",
                        "Parser test suite with valid, invalid, ambiguous, and edge-case fixtures.",
                        "Privacy controls, input limits, audit events, and safe handling of external links.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "Built camera scanning, QR previews, merchant dashboards, and interactive payment confirmation flows. Handled asynchronous operations, form validation, responsive layouts, and detailed error states."},
                {"role": "Full-stack engineer", "how_it_helps": "Developed authentication, merchant management, QR generation, parser APIs, and transaction simulation. Designed database models and connected frontend workflows with backend services."},
                {"role": "Backend engineer", "how_it_helps": "Implemented modular parsers, format detection, validation pipelines, and API endpoints. Handled malformed input, validation errors, data consistency, and external routing rules."},
                {"role": "Fintech engineer", "how_it_helps": "Worked with UPI and EMV-based payment formats. Implemented payment metadata validation, sandbox boundaries, and privacy-conscious data handling."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a payment QR platform supporting {N} formats, with modular parsing, validation, and safe routing.",
                    "example": "Built a payment QR platform supporting UPI, EMV merchant QR, and payment links through a modular parsing and validation pipeline.",
                },
                {
                    "bullet": "Developed merchant management and QR generation features, allowing {N} merchants to create and manage payment codes.",
                    "example": "Developed merchant dashboards and QR generation workflows with editable payment profiles and downloadable QR codes.",
                },
                {
                    "bullet": "Designed {N} API endpoints for QR parsing, validation, generation, and sandbox transaction simulation.",
                    "example": "Designed REST APIs for QR parsing, merchant management, validation, and sandbox transaction simulation.",
                },
                {
                    "bullet": "Added {N} automated test cases covering malformed payloads, unsupported formats, and ambiguous payment details.",
                    "example": "Added 45 automated parser tests covering malformed, ambiguous, and unsupported payment payloads.",
                },
                {
                    "bullet": "Implemented privacy-conscious activity tracking without storing sensitive payment credentials or complete raw payloads.",
                    "example": "Implemented test-mode activity tracking with masked merchant references and metadata-only transaction records.",
                },
            ],
            "interview_points": [
                {
                    "question": "How does your application identify different QR formats?",
                    "answer": "The application first extracts the QR payload and passes it through a format detection layer. Each supported format has its own parser and validation rules. The parsers return a common payment object, allowing the rest of the application to work without depending on the original format.",
                },
                {
                    "question": "How do you prevent incorrect payment routing?",
                    "answer": "The application validates the parsed fields, checks the destination against supported schemes and destinations, and displays payment details before routing. If the payload is ambiguous or incomplete, the user must resolve it manually. Unsupported or suspicious destinations are rejected.",
                },
                {
                    "question": "Why did you build a sandbox instead of processing real payments?",
                    "answer": "Real payment processing requires appropriate payment providers, integrations, regulatory compliance, and settlement infrastructure. This project focuses on the compatibility layer: understanding payment formats, validating their contents, and handing off to supported applications.",
                },
                {
                    "question": "How did you design the database?",
                    "answer": "I separated users, merchant profiles, generated QR codes, and activity records. Transaction simulation records are kept distinct from real payment data. Sensitive credentials and complete raw payment payloads are never stored.",
                },
                {
                    "question": "How would you add support for another payment format?",
                    "answer": "I'd implement a new parser that follows the existing parser interface, add format-specific validation rules and test fixtures, and convert the output into the shared payment object. This avoids changing the existing routing and UI logic.",
                },
            ],
            "differentiators": [
                "A shared payment object lets the confirmation UI and routing layer work across UPI, EMV merchant QR, and payment links without format-specific branching.",
                "Malformed, unsupported, and suspicious payloads are rejected with a human-readable reason instead of a silent failure.",
                "Merchant-generated QR codes round-trip through the same parser, and sandbox activity never stores credentials or complete raw payloads.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-008",
        title="Click-and-Collect Shopping Platform with Live In-Store Inventory",
        summary=(
            "Build a click-and-collect platform where shoppers browse products, "
            "check live stock across nearby stores, reserve items and collect "
            "them in person. Each store keeps its own inventory, and a "
            "reservation temporarily holds stock until pickup, cancellation or "
            "expiry releases it.\n\n"
            "The hard part is keeping online availability consistent with the "
            "physical shelf. Reservation, pickup, cancellation, expiry and "
            "manual adjustment all run through safe database transactions with "
            "row-level locking or conditional updates. Two shoppers racing for "
            "the last unit must never both succeed.\n\n"
            "Give staff a phone-friendly dashboard to scan barcodes, adjust "
            "shelf quantities, confirm pickups and review recent stock changes. "
            "QR codes in the store open the matching product page with that "
            "store already selected, and a complete event history keeps every "
            "change traceable."
        ),
        who_affected="Shoppers reserving items for pickup, store staff managing shelf stock, and local retailers running multiple locations.",
        why_matters="Overselling and stale stock erode trust; transactional holds and a traceable ledger keep online promises aligned with the shelf.",
        field="web-dev",
        domain="industry",
        difficulty="advanced",
        est_hours=110,
        tech_tags=["typescript", "react", "fastapi", "postgres", "transactions", "barcode"],
        datasets=[{"name": "Sample product catalogue and store stock", "url": None}],
        approaches=[
            "Keep on-hand stock and active holds separate so available stock is always derived, never edited directly.",
            "Reserve, pick up, cancel and expire stock inside one transaction using row-level locks or conditional updates.",
            "Make expiry and pickup idempotent so repeated jobs or requests cannot change stock twice.",
            "Record every stock change in an inventory event ledger with its source and the staff member who made it.",
            "Give staff a phone-friendly barcode dashboard scoped to their assigned stores.",
            "Use in-store QR codes that deep-link to the correct store's product page.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a click-and-collect platform with per-store live stock, transactional reservation holds, idempotent expiry and pickup, a staff barcode dashboard and in-store QR product links.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Shoppers see per-store stock, reserve an item with a pickup code and collect it; staff adjust stock and confirm pickups.",
                    "checks": [
                        "Product pages show live availability for the selected store.",
                        "A reservation holds stock for a fixed window and returns a pickup code.",
                        "Staff can scan a barcode, adjust stock and confirm a pickup.",
                        "Expired or cancelled reservations release their held stock automatically.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Concurrent reservations cannot oversell the last unit, and every stock change is traceable and safe to retry.",
                    "checks": [
                        "Reservation, pickup, cancellation and expiry share one transactional path with row-level locking.",
                        "A concurrency test proves exactly one of two simultaneous last-unit reservations succeeds.",
                        "Expiry and pickup operations are idempotent under repeated jobs and duplicate requests.",
                        "Staff roles are scoped to assigned stores, and QR codes open the correct store's product page.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Full-stack engineer", "how_it_helps": "You built the shopper experience, staff dashboard, product catalogue, store management and reservation system."},
                {"role": "Backend engineer", "how_it_helps": "Transactional inventory management, concurrency handling, expiry processing and data consistency are the strongest part."},
                {"role": "E-commerce engineer", "how_it_helps": "Store-specific inventory, temporary stock holds, pickup workflows and order lifecycle management are core commerce problems."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a multi-store click-and-collect platform supporting product discovery, stock availability and reservations across {N} stores.",
                    "example": "Built a multi-store click-and-collect platform supporting product discovery, stock availability and reservations across 12 stores.",
                },
                {
                    "bullet": "Prevented inventory overselling using transactional stock reservations and database-level concurrency control, verified through {N} simultaneous reservation attempts.",
                    "example": "Prevented inventory overselling with transactional reservations and row-level locking, verified through 50 simultaneous attempts to reserve the last unit.",
                },
                {
                    "bullet": "Implemented an inventory event ledger tracking reservations, pickups, expirations and manual adjustments for traceable stock changes.",
                    "example": "Implemented an inventory event ledger covering reservations, pickups, expirations and manual adjustments, so every shelf change could be traced to its source.",
                },
                {
                    "bullet": "Developed a mobile barcode-scanning workflow that let store staff update inventory and confirm customer pickups.",
                    "example": "Developed a mobile barcode workflow that let staff update shelf counts and confirm pickups from a phone without returning to a terminal.",
                },
            ],
            "interview_points": [
                {
                    "question": "How do you prevent two shoppers from reserving the last available unit?",
                    "answer": "I run the availability check and the stock reservation inside one database transaction, using a row-level lock or a conditional update so only one request can claim the remaining stock. The competing request sees the held stock and fails cleanly.",
                },
                {
                    "question": "How do you handle expired reservations?",
                    "answer": "Each reservation has an expiry timestamp. A background worker finds expired reservations and releases their held stock inside a transaction. The release is idempotent, so running the job more than once cannot release the same stock twice.",
                },
                {
                    "question": "Why maintain an inventory event ledger?",
                    "answer": "A single stock number cannot explain how inventory reached its current value. The ledger records every reservation, pickup, expiry and manual adjustment with its source, which makes stock changes traceable and helps investigate discrepancies.",
                },
                {
                    "question": "What happens if a pickup request is submitted twice?",
                    "answer": "The pickup operation checks the reservation's current state and transitions it only once. I also use an idempotency key or unique event constraint so duplicate requests cannot decrement stock again.",
                },
                {
                    "question": "How do you handle inventory changes while reservations are active?",
                    "answer": "Manual adjustments follow the same transactional inventory rules. Reducing physical stock below the quantity already held is rejected or flagged for staff review rather than silently invalidating existing reservations.",
                },
            ],
            "differentiators": [
                "A database-level concurrency test for the last unit, not just a happy-path checkout.",
                "An immutable inventory ledger covering reservations, pickups, expiries and manual edits.",
                "Idempotent expiry and pickup jobs that stay safe when they run more than once.",
                "Store-scoped staff permissions and phone barcode flows built for the shop floor.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-009",
        title="Paperless Scholarship Disbursement System",
        summary=(
            "Build a platform for scholarship applications: students submit "
            "documents, reviewers verify them, approvers move applications "
            "through a workflow, and finance records disbursements. Every action "
            "lands in an audit trail, and students can see their own status "
            "without emailing the office.\n\n"
            "The core is role-based workflow, not file upload. Define reviewer "
            "and approver permissions, document-verification states, rejection "
            "reasons and a clear resubmission path. Use mock payments and label "
            "them as such. Tie each disbursement to an approved application and "
            "a signed-off amount so the report cannot drift from the workflow.\n\n"
            "Add an admin dashboard with exportable disbursement reports, plus "
            "tests for permission boundaries. The resume signal is that you can "
            "model a real approval process with an audit trail and keep sensitive "
            "student documents out of the wrong hands."
        ),
        who_affected="Students applying for scholarships, scholarship reviewers, finance staff and program administrators.",
        why_matters="Paper applications get lost and status questions consume staff time; a permissioned workflow makes decisions and payments traceable.",
        field="web-dev",
        domain="education",
        difficulty="intermediate",
        est_hours=95,
        tech_tags=["typescript", "react", "postgres", "rbac", "workflow", "audit-log"],
        datasets=[{"name": "Synthetic scholarship applications", "url": None}],
        approaches=[
            "Model applications, documents, verification states and approval steps as explicit records.",
            "Enforce reviewer and approver permissions on every workflow transition.",
            "Record an audit entry for each view of sensitive documents, decision and payment.",
            "Use mock disbursements tied to approved applications and exportable reports.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a role-based scholarship platform for applications, document verification, approval workflows, mock disbursements and audited reports.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Students apply with documents, reviewers verify them, and approved applications proceed to a mock disbursement.",
                    "checks": [
                        "A student can submit an application and upload required documents.",
                        "A reviewer can approve or reject a document with a reason.",
                        "An approved application can be marked for mock disbursement.",
                        "Each student sees only their own application status.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The full role-based workflow enforces boundaries, records every action and exports a reconciliation report.",
                    "checks": [
                        "Reviewer and approver permissions are enforced on API routes and UI actions.",
                        "Every decision, document view and disbursement writes an audit entry.",
                        "A rejected student can resubmit only the affected document without restarting the application.",
                        "The finance export reconciles approved amounts against mock disbursement records.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Full-stack engineer", "how_it_helps": "You built the application flow, role model, workflow and reporting layer together."},
                {"role": "Backend engineer", "how_it_helps": "Permissions, state transitions, audit logs and reconciliation are real backend concerns."},
                {"role": "Frontend engineer", "how_it_helps": "The student status page and reviewer queue show careful multi-role UI work."},
                {"role": "Product engineer", "how_it_helps": "You can explain a workflow with rejection, resubmission and finance handoff, not just a single form."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a role-based scholarship workflow covering {N} applications, document verification and mock disbursements.",
                    "example": "Built a role-based scholarship workflow covering 500 sample applications, document verification, approvals and mock disbursements.",
                },
                {
                    "bullet": "Enforced reviewer and approver permissions with an audit trail for every sensitive document view and decision.",
                    "example": "Enforced reviewer and approver permissions on all API routes, with an audit trail for every document view, decision and disbursement.",
                },
                {
                    "bullet": "Cut resubmission work by letting students replace only the rejected document instead of the whole application.",
                    "example": "Cut resubmission work by letting students replace only the rejected document; the rest of the application stayed intact and reviewable.",
                },
            ],
            "interview_points": [
                {
                    "question": "How do you stop a reviewer from approving their own application?",
                    "answer": "Permissions are checked on the server for each transition, and the actor is stored with the decision. A reviewer cannot act on an application tied to their own account. The UI hides the action, but the API enforces it.",
                },
                {
                    "question": "Why keep an audit trail for document views?",
                    "answer": "Scholarship documents are sensitive. Knowing who opened a document and when makes misuse detectable and supports a real review process. The audit entry is separate from the workflow state, so it cannot be edited by a normal update.",
                },
                {
                    "question": "How do you keep disbursement reports consistent?",
                    "answer": "A disbursement references an approved application and a fixed amount. Finance records are append-only in the mock flow, and the export reconciles approved applications against recorded disbursements instead of recalculating from mutable fields.",
                },
            ],
            "differentiators": [
                "Server-enforced role boundaries, with a test for self-approval.",
                "A resubmission path that preserves the rest of the application.",
                "An append-only audit trail around sensitive documents and payments.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-010",
        title="Storefront Builder for Local Shops",
        summary=(
            "Build a multi-tenant storefront platform where local shop owners "
            "create branded online shops, manage products, customize themes and "
            "share links or QR codes that start WhatsApp order enquiries.\n\n"
            "Many local shops still take orders through walk-ins, phone calls and "
            "messaging apps, and they lack the time or budget to build a website, "
            "so customers cannot browse products or check prices before visiting.\n\n"
            "Owners register, create a shop with a unique slug, manage products "
            "and images, customize a theme with a live preview, and publish a "
            "mobile-friendly storefront. QR codes open the shop or a product, and "
            "shoppers start a WhatsApp enquiry with the details prefilled. Every "
            "product, setting, image and enquiry stays isolated by shop, and "
            "server-side ownership checks plus automated tests prove that one "
            "owner cannot access another shop's data."
        ),
        who_affected=(
            "Independent shop owners, local customers and freelancers building "
            "affordable online storefronts for small businesses."
        ),
        why_matters=(
            "A local shop needs a credible online catalogue and a simple order "
            "path without the cost and complexity of a full checkout."
        ),
        field="web-dev",
        domain="industry",
        difficulty="advanced",
        est_hours=120,
        tech_tags=[
            "typescript",
            "react",
            "fastify",
            "node.js",
            "postgresql",
            "multi-tenant",
            "authentication",
            "cloudinary",
            "s3",
            "qrcode",
            "whatsapp",
            "tailwindcss",
            "vitest",
            "playwright",
        ],
        datasets=[{"name": "Synthetic shop catalogue data", "url": None}],
        approaches=[
            "Model every shop-owned record with a shop id and enforce ownership in one shared access layer.",
            "Let owners create a shop with a unique slug, manage products, images and settings, and publish draft or live storefronts.",
            "Build a storefront editor with ready-made themes, a live preview and mobile-first public pages.",
            "Generate prefilled WhatsApp enquiry links and QR codes for shops and individual products.",
            "Add tenant-aware image storage, enquiry tracking and optional test-mode plan limits enforced on the server.",
            "Prove isolation with automated tests that request another shop's products, settings, uploads and enquiries by ID.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build a multi-tenant storefront platform for local shops with "
            "branded slugs, product and theme management, a live preview, "
            "WhatsApp enquiries, QR codes, tenant-safe image storage and "
            "server-enforced ownership checks."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "One owner can create a shop, manage a catalogue, publish it at a branded slug and take WhatsApp enquiries.",
                    "checks": [
                        "Owners register, sign in and create a shop with a unique slug.",
                        "Products have names, descriptions, prices, categories, images and availability.",
                        "A few ready-made themes and basic customization options are available.",
                        "Published storefronts are mobile-friendly and reachable at the shop URL.",
                        "WhatsApp enquiry buttons prefill the product and shop details.",
                        "QR codes resolve to the shop and to individual products.",
                        "Draft, published and unpublished states behave correctly.",
                        "Every protected API operation enforces shop ownership.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Many shops share the app with enforced isolation, a live editor, analytics, plan limits and a tested WhatsApp order path.",
                    "checks": [
                        "A live preview reflects theme and layout changes before publishing.",
                        "Product categories, search, sorting and availability filters work on the public storefront.",
                        "Enquiries are tracked with the product, timestamp and status.",
                        "Shop branding covers logos, colors, banners and contact details.",
                        "Optional custom domains work alongside slug-based URLs.",
                        "Analytics show storefront visits, popular products and enquiry clicks.",
                        "Business hours, pickup and delivery details are configurable.",
                        "Tenant-aware image storage and cleanup keep media isolated.",
                        "Optional test-mode subscription plans enforce product and image limits on the server.",
                        "Automated tenant-isolation tests cover products, settings, uploads and enquiries.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You built shop onboarding, catalogue management, public storefronts and customer enquiries in one SaaS-style product.",
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": "Tenant isolation, ownership checks, authentication, media handling and subscription limits are practical backend work.",
                },
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "The storefront editor, live preview, theme customization and responsive public pages show product-focused UI work.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a multi-tenant storefront platform serving {N} shops from a shared application and database with server-enforced tenant isolation.",
                    "example": "Built a multi-tenant storefront platform serving 25 sample shops from a shared PostgreSQL database, with server-enforced ownership checks across products, settings and media.",
                },
                {
                    "bullet": "Developed a storefront editor with product management, theme customization, image uploads and branded public URLs.",
                    "example": "Developed a storefront editor with product management, live theme preview, image uploads and branded public shop URLs.",
                },
                {
                    "bullet": "Integrated WhatsApp enquiries and QR codes so customers can open a shop catalogue and start a product-specific order.",
                    "example": "Integrated prefilled WhatsApp enquiry links and printable QR codes for shops and products, turning a catalogue into a direct order path.",
                },
                {
                    "bullet": "Implemented automated tenant-isolation tests covering cross-shop access to products, settings, uploads and enquiries.",
                    "example": "Added API-level tenant-isolation tests that proved one owner could not read, update or delete another shop's products, settings, uploads or enquiries.",
                },
            ],
            "interview_points": [
                {
                    "question": "How does multi-tenancy work in this project?",
                    "answer": "Each shop is a tenant with a unique id. Products, settings, images, enquiries and subscriptions reference that tenant. Authenticated requests derive the current shop permissions from the user's session, and every query enforces ownership. A public slug identifies a storefront but never grants administrative access.",
                },
                {
                    "question": "How do you prevent one shop from accessing another shop's data?",
                    "answer": "Every protected operation checks the signed-in user's relationship with the requested shop. I enforce tenant filtering in a shared data-access layer and test direct API requests with IDs that belong to another shop. I cover image uploads, updates, deletions, settings and enquiries, not only product reads.",
                },
                {
                    "question": "Why use WhatsApp instead of building a complete checkout system?",
                    "answer": "The target shops already handle orders through WhatsApp. A prefilled enquiry gives them a simple ordering path without payment processing, inventory reservation, refunds and delivery integrations. A full checkout can be added later as a separate, well-scoped step.",
                },
                {
                    "question": "How do you handle public storefront URLs?",
                    "answer": "Each shop gets a unique slug such as /shop/green-grocery. The app resolves the slug to a published shop and loads its public catalogue. Reserved routes and duplicate slugs are rejected during shop creation, and unpublished shops are not reachable through public pages.",
                },
                {
                    "question": "How would you scale the platform as the number of shops grows?",
                    "answer": "Start with tenant-aware indexes, pagination and caching for published storefronts, then move image storage outside the application server. If traffic grows, storefront rendering and popular catalogue data can be cached independently without weakening tenant isolation.",
                },
            ],
            "differentiators": [
                "A real tenant model with API-level isolation tests, not just a shop id in the URL.",
                "A live storefront editor and mobile-first public pages, not a static catalogue.",
                "A WhatsApp and QR order handoff that matches how small shops already work.",
                "Subscription limits and media cleanup enforced on the server, with billing kept in test mode.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-011",
        title="Typed NPM Utility Library",
        summary=(
            "Design, build and publish a small TypeScript utility package that "
            "solves one real problem, such as date handling, validation or "
            "accessible UI helpers. Keep the API narrow, document every exported "
            "function and test the behavior users depend on.\n\n"
            "The package work is as important as the utility. Ship ESM and "
            "CommonJS builds, generate type declarations, run tests in CI, and "
            "automate versioning and release notes. Use a real changelog and "
            "semantic versioning so consumers can trust upgrades.\n\n"
            "Pick a problem you have actually hit, not another wrapper around an "
            "existing library. Add benchmarks or bundle-size checks if the "
            "package claims to be small. Publish a demo page or README examples "
            "that a new user can copy. The resume signal is that you can ship a "
            "maintained package, not just write a helper file."
        ),
        who_affected="Frontend and Node developers who need a small, typed utility, and maintainers who depend on predictable releases.",
        why_matters="Small utilities spread through teams; tests, types and release automation decide whether they save time or become a maintenance burden.",
        field="web-dev",
        domain="developer-tools",
        difficulty="intermediate",
        est_hours=55,
        tech_tags=["typescript", "npm", "vitest", "esm", "ci-cd", "documentation"],
        datasets=[{"name": "Public package usage examples", "url": None}],
        approaches=[
            "Choose one narrow problem and define a small typed API with clear error behavior.",
            "Build ESM and CommonJS outputs with generated declarations and source maps.",
            "Test edge cases in CI and check bundle size or benchmarks.",
            "Automate semantic releases, changelog entries and package publishing.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Publish a narrow TypeScript utility package with tests, ESM and CommonJS builds, generated docs, CI and automated versioned releases.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A typed utility with tests, a README and a working package build that another project can install.",
                    "checks": [
                        "The package exposes a small API with generated type declarations.",
                        "Unit tests cover normal, boundary and invalid inputs.",
                        "A local consumer can install the built package and use it.",
                        "The README shows install, usage and one limitation.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The package ships both module formats, releases automatically and has a documented compatibility policy.",
                    "checks": [
                        "ESM and CommonJS builds both work in a smoke-test consumer.",
                        "CI runs tests, type checks and a build on every pull request.",
                        "Semantic release automation creates version tags and changelog entries.",
                        "The README documents browser and Node support, bundle size or benchmark results.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "You can show typed API design, package consumption and browser compatibility work."},
                {"role": "Library / platform engineer", "how_it_helps": "Build formats, types, releases and compatibility policy are the core of library maintenance."},
                {"role": "Full-stack engineer", "how_it_helps": "A published package proves you can ship code other developers install and upgrade."},
                {"role": "Developer experience engineer", "how_it_helps": "Docs, examples and release automation are direct developer-experience work."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Published a typed utility package with {N} tests, ESM and CommonJS builds and automated releases.",
                    "example": "Published a typed date-range utility with 45 tests, ESM and CommonJS builds, generated declarations and automated semantic releases.",
                },
                {
                    "bullet": "Cut consumer setup to one install by shipping both module formats and clear type declarations.",
                    "example": "Shipped both module formats and generated declarations, so browser and Node consumers could install and import the package without a bundler workaround.",
                },
                {
                    "bullet": "Added CI checks for tests, types and build output, catching release-breaking changes before publish.",
                    "example": "Added CI checks for tests, type declarations and both builds, catching a broken CommonJS export before the next release.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why publish both ESM and CommonJS?",
                    "answer": "Different consumers use different module systems. A dual build avoids forcing a bundler workaround. I test both in a small consumer project because a build that compiles is not the same as a package that imports correctly.",
                },
                {
                    "question": "How do you decide the API surface?",
                    "answer": "I start from one real use case and expose the smallest set of functions that solves it. I avoid options until a second real case needs them. A narrow API is easier to test, document and keep stable.",
                },
                {
                    "question": "How do you handle breaking changes?",
                    "answer": "Semantic versioning, a changelog and a clear compatibility note. Breaking changes get a major version and a migration example. Automation creates the release, but I review the changelog before publishing.",
                },
            ],
            "differentiators": [
                "A real installable package with both module formats, not a local helper file.",
                "Automated releases and a compatibility policy, not just a version number.",
                "Tests and docs for edge cases consumers actually hit.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-012",
        title="Distributed Background Job Queue",
        summary=(
            "Build a distributed background job queue where applications submit, "
            "schedule and monitor jobs that independent workers process from "
            "PostgreSQL with retries, priorities and at-least-once delivery.\n\n"
            "Applications often rely on background jobs to send emails, generate "
            "reports, process media and synchronize data. Running these tasks "
            "outside the main request cycle keeps applications responsive, but "
            "introduces another problem: what happens when a worker crashes "
            "halfway through a job?\n\n"
            "Jobs are persisted in PostgreSQL and processed by a pool of "
            "independent workers across processes or machines. The queue "
            "supports retries, delayed execution, priorities, configurable "
            "concurrency, heartbeats, visibility timeouts and a dead-letter "
            "queue for repeated failures.\n\n"
            "The system provides at-least-once delivery with idempotency keys to "
            "make duplicate execution safe. An operator dashboard shows queue "
            "depth, worker health, execution history and stuck jobs, while "
            "fault-injection and load-testing tools demonstrate recovery from "
            "crashes, dropped connections and slow jobs."
        ),
        who_affected=(
            "Backend developers, platform engineers, DevOps and SRE engineers, "
            "and teams operating applications that depend on background "
            "processing."
        ),
        why_matters=(
            "Background jobs fail in partial ways, so retries, leases and "
            "dead-letter handling decide whether a worker crash becomes a "
            "recoverable retry or a silently lost job."
        ),
        field="web-dev",
        domain="distributed-systems",
        difficulty="advanced",
        est_hours=150,
        tech_tags=[
            "typescript",
            "node.js",
            "fastify",
            "postgresql",
            "row-locking",
            "workers",
            "websockets",
            "server-sent-events",
            "react",
            "prometheus",
            "grafana",
            "vitest",
            "testcontainers",
            "k6",
        ],
        datasets=[{"name": "Synthetic job payloads", "url": None}],
        approaches=[
            "Persist jobs in PostgreSQL with task type, payload, priority, scheduled time, attempts, lease expiry and status.",
            "Claim jobs with transactions and FOR UPDATE SKIP LOCKED so concurrent workers never take the same active lease.",
            "Run independent workers with heartbeats, visibility timeouts and lease reclamation for crashed processes.",
            "Retry with exponential backoff and jitter, then move exhausted jobs to a dead-letter queue with their error history.",
            "Expose queue depth, worker health, execution history and replay controls in an operator dashboard.",
            "Add fault-injection and k6 load tests that measure throughput, queue latency and recovery time.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build a PostgreSQL-backed distributed job queue with independent "
            "workers, at-least-once delivery, retries, scheduling, a dead-letter "
            "queue and an operator dashboard."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A working job queue with independent workers, retries and a dashboard.",
                    "checks": [
                        "Submit jobs through a REST API with a task type, payload, priority and optional scheduled time.",
                        "Persist jobs in PostgreSQL before processing them.",
                        "Run multiple workers that safely claim and execute available jobs.",
                        "Support configurable retries with exponential backoff.",
                        "Move repeatedly failing jobs into a dead-letter state.",
                        "Track job states such as queued, running, completed, failed and cancelled.",
                        "Provide a dashboard showing queue depth, job status and execution history.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "A reliable queue that recovers from partial failures, handles real workloads and proves its behavior under fault injection and load.",
                    "checks": [
                        "Implement worker heartbeats and visibility timeouts to detect abandoned jobs.",
                        "Reclaim jobs when workers crash or lose their leases.",
                        "Support at-least-once delivery with idempotency keys to prevent duplicate side effects.",
                        "Add job priorities, delayed execution and recurring schedules.",
                        "Support configurable worker concurrency and multiple named queues.",
                        "Provide dead-letter inspection, retry and replay controls.",
                        "Add structured logs, execution metrics and worker health monitoring.",
                        "Build fault-injection tools that terminate workers and simulate database failures.",
                        "Run load tests to measure throughput, queue latency and recovery time.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Backend engineer",
                    "how_it_helps": "You built job persistence, worker coordination, retries, scheduling and execution guarantees.",
                },
                {
                    "role": "Distributed systems engineer",
                    "how_it_helps": "You can explain delivery semantics, worker leases, concurrency control, idempotency and crash recovery.",
                },
                {
                    "role": "DevOps / SRE engineer",
                    "how_it_helps": "Worker monitoring, failure injection, load testing and operational dashboards demonstrate practical reliability engineering.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a PostgreSQL-backed distributed task queue that processed {N} jobs using independent workers, retries and visibility timeouts.",
                    "example": "Built a PostgreSQL-backed distributed task queue that processed 100,000 sample jobs using independent workers, exponential retries and a dead-letter queue.",
                },
                {
                    "bullet": "Implemented at-least-once job delivery with heartbeat-based lease recovery and idempotency protection against duplicate execution.",
                    "example": "",
                },
                {
                    "bullet": "Developed an operator dashboard for monitoring queue depth, worker health, execution history and dead-letter jobs.",
                    "example": "",
                },
                {
                    "bullet": "Load-tested worker failure scenarios and measured {X} recovery time while maintaining job durability.",
                    "example": "",
                },
            ],
            "interview_points": [
                {
                    "question": "Why does the queue provide at-least-once delivery instead of exactly-once delivery?",
                    "answer": "A worker can complete a job's side effect and crash before acknowledging success. The queue cannot always know whether the operation completed, so it may deliver the job again. At-least-once delivery accepts this possibility and relies on idempotent handlers to make repeated execution safe.",
                },
                {
                    "question": "How do you prevent two workers from claiming the same job?",
                    "answer": "Use PostgreSQL transactions and row-level locking. A worker claims available jobs using FOR UPDATE SKIP LOCKED, updates their lease information and commits the transaction. Other workers skip rows that are already locked.",
                },
                {
                    "question": "How do you detect crashed workers?",
                    "answer": "Workers periodically send heartbeats while processing jobs. Each claimed job has a lease expiry time. If a worker stops renewing its lease, the job becomes eligible for reclamation by another worker.",
                },
                {
                    "question": "What happens when a job repeatedly fails?",
                    "answer": "The queue retries it according to a configured policy, usually exponential backoff with jitter. After the maximum number of attempts, it moves to the dead-letter queue with its error history and payload preserved. An operator can inspect the failure and replay it after fixing the underlying issue.",
                },
                {
                    "question": "How do you prevent duplicate side effects?",
                    "answer": "Each job or logical operation has an idempotency key. The handler records successful execution against that key and checks it before repeating an operation. For database operations, this can be enforced using unique constraints and transactions. External APIs require their own idempotency support or a carefully designed outbox or reconciliation strategy.",
                },
            ],
            "differentiators": [
                "A PostgreSQL-backed queue that uses row-level locking instead of adding Redis or Kafka for appearance.",
                "At-least-once delivery with heartbeat leases and idempotent handlers, proven under fault injection.",
                "An operator dashboard with dead-letter replay and worker health, not just queue counts.",
                "Load-test numbers for throughput, queue latency and recovery time after worker loss.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-013",
        title="Satellite Pass Predictor & Sky Tracker",
        summary=(
            "Knowing when a satellite passes overhead doesn't mean you can see "
            "it. Visibility depends on the observer's location, sky brightness, "
            "satellite altitude, and illumination by the Sun.\n\n"
            "Build an interactive platform to track the ISS and other bright "
            "satellites, predict upcoming passes, and explore their movement "
            "across the sky.\n\n"
            "Users choose a location, browse satellites, and view passes with "
            "rise time, maximum elevation, direction, and visibility. SGP4 and "
            "public TLE data calculate positions and determine whether a pass "
            "is likely visible.\n\n"
            "Show positions and ground tracks on a 3D globe and a sky chart "
            "with the path to follow. Users can save satellites, set alerts, "
            "and revisit predictions; cache orbital data, show its freshness, "
            "and state prediction limits."
        ),
        who_affected=(
            "Astronomy enthusiasts planning observations, educators and "
            "students exploring orbital motion, satellite observers tracking "
            "the ISS and other bright satellites, and developers working with "
            "orbital propagation, coordinate systems, and geospatial "
            "visualization."
        ),
        why_matters=(
            "A satellite can pass overhead while the sky is too bright or the "
            "satellite is in Earth's shadow, so a tracker that lists every "
            "pass without checking visibility sends observers out to see "
            "nothing."
        ),
        field="web-dev",
        domain="other",
        difficulty="intermediate",
        est_hours=90,
        tech_tags=[
            "typescript",
            "react",
            "three.js",
            "react-three-fiber",
            "satellite.js",
            "sgp4",
            "tle",
            "fastapi",
            "postgresql",
            "redis",
            "celery",
            "weather-api",
            "pytest",
            "vitest",
            "cloudflare-pages",
        ],
        datasets=[{"name": "CelesTrak public TLE feeds", "url": "https://celestrak.org/"}],
        approaches=[
            "Track the ISS and other bright satellites using public TLE data.",
            "Use SGP4 to predict passes for the next 24 hours from the observer's location.",
            "Check observer darkness and satellite illumination to decide whether a pass is visible.",
            "Show ground tracks on a 3D globe and the pass path on a sky chart.",
            "Cache orbital data, expose its age, and alert users before a good pass.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text=(
            "Build a satellite tracking platform with SGP4 pass prediction, "
            "visibility checks, a 3D globe, a sky chart, saved locations and "
            "observation alerts."
        ),
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Track bright satellites from a chosen location and predict the next 24 hours of passes with visibility conditions.",
                    "checks": [
                        "Track the ISS and a selection of other bright satellites using public TLE data.",
                        "Allow users to select their location using geolocation or manual coordinates.",
                        "Calculate upcoming satellite passes for the next 24 hours using SGP4.",
                        "Display rise time, maximum elevation, direction, and pass duration.",
                        "Determine visibility using observer darkness and satellite illumination.",
                        "Show satellite ground tracks on a 3D globe.",
                        "Display pass trajectories on a sky chart with cardinal directions.",
                        "Show TLE freshness and warnings for outdated orbital data.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "A complete observation platform with live synchronized views, personal alerts, weather context, and predictions checked against reference data.",
                    "checks": [
                        "Support multiple satellite categories with searchable satellite catalogs.",
                        "Add live satellite tracking with synchronized globe and sky-chart views.",
                        "Build a personalized observation dashboard with favourite satellites and saved locations.",
                        "Implement configurable alerts for upcoming visible passes.",
                        "Add weather and cloud-cover information to help users assess observation conditions.",
                        "Display orbital details such as inclination, altitude, velocity, and orbital period.",
                        "Provide historical pass records and prediction comparisons.",
                        "Add user accounts, saved observation preferences, and shareable tracking pages.",
                        "Compare predicted pass times against independent published predictions and display accuracy differences.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack Engineer",
                    "how_it_helps": "Built satellite data APIs, user accounts, prediction history, caching, and alert management.",
                },
                {
                    "role": "Geospatial Engineer",
                    "how_it_helps": "Worked with coordinate transformations, orbital positions, ground tracks, and observer-relative calculations.",
                },
                {
                    "role": "Scientific Software Engineer",
                    "how_it_helps": "Implemented SGP4 propagation, visibility calculations, and prediction validation against reference data.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a satellite tracking platform using SGP4 to predict {N} satellite passes with visibility calculations.",
                    "example": "Built a satellite tracking platform using SGP4 to predict ISS and satellite passes based on observer location, solar altitude, and satellite illumination.",
                },
                {
                    "bullet": "Developed interactive 3D globe and sky-chart visualizations displaying satellite positions and orbital paths.",
                    "example": "",
                },
                {
                    "bullet": "Implemented TLE data caching, reducing unnecessary external requests while tracking orbital data freshness.",
                    "example": "",
                },
                {
                    "bullet": "Built a prediction engine that calculates rise time, maximum elevation, azimuth, and pass duration.",
                    "example": "",
                },
                {
                    "bullet": "Developed user accounts, favourite satellite tracking, saved observation locations, and configurable pass alerts.",
                    "example": "",
                },
                {
                    "bullet": "Validated prediction accuracy against {N} reference passes and documented calculation differences.",
                    "example": "",
                },
            ],
            "interview_points": [
                {
                    "question": "Why isn't every overhead satellite pass visible?",
                    "answer": "A satellite must be above the observer's horizon, the sky must be sufficiently dark, and the satellite must be illuminated by sunlight. A satellite can pass overhead during daylight or enter Earth's shadow. I calculate these conditions before marking a pass as visible.",
                },
                {
                    "question": "Why did you use SGP4?",
                    "answer": "SGP4 is a standard orbital propagation model designed to calculate satellite positions using TLE orbital elements. It provides the foundation for predicting satellite movement over a selected time period.",
                },
                {
                    "question": "Why run orbital calculations in the browser?",
                    "answer": "The calculations are relatively lightweight and can run locally without requiring a server request for every position update. I use a Web Worker to keep computation separate from rendering and cache the orbital elements.",
                },
                {
                    "question": "How do you handle outdated TLE data?",
                    "answer": "Every orbital element set is stored with its retrieval timestamp. The application checks its age, refreshes it when necessary, and warns users when predictions rely on older data.",
                },
                {
                    "question": "How did you validate prediction accuracy?",
                    "answer": "I compared predicted rise times, maximum elevations, and pass directions against independent published predictions. I also tested coordinate transformations, time calculations, and edge cases.",
                },
            ],
            "differentiators": [
                "SGP4 propagation with real visibility logic instead of a list of overhead passes.",
                "Synchronized 3D globe and sky-chart views of the same predicted pass.",
                "Predictions validated against reference passes, with TLE freshness shown in the UI.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-014",
        title="Mission Trajectory Playground",
        summary=(
            "Build a physics sandbox for planning spacecraft transfers between "
            "orbits. A user chooses a start and target orbit, compares Hohmann "
            "and bi-elliptic transfers, and sees the delta-v required for each "
            "burn. Then watch the trajectory run through a numerical integrator "
            "instead of a canned animation.\n\n"
            "Keep the orbital mechanics and the simulation separate. Compute "
            "transfer burns analytically, then propagate the resulting state "
            "with RK4 under point-mass gravity. Run the heavy integration in a "
            "Web Worker so the interface stays responsive, and show step size, "
            "energy error and elapsed simulated time.\n\n"
            "Validate against real positions from JPL Horizons for a simple "
            "case, and let the user try one gravity assist. The resume signal is "
            "that you can connect numerical methods, performance and validation "
            "in a browser app."
        ),
        who_affected="Students, space enthusiasts and educators exploring orbital mechanics and mission design.",
        why_matters="A visible trajectory that ignores integration error teaches the wrong lesson; validation and error display make the sandbox trustworthy.",
        field="web-dev",
        domain="other",
        difficulty="advanced",
        est_hours=150,
        tech_tags=["typescript", "physics", "rk4", "web-workers", "threejs", "validation"],
        datasets=[{"name": "JPL Horizons reference positions", "url": "https://ssd.jpl.nasa.gov/horizons/"}],
        approaches=[
            "Compute Hohmann and bi-elliptic transfer delta-v analytically.",
            "Propagate the state with RK4 under point-mass gravity in a Web Worker.",
            "Show step size, energy drift and simulated time next to the trajectory.",
            "Validate a simple case against JPL Horizons and add one gravity-assist scenario.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a browser mission trajectory sandbox that compares transfer burns, integrates the trajectory with RK4 and validates results against JPL Horizons.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A user compares Hohmann and bi-elliptic delta-v for two circular orbits and sees the simulated transfer.",
                    "checks": [
                        "The app computes delta-v for both transfer types from the chosen orbits.",
                        "The transfer trajectory animates from the integrated state, not a fixed path.",
                        "The user can change the start and target orbit radii and see the result update.",
                        "A clear label explains units and assumptions.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The simulation runs smoothly in a worker, shows integration error and matches a JPL Horizons reference case.",
                    "checks": [
                        "RK4 runs in a Web Worker with a visible step size and simulated time.",
                        "Energy error or another integration diagnostic is shown to the user.",
                        "A validation case compares positions with JPL Horizons within a stated tolerance.",
                        "One gravity-assist scenario changes the trajectory in a way the user can inspect.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "You built a responsive simulation UI around real numerical work."},
                {"role": "Full-stack engineer", "how_it_helps": "The project combines client-side computation, data validation and a complete interface."},
                {"role": "Scientific software engineer", "how_it_helps": "You can explain integrators, error and validation against an external reference."},
                {"role": "Game / graphics engineer", "how_it_helps": "Trajectory rendering, camera controls and worker-driven updates are practical graphics work."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a mission trajectory sandbox that compared Hohmann and bi-elliptic delta-v and integrated transfers with RK4 in a Web Worker.",
                    "example": "Built a mission trajectory sandbox that compared Hohmann and bi-elliptic delta-v and integrated each transfer with RK4 in a Web Worker without blocking the UI.",
                },
                {
                    "bullet": "Validated simulated positions against JPL Horizons and surfaced integration error instead of hiding it.",
                    "example": "Validated a reference trajectory against JPL Horizons within a stated tolerance and displayed energy drift so users could judge the simulation.",
                },
                {
                    "bullet": "Added an inspectable gravity-assist scenario on top of the transfer planner.",
                    "example": "Added a gravity-assist scenario that changed the trajectory and let users inspect the pre- and post-assist orbital elements.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why use RK4 instead of a simple Euler step?",
                    "answer": "Euler accumulates error quickly in orbital motion, which shows up as drift in energy and position. RK4 gives much better accuracy for the same rough step size. I still display error because numerical integration is an approximation, not truth.",
                },
                {
                    "question": "Why run the simulation in a Web Worker?",
                    "answer": "Integration and rendering compete for the main thread. A worker keeps the interface responsive while the state propagates. The worker sends position samples or state updates, and the UI renders them.",
                },
                {
                    "question": "How did you validate the physics?",
                    "answer": "I used a simple case with known inputs, compared positions against JPL Horizons over a fixed interval, and stated the tolerance. I also checked energy behavior and made the assumptions visible in the UI.",
                },
            ],
            "differentiators": [
                "A real integrator with visible error, not a canned animation.",
                "Validation against an external reference source.",
                "Worker-based simulation that keeps the UI responsive.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-015",
        title="Molecule Explorer & Drug-Likeness Checker",
        summary=(
            "Build a browser tool where a user types or draws a molecule, sees it "
            "in 3D, and gets properties computed locally: molecular weight, logP, "
            "hydrogen-bond donors and acceptors, and a Lipinski rule-of-five "
            "verdict explained in plain language.\n\n"
            "Use a real cheminformatics library in the browser rather than a "
            "hand-written property table. Accept SMILES and compound names, fetch "
            "structures from PubChem when needed, and respect its rate limits. "
            "Load the large chemistry bundle lazily so the first page stays fast.\n\n"
            "Add substructure search over a small library and a side-by-side "
            "comparison of two molecules. Keep the educational disclaimer visible "
            "and explain each rule instead of only showing pass or fail. The "
            "resume signal is that you integrated a heavy scientific library into "
            "a usable web interface."
        ),
        who_affected="Chemistry students, educators and early-stage researchers checking basic drug-likeness properties.",
        why_matters="Property calculations are easy to get subtly wrong; a transparent, library-backed explorer teaches the rules and shows its assumptions.",
        field="web-dev",
        domain="healthcare",
        difficulty="intermediate",
        est_hours=80,
        tech_tags=["typescript", "rdkit-js", "3dmol", "cheminformatics", "pubchem", "lazy-loading"],
        datasets=[{"name": "PubChem compound structures", "url": "https://pubchem.ncbi.nlm.nih.gov/"}],
        approaches=[
            "Parse SMILES or resolve a compound name through PubChem, then render the molecule in 3D.",
            "Compute weight, logP, donors, acceptors and Lipinski checks with a real chemistry library.",
            "Load the heavy chemistry bundle lazily and cache resolved structures.",
            "Add substructure search and a two-molecule comparison with plain-language explanations.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a browser molecule explorer with local drug-likeness calculations, 3D rendering, PubChem lookup, substructure search and comparison.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A SMILES string renders in 3D and shows the five Lipinski properties with a clear verdict.",
                    "checks": [
                        "The app parses a valid SMILES string and renders a 3D structure.",
                        "Molecular weight, logP, donors and acceptors are computed locally.",
                        "The Lipinski verdict explains which rule passed or failed.",
                        "Invalid input produces a useful error instead of an empty viewer.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Name lookup, lazy loading, substructure search and comparison all work without blocking the first page.",
                    "checks": [
                        "Compound names resolve through PubChem with caching and rate-limit handling.",
                        "The chemistry bundle loads only when the explorer is used.",
                        "Substructure search works over a small local library.",
                        "Two molecules can be compared side by side with property differences highlighted.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "You integrated a heavy scientific library into a responsive browser interface."},
                {"role": "Full-stack engineer", "how_it_helps": "PubChem lookup, caching and the local compute path form a complete application."},
                {"role": "Science software engineer", "how_it_helps": "You can explain the property calculations, their limits and the educational scope."},
                {"role": "Web performance engineer", "how_it_helps": "Lazy loading a large chemistry bundle is a concrete performance case study."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a browser molecule explorer with local Lipinski calculations and 3D rendering, cutting first-load JS by {X}% with lazy loading.",
                    "example": "Built a browser molecule explorer with local Lipinski calculations and 3D rendering, cutting initial JavaScript by 40% by loading the chemistry bundle only on demand.",
                },
                {
                    "bullet": "Added PubChem name lookup with caching and rate-limit handling for {N} compounds.",
                    "example": "Added PubChem name lookup with caching and rate-limit handling, covering 500 compound lookups without exceeding the public API limits.",
                },
                {
                    "bullet": "Explained each drug-likeness rule in plain language instead of showing a bare pass or fail.",
                    "example": "Explained each Lipinski rule in plain language, so users could see which property failed and why it matters.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why use a chemistry library instead of calculating properties yourself?",
                    "answer": "Lipinski properties have edge cases around aromaticity, protonation and descriptor definitions. A maintained library is more correct than a quick formula. I keep the educational explanation custom, but the numbers come from a tested implementation.",
                },
                {
                    "question": "How did you keep the page fast with a large chemistry bundle?",
                    "answer": "The explorer loads the chemistry and 3D bundles only when the user opens it. The landing page does not import them. I also cache resolved structures so repeat lookups do not refetch or recompute.",
                },
                {
                    "question": "What does the tool not tell the user?",
                    "answer": "It does not predict safety, efficacy or clinical suitability. Lipinski rules are a rough drug-likeness filter, not a medical verdict. The UI says this clearly and keeps the language educational.",
                },
            ],
            "differentiators": [
                "Real cheminformatics in the browser with lazy loading.",
                "Plain-language explanations next to each rule.",
                "PubChem lookup with caching and visible rate-limit handling.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-016",
        title="Sequence Alignment & Gene Finder Lab",
        summary=(
            "Build a teaching lab for DNA and protein sequences. A user pastes a "
            "sequence, runs Needleman-Wunsch or Smith-Waterman, and watches the "
            "scoring matrix fill step by step. Then trace back the best alignment "
            "and change gap or substitution scores to see the result shift.\n\n"
            "Implement the algorithms yourself; the visualization is the point. "
            "Keep the matrix and traceback separate from the UI so both global and "
            "local alignment share the same tested core. Add an open-reading-frame "
            "finder, codon translation and a restriction-site map on the same "
            "sequence input.\n\n"
            "Fetch real sequences from NCBI or UniProt with rate-limit handling, "
            "and cache them. The resume signal is that you can make a dynamic "
            "programming algorithm understandable without hiding the computation "
            "behind a library call."
        ),
        who_affected="Biology students, educators and developers learning sequence algorithms.",
        why_matters="Alignment is central to bioinformatics; an interactive traceback makes the scoring choices and their consequences visible.",
        field="web-dev",
        domain="education",
        difficulty="intermediate",
        est_hours=90,
        tech_tags=["typescript", "bioinformatics", "dynamic-programming", "ncbi-api", "visualization", "caching"],
        datasets=[{"name": "NCBI and UniProt public sequences", "url": "https://www.ncbi.nlm.nih.gov/"}],
        approaches=[
            "Implement global and local alignment with a shared matrix and traceback core.",
            "Animate matrix filling and traceback without blocking the interface.",
            "Add ORF finding, codon translation and restriction-site mapping.",
            "Fetch and cache sequences from public sources with rate-limit handling.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build an interactive sequence alignment lab with step-by-step matrix filling, traceback, ORF finding, translation and public sequence lookup.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Two sequences run global alignment, show the score and render the aligned result with matches highlighted.",
                    "checks": [
                        "Needleman-Wunsch returns the correct score for a small test pair.",
                        "The traceback produces an alignment with gaps and matches.",
                        "The user can change gap and mismatch scores and rerun.",
                        "Invalid nucleotides or proteins produce a clear error.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The matrix fills step by step, local alignment shares the core, and the lab adds ORF, translation and restriction views.",
                    "checks": [
                        "Matrix filling animates without freezing the page.",
                        "Smith-Waterman and Needleman-Wunsch share one tested alignment core.",
                        "ORF finding, translation and restriction-site mapping work on the same input.",
                        "A fetched NCBI or UniProt sequence is cached and displayed with its source.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "The step-by-step matrix and traceback show advanced state and visualization work."},
                {"role": "Full-stack engineer", "how_it_helps": "You built the algorithm core, public data lookup and the teaching interface."},
                {"role": "Bioinformatics engineer", "how_it_helps": "Alignment, translation and ORF logic are directly relevant domain skills."},
                {"role": "Software engineer / educator", "how_it_helps": "You can explain a dynamic program and make its intermediate state visible."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built an interactive sequence alignment lab covering global and local alignment with step-by-step matrix traceback.",
                    "example": "Built an interactive sequence alignment lab covering Needleman-Wunsch and Smith-Waterman, with step-by-step matrix filling and traceback for both.",
                },
                {
                    "bullet": "Shared one tested alignment core across two algorithms and added ORF, translation and restriction-site views.",
                    "example": "Shared one tested alignment core across global and local modes, then added ORF finding, codon translation and restriction-site mapping on the same sequence input.",
                },
                {
                    "bullet": "Added cached NCBI and UniProt lookup so real sequences load without repeated API calls.",
                    "example": "Added cached NCBI and UniProt lookup, so a demo sequence loaded once and could be reused without hitting public API limits.",
                },
            ],
            "interview_points": [
                {
                    "question": "What is the difference between global and local alignment?",
                    "answer": "Global alignment forces the full sequences to align end to end. Local alignment finds the best-scoring substring pair and resets negative scores to zero. They share the matrix and traceback structure but differ in initialization and where traceback starts.",
                },
                {
                    "question": "How did you keep the matrix animation responsive?",
                    "answer": "I compute the matrix in small batches and render updates between batches instead of blocking on the full computation. For larger inputs, I use a worker or a step control so the user can advance the fill deliberately.",
                },
                {
                    "question": "How did you test the alignment code?",
                    "answer": "I used small hand-checked pairs, known textbook cases and edge cases such as empty input, all mismatches and repeated bases. I compared scores and traceback output, not only whether an alignment was returned.",
                },
            ],
            "differentiators": [
                "A visible dynamic-programming traceback, not a black-box alignment result.",
                "One shared core for global and local alignment.",
                "Public sequence lookup with caching and source display.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-017",
        title="EpidemicLab – Interactive Disease Spread Simulator",
        summary=(
            "An interactive platform to simulate disease outbreaks, experiment "
            "with public-health interventions, and compare how different contact "
            "networks affect the spread of an infection.\n\n"
            "Disease outbreaks don't spread uniformly through a population. "
            "People interact through households, schools, workplaces, and other "
            "social settings. These connections influence how quickly an "
            "infection spreads and how effective different interventions can "
            "be.\n\n"
            "Build an interactive epidemic simulation platform that allows users "
            "to create synthetic populations, model disease transmission, and "
            "experiment with interventions such as vaccination, masking, and "
            "temporary school closures.\n\n"
            "Users should be able to configure disease parameters, run "
            "simulations, pause or modify experiments, and compare multiple "
            "scenarios against a traditional SIR model. The platform should "
            "visualize infection trends, peak cases, recovery rates, and other "
            "important metrics through interactive charts.\n\n"
            "Users should also be able to save experiments, revisit previous "
            "simulations, and share their results with others. The platform "
            "should make its assumptions, model limitations, and uncertainty "
            "visible. It is an educational and research-oriented simulation "
            "tool, not a medical decision system or an outbreak forecasting "
            "service."
        ),
        who_affected=(
            "Students and researchers experimenting with epidemic models, "
            "educators demonstrating how population structure and interventions "
            "shape outbreaks, public-health analysts exploring hypothetical "
            "scenarios, and developers working with graph-based simulation and "
            "interactive data visualization."
        ),
        why_matters=(
            "Outbreaks spread through unequal contact networks, not a single "
            "mixed population, so an interactive model makes the effect of "
            "structure, timing and uncertainty visible instead of hiding it "
            "behind one forecast."
        ),
        field="web-dev",
        domain="healthcare",
        difficulty="advanced",
        est_hours=120,
        tech_tags=[
            "typescript",
            "react",
            "tailwind-css",
            "web-workers",
            "graphology",
            "cytoscape-js",
            "recharts",
            "fastapi",
            "postgresql",
            "numpy",
            "pandas",
            "scipy",
            "pytest",
            "vitest",
        ],
        datasets=[{"name": "Synthetic contact networks and public case-count samples", "url": None}],
        approaches=[
            "Define the core entities, generate a synthetic population with households, schools and workplaces, and document the contact assumptions.",
            "Implement a seeded daily simulation engine with SIR and SEIR states, and run it in a Web Worker so the interface stays responsive.",
            "Build an interactive dashboard for population and disease parameters, simulation controls, epidemic curves and contact-network visualization.",
            "Add configurable vaccination, masking and school closure, then compare scenarios against a baseline and a classic SIR run.",
            "Import public case-count data, validate it, align it with simulation days and add a basic parameter-fitting view with uncertainty.",
            "Add accounts, saved experiments, history and public share links backed by relational storage for configurations and result summaries.",
            "Test state transitions, reproducibility and performance, then deploy with sample experiments and documented assumptions.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build an interactive network-based epidemic simulator with configurable interventions, a SIR comparison, live controls, scenario comparison, case-count fitting and shareable saved experiments.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A user can configure a population, run an epidemic simulation, and compare the results of different interventions.",
                    "checks": [
                        "Generate synthetic populations containing households, schools, and workplaces.",
                        "Model disease transmission using a contact network rather than a single mixed population.",
                        "Implement infection states such as susceptible, exposed, infectious, and recovered.",
                        "Allow users to configure transmission probability, incubation period, recovery time, and initial infected population.",
                        "Run simulations with daily updates and display the results through epidemic curves.",
                        "Add vaccination, masking, and school closure as configurable interventions.",
                        "Include a classic SIR model for comparison.",
                        "Display model assumptions and clearly state that results are simulations, not forecasts.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Build a complete platform where users can create, save, compare, and share simulation experiments.",
                    "checks": [
                        "Custom population builder: Configure population size, household distribution, school sizes, workplace sizes, and contact patterns.",
                        "Multiple disease models: Support SIR and SEIR models with configurable parameters.",
                        "Advanced interventions: Combine vaccination, masking, school closures, and isolation with configurable effectiveness and timing.",
                        "Live simulation controls: Pause, resume, step through individual days, reset, and modify parameters during execution.",
                        "Scenario comparison: Run multiple experiments side by side and compare peak infections, total infections, recovery rates, and outbreak duration.",
                        "Network visualization: Display the contact graph and highlight infection transmission paths.",
                        "Data fitting: Import a public case-count dataset and compare observed data against simulated results.",
                        "Uncertainty analysis: Run simulations with different random seeds and parameter values to show a range of possible outcomes.",
                        "User accounts and saved experiments: Store configurations, simulation results, and experiment history.",
                        "Shareable reports: Generate a public link or downloadable report containing the configuration, charts, and results of an experiment.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Full-stack Engineer", "how_it_helps": "Developed user accounts, experiment management, simulation APIs, and persistent result storage. Connected a browser-based simulation engine with backend services and a relational database."},
                {"role": "Backend Engineer", "how_it_helps": "Designed APIs for experiment management, dataset uploads, and simulation result storage. Implemented validation, experiment versioning, and background processing, and modelled users, configurations and simulation results."},
                {"role": "Data / Scientific Software Engineer", "how_it_helps": "Implemented graph-based disease transmission models and statistical comparisons. Worked with stochastic simulations, reproducible random seeds, parameter estimation, and uncertainty visualization."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Developed a network-based epidemic simulator supporting {N} population settings and disease transmission models.",
                    "example": "Developed a network-based epidemic simulator with household, school, and workplace contact structures using SIR and SEIR models.",
                },
                {
                    "bullet": "Implemented {N} configurable interventions and compared their effects against baseline simulations.",
                    "example": "Implemented vaccination, masking, and school closure scenarios with configurable coverage, effectiveness, and intervention timing.",
                },
                {
                    "bullet": "Optimized simulation execution using Web Workers, processing {N} simulated individuals without blocking the frontend.",
                    "example": "Moved simulation execution to Web Workers, allowing interactive controls and chart updates during large simulation runs.",
                },
                {
                    "bullet": "Built a scenario comparison dashboard displaying {N} epidemiological metrics across multiple experiments.",
                    "example": "Built a comparison dashboard displaying peak infections, cumulative cases, recovery trends, and outbreak duration across simulation scenarios.",
                },
                {
                    "bullet": "Implemented persistent experiment management with {N} saved simulations and shareable result reports.",
                    "example": "Developed experiment management APIs and PostgreSQL storage for simulation configurations, results, and historical comparisons.",
                },
                {
                    "bullet": "Added uncertainty analysis using {N} repeated simulation runs and compared model output against public case-count datasets.",
                    "example": "Implemented repeated stochastic simulations with fixed and variable random seeds to visualize outcome ranges and model uncertainty.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why did you use contact networks instead of a traditional SIR model?",
                    "answer": "A traditional SIR model treats the population as a relatively mixed group. However, people interact through different settings such as households, schools, and workplaces. A contact network represents these relationships explicitly. This makes it possible to study how clusters, connections, and targeted interventions influence disease transmission.",
                },
                {
                    "question": "How does your simulation engine work?",
                    "answer": "The engine generates a synthetic population and its contact relationships. Each individual has an infection state, and the simulation advances in daily steps. During each step, the engine checks contacts between infectious and susceptible individuals, calculates transmission probabilities, and updates infection states based on the configured disease parameters. The simulation runs in a Web Worker, keeping the main interface responsive.",
                },
                {
                    "question": "How do you make simulation results reproducible?",
                    "answer": "I use a seeded random number generator. Given the same population structure, parameters, interventions, and random seed, the simulation can reproduce the same results. This is useful when comparing two scenarios because it helps separate the effect of changing an intervention from random variation.",
                },
                {
                    "question": "How do you compare two intervention strategies fairly?",
                    "answer": "I use the same initial population, contact network, disease parameters, and random seed for both scenarios. Then I change only the intervention being tested. For more reliable comparisons, I also run multiple simulations with different seeds and compare their distributions rather than relying on a single run.",
                },
                {
                    "question": "Why does the application need a backend if simulations run in the browser?",
                    "answer": "The simulation engine can run locally in a Web Worker, but the backend handles user accounts, saved experiments, dataset metadata, and sharing. This separation keeps computation independent from persistence and allows users to revisit their experiments without rerunning everything.",
                },
                {
                    "question": "How do you handle uncertainty in the results?",
                    "answer": "Disease transmission is stochastic, so different runs can produce different outcomes even with identical parameters. I run the same configuration multiple times with different random seeds and display the resulting range of outcomes. When fitting to public case-count data, I also show the limitations of the dataset and the assumptions used.",
                },
            ],
            "differentiators": [
                "A synthetic contact network with visible population structure, not a single pooled SIR curve.",
                "Live pause, step and parameter changes in a Web Worker, so experiments stay interactive during long runs.",
                "Reproducible seeded runs with uncertainty ranges, saved experiment history and shareable reports.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-018",
        title="Quantum Tunneling Lab",
        summary=(
            "Build an interactive solver for the one-dimensional time-dependent "
            "Schrodinger equation. A user draws a potential barrier or well, "
            "launches a wave packet and watches it tunnel, reflect and interfere. "
            "Compare the measured transmission with the analytic result for a "
            "rectangular barrier.\n\n"
            "The numerical solver is the product. Use a stable scheme, keep the "
            "grid and time step visible, and run the heavy computation in "
            "WebAssembly or on the GPU so the animation stays smooth. Show the "
            "probability density and the real and imaginary parts of the wave "
            "function rather than only a decorative line.\n\n"
            "Add a validation panel with the analytic transmission for a simple "
            "barrier and a note when the numerical result falls outside tolerance. "
            "The resume signal is that you can combine numerical PDE work, "
            "performance and a teaching interface."
        ),
        who_affected="Physics students, educators and anyone learning quantum tunneling through visual experiments.",
        why_matters="Tunneling is hard to build intuition for; an interactive solver with a known-answer check makes the approximation and its limits visible.",
        field="web-dev",
        domain="other",
        difficulty="advanced",
        est_hours=160,
        tech_tags=["typescript", "wasm", "numerical-pde", "webgl", "physics", "visualization"],
        datasets=[{"name": "Analytic rectangular-barrier reference values", "url": None}],
        approaches=[
            "Implement a stable 1D time-dependent Schrodinger solver on a configurable grid.",
            "Render probability density and wave-function components in real time.",
            "Run the compute-heavy solver in WebAssembly or on the GPU.",
            "Compare transmission with the analytic rectangular-barrier result and show tolerance.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build an interactive 1D quantum tunneling lab with a numerical Schrodinger solver, live wave-packet visualization and analytic validation.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A wave packet hits a rectangular barrier, and the user sees reflection and transmission on screen.",
                    "checks": [
                        "The solver evolves a Gaussian wave packet on a fixed grid.",
                        "The UI draws probability density and the barrier over time.",
                        "The user can change barrier height or width and rerun.",
                        "The simulation does not blow up for the supported parameter range.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The solver stays smooth under real-time compute, and measured transmission is checked against the analytic result.",
                    "checks": [
                        "WebAssembly or GPU compute keeps the animation responsive at the chosen grid size.",
                        "The UI shows grid spacing, time step and total probability as diagnostics.",
                        "Measured transmission is compared with the analytic rectangular-barrier value.",
                        "A warning appears when the numerical result falls outside the stated tolerance.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "You built a real-time scientific visualization with performance constraints."},
                {"role": "Web performance engineer", "how_it_helps": "WASM or GPU compute for a numerical solver is a strong performance story."},
                {"role": "Scientific software engineer", "how_it_helps": "You can discuss numerical stability, validation and approximation limits."},
                {"role": "Graphics engineer", "how_it_helps": "Rendering a live wave field requires practical GPU and animation work."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built an interactive 1D Schrodinger solver that kept a {N}x{N} grid running smoothly with WebAssembly compute.",
                    "example": "Built an interactive 1D Schrodinger solver that kept a 2,048-point grid running smoothly by moving the time step into WebAssembly.",
                },
                {
                    "bullet": "Validated simulated transmission against the analytic barrier result and warned when error exceeded tolerance.",
                    "example": "Validated simulated transmission against the analytic rectangular-barrier result and warned users when error exceeded the stated tolerance.",
                },
                {
                    "bullet": "Visualized probability density and wave-function components in real time instead of a canned animation.",
                    "example": "Visualized probability density plus the real and imaginary components in real time, so users could see interference and reflection as they happened.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why is numerical stability the main challenge?",
                    "answer": "A bad time step or spatial discretization makes the wave function grow without bound. I chose a stable scheme for the supported parameter range and show grid spacing, time step and total probability so users can see when the simulation is no longer trustworthy.",
                },
                {
                    "question": "Why move the solver to WebAssembly or the GPU?",
                    "answer": "The time loop updates every grid point on every step, which is too slow in plain JavaScript for smooth animation. WASM or GPU compute keeps the frame rate usable while preserving the same numerical model.",
                },
                {
                    "question": "How do you know the simulation is correct?",
                    "answer": "For a rectangular barrier, I compare measured transmission with the analytic result. I also check total probability stays near one and test a free-particle case. The validation panel states the tolerance instead of implying exact agreement.",
                },
            ],
            "differentiators": [
                "A real numerical PDE solver, not a scripted animation.",
                "Analytic validation and visible error tolerance.",
                "WASM or GPU compute for smooth real-time output.",
            ],
        },
    ),

    dict(
        source_id="manabi-web-resume-019",
        title="Build Your Own React",
        summary=(
            "Write a small React-like library from scratch: element creation, a "
            "virtual DOM, diffing, a reconciler, function components, state and "
            "effect hooks, an event system and keyed list updates. Then build a "
            "demo app with your library and benchmark it against real React.\n\n"
            "Keep the API intentionally small and document the differences from "
            "React. The learning is in the update path: how a state change "
            "schedules work, how the reconciler matches old and new trees, why "
            "keys matter, and how effects are cleaned up. Write tests for each "
            "piece before composing them.\n\n"
            "Add a short write-up or visual debugger that shows the work loop and "
            "the diff for a list update. The resume signal is deep understanding "
            "of UI libraries, not a claim that your version replaces React."
        ),
        who_affected="Frontend engineers preparing for interviews and developers who want to understand how UI libraries work.",
        why_matters="Most frontend bugs come from state, reconciliation and effect timing; rebuilding the core makes those concepts concrete.",
        field="web-dev",
        domain="developer-tools",
        difficulty="advanced",
        est_hours=140,
        tech_tags=["typescript", "virtual-dom", "reconciliation", "hooks", "benchmarking", "testing"],
        datasets=[{"name": "Synthetic render and list-update benchmarks", "url": None}],
        approaches=[
            "Implement element creation, virtual nodes and a reconciler with keyed children.",
            "Add function components plus state and effect hooks with a small scheduler.",
            "Build a demo app and test each layer independently.",
            "Benchmark render and list updates against React and document the differences.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Build a small React-like library with virtual DOM diffing, a reconciler, function components, hooks and keyed updates, then test and benchmark it.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A demo app renders components, updates state and handles a keyed list without breaking.",
                    "checks": [
                        "Element creation and rendering produce the expected DOM.",
                        "A state update rerenders only the affected component subtree.",
                        "Keyed list reordering preserves component state.",
                        "The library has tests for rendering and updates.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Hooks, effects and a scheduler work together, and a benchmark plus write-up explain the trade-offs.",
                    "checks": [
                        "State and effect hooks run in a defined order with cleanup between renders.",
                        "The reconciler handles insertions, removals, moves and keyed updates.",
                        "A demo app exercises forms, effects and list updates end to end.",
                        "A benchmark compares render and update time with React, and a write-up explains the differences.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Frontend engineer", "how_it_helps": "You can explain rendering, reconciliation and hook semantics from implementation experience."},
                {"role": "UI platform engineer", "how_it_helps": "A small renderer and scheduler are the core of UI platform work."},
                {"role": "Full-stack engineer", "how_it_helps": "The project shows deep client-side architecture and test discipline."},
                {"role": "Interview candidate", "how_it_helps": "It gives you a concrete story for virtual DOM, keys and effect timing questions."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a React-like library with virtual DOM diffing, a reconciler, hooks and keyed updates, plus a demo app.",
                    "example": "Built a React-like library with virtual DOM diffing, a reconciler, state and effect hooks and keyed list updates, then used it to build a small demo app.",
                },
                {
                    "bullet": "Benchmarked render and list-update performance against React and documented where the small implementation diverges.",
                    "example": "Benchmarked render and list-update performance against React and documented where the simpler reconciler diverged on large keyed lists.",
                },
                {
                    "bullet": "Added tests for each layer, including keyed moves and effect cleanup, before composing the library.",
                    "example": "Added tests for rendering, keyed moves and effect cleanup before composing the library, so regressions were caught at the layer that caused them.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why do keys matter in a list?",
                    "answer": "Keys tell the reconciler which old node matches which new node. Without stable keys, a reorder can look like a series of content updates and lose component state. I test insertions, removals and moves explicitly.",
                },
                {
                    "question": "How do effects run after a render?",
                    "answer": "The render phase builds the new tree. After commit, the scheduler runs pending effects and cleans up previous effects first. Dependencies decide whether an effect reruns. The order is defined, and cleanup is not optional.",
                },
                {
                    "question": "What did you learn by rebuilding React?",
                    "answer": "Most of the complexity is in scheduling and reconciliation, not JSX. Keys, batching and effect cleanup are not details; they decide whether updates preserve state and whether components behave predictably.",
                },
            ],
            "differentiators": [
                "A working reconciler with keyed updates, not just a render function.",
                "Hook and effect semantics covered by tests.",
                "A benchmark and honest write-up instead of a claim of React parity.",
            ],
        },
    ),
    dict(
        source_id="manabi-web-resume-020",
        title="Build Your Own Git",
        summary=(
            "Implement the core of Git: content-addressed object storage for "
            "blobs, trees and commits with SHA-1 hashing, a staging index, "
            "commit, log, branch and checkout, diff, and a three-way merge with "
            "conflict markers. Then add a web page that draws the commit graph "
            "and shows what each command changes inside the repository.\n\n"
            "The important parts are the object model and the index. A commit "
            "points at a tree; a tree points at blobs and other trees; a branch "
            "is a movable reference to a commit. Keep those invariants clear and "
            "test them by reading repositories created by real Git.\n\n"
            "The merge path should show base, ours and theirs, and write conflict "
            "markers when it cannot merge cleanly. The web view is not decoration: "
            "it makes the graph and object changes inspectable. The resume signal "
            "is that you can explain content-addressable storage and a real "
            "three-way merge."
        ),
        who_affected="Developers learning version-control internals and interviewers who want to see systems reasoning.",
        why_matters="Git is used every day but its object model and merge behavior are often opaque; rebuilding the core makes both concrete.",
        field="web-dev",
        domain="developer-tools",
        difficulty="intermediate",
        est_hours=95,
        tech_tags=["typescript", "git-internals", "sha1", "graph-visualization", "nodejs", "testing"],
        datasets=[{"name": "Repositories created by real Git", "url": None}],
        approaches=[
            "Store blobs, trees and commits as content-addressed objects with SHA-1 hashes.",
            "Implement a staging index plus commit, log, branch and checkout.",
            "Add diff and a three-way merge with explicit conflict markers.",
            "Render the commit graph and object changes in a small web view.",
        ],
        source_name="MANABI Curated",
        source_note="Curated web development resume project idea.",
        original_text="Implement Git object storage, the index, commits, branches, checkout, diff and a three-way merge, with a web view of the commit graph.",
        ai_fields=["field", "domain", "difficulty", "est_hours", "who_affected", "why_matters", "tech_tags"],
        goal="resume",
        resume_kit={
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A repository can stage files, create a commit, show log output and check out a branch.",
                    "checks": [
                        "Blobs, trees and commits are stored with content-derived hashes.",
                        "The index stages additions and changes correctly.",
                        "Commit and log match the expected parent and tree structure.",
                        "Branch checkout restores the working tree for a simple case.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Diff, branch operations and a three-way merge work, and the repository can read real Git objects.",
                    "checks": [
                        "Diff shows added, removed and changed lines between commits.",
                        "A three-way merge writes conflict markers when changes overlap.",
                        "The implementation reads a repository created by real Git.",
                        "A web page draws the commit graph and shows the object changes behind each command.",
                    ],
                },
            ],
            "target_roles": [
                {"role": "Backend engineer", "how_it_helps": "Content-addressed storage, object graphs and merge logic are strong systems fundamentals."},
                {"role": "Full-stack engineer", "how_it_helps": "You built the core engine and a web view that makes it inspectable."},
                {"role": "Developer tools engineer", "how_it_helps": "Git internals and command behavior are directly relevant to tooling work."},
                {"role": "Interview candidate", "how_it_helps": "You can explain hashing, trees, commits and three-way merges with a working example."},
            ],
            "resume_bullets": [
                {
                    "bullet": "Implemented Git-style content-addressed storage, index, commits, branches, checkout and three-way merge.",
                    "example": "Implemented Git-style blob, tree and commit storage with SHA-1 hashing, plus the index, commit, log, branch, checkout and a three-way merge.",
                },
                {
                    "bullet": "Verified compatibility by reading and walking repositories created by real Git.",
                    "example": "Verified the object model by reading and walking real Git repositories, including nested trees and merge commits.",
                },
                {
                    "bullet": "Built a web commit-graph view that showed how each command changed the object store.",
                    "example": "Built a web commit-graph view that showed the object changes behind commit, branch and merge commands instead of only the final log.",
                },
            ],
            "interview_points": [
                {
                    "question": "What makes Git storage content-addressed?",
                    "answer": "Every object is named by a hash of its content. A blob hash identifies file content, a tree hash identifies a directory listing, and a commit hash identifies a snapshot plus metadata. If the content changes, the hash changes, which makes integrity checks natural.",
                },
                {
                    "question": "How does a three-way merge work?",
                    "answer": "It finds a merge base, compares base-to-ours and base-to-theirs, and applies non-overlapping changes. When both sides change the same region differently, it writes conflict markers. A clean merge is not just a diff between the two branch tips.",
                },
                {
                    "question": "Why add a web view to a Git implementation?",
                    "answer": "The object graph is the hard concept. A visual view of commits, parents, trees and branch references makes the implementation inspectable. It also forces the command layer to expose what it actually changed, not just print a log line.",
                },
            ],
            "differentiators": [
                "Compatibility checked against repositories created by real Git.",
                "A real three-way merge with conflict markers.",
                "A web view of the object graph, not only a command-line demo.",
            ],
        },
    ),]

ALL_PROBLEMS.extend(WEB_RESUME_PROJECTS)


for _problem in ALL_PROBLEMS:
    _detail = RESUME_DETAILS.get(_problem["source_id"])
    if _detail is None:
        continue
    _problem["summary"] = (
        f"{_problem['summary'].rstrip()}\n\n{_detail['description']}"
    )
    _problem["resume_kit"]["target_roles"] = _detail["target_roles"]
    _problem["build_guide"] = _detail["build_guide"]

ALL_PROBLEMS = apply_plain_language(ALL_PROBLEMS)

# These briefs remain available to the hackathon and learning tracks, but are
# no longer part of the resume pack.
SHARED_BASE_SOURCE_IDS = {
    "manabi-web-resume-003",
    "manabi-web-resume-008",
    "manabi-web-resume-009",
    "manabi-web-resume-011",
    "manabi-web-resume-013",
    "manabi-web-resume-019",
    "manabi-web-resume-020",
}
SHARED_BASES = [
    problem
    for problem in ALL_PROBLEMS
    if problem["source_id"] in SHARED_BASE_SOURCE_IDS
]
PROBLEMS = [
    problem
    for problem in ALL_PROBLEMS
    if problem["source_id"] not in SHARED_BASE_SOURCE_IDS
]


if __name__ == "__main__":
    import sys

    seed_problems(PROBLEMS, update="--update" in sys.argv)
