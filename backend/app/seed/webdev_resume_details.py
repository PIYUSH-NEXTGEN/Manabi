"""Long-form descriptions, role focus, and build guides for the web-dev resume pack."""

DETAILS = {
    "manabi-web-resume-001": {
        "description": (
            "The complete build adds configurable form templates, resumable "
            "photo uploads, background sync with exponential backoff, an "
            "operation-level sync dashboard and an admin view of workers and "
            "failures. The strongest demo runs in airplane mode, reloads the "
            "app, edits the same record from two profiles, reconnects and merges "
            "both changes without duplicates or data loss."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You handled IndexedDB, service workers, local state, offline forms and conflict-resolution interfaces."},
            {"role": "Full-stack engineer", "how_it_helps": "You designed the sync API, versioned records, idempotency, change history and conflict workflow across client and server."},
            {"role": "Mobile web / PWA engineer", "how_it_helps": "Offline caching, local persistence, background sync, photo uploads and network recovery demonstrate practical PWA engineering."},
            {"role": "Backend engineer", "how_it_helps": "Optimistic concurrency control, sync endpoints, transaction handling and data integrity are meaningful backend challenges."},
        ],
        "build_guide": [
            {
                "title": "Design the record model and offline application shell",
                "summary": "Start by deciding what must survive when the network disappears.",
                "steps": [
                    "Define a form schema supporting text, number, date, photograph and GPS fields.",
                    "Define record versions, change events and synchronization states before implementing the sync engine.",
                    "Create IndexedDB stores for records, drafts, outbox operations, photo blobs and synchronization errors.",
                    "Build the React application shell, routing and offline indicator.",
                    "Configure a service worker to cache the app shell and essential resources, then seed two workers and a shared record for conflict testing.",
                ],
            },
            {
                "title": "Build local-first data collection",
                "summary": "Every user action should be saved locally before attempting network synchronization.",
                "steps": [
                    "Build the form editor with autosave, validation and draft management.",
                    "Add photograph capture and GPS collection with appropriate permission handling.",
                    "Save records and media locally in IndexedDB.",
                    "Create an outbox entry for every sync operation with record id, base version, changed fields, timestamp and idempotency key.",
                    "Build a record history view showing local changes and their timestamps.",
                ],
            },
            {
                "title": "Build the synchronization engine and API",
                "summary": "The client and server need a clear agreement about how updates are exchanged.",
                "steps": [
                    "Create backend endpoints for submitting changes, retrieving updates and checking sync status.",
                    "Store records with a version number and maintain a separate change history.",
                    "Implement idempotent writes so repeated requests return the original result.",
                    "Add automatic sync on reconnect, app open and manual retry, with exponential backoff and interrupted operations left in the outbox.",
                    "Add incremental sync with cursors so devices retrieve only changes since their last successful sync.",
                ],
            },
            {
                "title": "Implement conflict detection and resolution",
                "summary": "This is the most important feature of the project.",
                "steps": [
                    "Include the base server version with every client update.",
                    "Compare the submitted version with the current server version inside a database transaction.",
                    "Return a conflict response with current server values and change history when the client submits an outdated version.",
                    "Build a comparison interface showing original, local and server values for every conflicting field.",
                    "Let users choose a value per field, preview the merged record, then submit it against the latest version with a new change-history entry.",
                ],
            },
            {
                "title": "Build the synchronization dashboard and file handling",
                "summary": "Make synchronization status understandable to field workers and administrators.",
                "steps": [
                    "Display records grouped by queued, syncing, completed, failed and conflict states.",
                    "Add operation-level retry controls and useful error messages.",
                    "Implement independent photo uploads so failed media transfers do not block text synchronization.",
                    "Add upload progress and resumable uploads for larger files.",
                    "Build an administrator view of field-worker activity, pending submissions and synchronization failures.",
                ],
            },
            {
                "title": "Test offline behavior and concurrent editing",
                "summary": "A successful online demo is not enough; the system must prove it works when the network fails.",
                "steps": [
                    "Test form creation, editing and page reloads with the browser offline.",
                    "Verify that queued operations survive app restarts and repeated sync attempts.",
                    "Open the same record in two browser profiles, edit different fields offline and reconnect both clients.",
                    "Verify that the server detects stale updates and the merge interface preserves both workers' changes.",
                    "Test duplicate requests, interrupted photo uploads and failed sync recovery, then document the IndexedDB schema, sync protocol, conflict rules and demo in the README.",
                ],
            },
        ],
    },
    "manabi-web-resume-002": {
        "description": (
            "The complete product has a resident submission flow, a public "
            "issue map and list, a staff queue, a duplicate review screen and a "
            "ward-level service report. Each report stores a photo, rough "
            "location, category, status history and SLA deadline. Staff can "
            "merge duplicate reports, split a bad merge, reassign a department "
            "and record why a status changed.\n\n"
            "Finish with a seeded ward dataset, a privacy review of the public "
            "page, tests for duplicate thresholds and SLA edge cases, and a "
            "short operations guide. The strongest demo shows one new report "
            "joining an existing issue, a failed merge being corrected, and a "
            "resolved issue appearing in the public report without exposing the "
            "resident's identity."
        ),
        "target_roles": [
            {"role": "Full-stack engineer", "how_it_helps": "You built the public intake, staff workflow, duplicate logic and reporting layer end to end."},
            {"role": "Backend engineer", "how_it_helps": "Duplicate matching, SLA state machines, audit records and privacy rules are practical backend design work."},
            {"role": "Product engineer", "how_it_helps": "You can explain the trade-off between false merges and a duplicate backlog, which is the real product problem."},
        ],
        "build_guide": [
            {
                "title": "Model reports, issues and service levels",
                "summary": "Separate a resident report from the issue staff work on. That distinction makes duplicate handling possible.",
                "steps": [
                    "Define report, issue, status event, department, category and SLA policy records. A report can point at one issue; an issue can have many reports.",
                    "Store rough location for public views and precise coordinates for staff, with a clear rule for what leaves the building.",
                    "Write the status transition table: open, triaged, assigned, in progress, paused, resolved and reopened. Record who changed it, when and why.",
                    "Seed three wards, five categories, department routing rules and a small set of duplicate and non-duplicate reports.",
                ],
            },
            {
                "title": "Build intake and duplicate candidates",
                "summary": "Accept reports quickly, then score possible duplicates without silently merging them.",
                "steps": [
                    "Build the resident form with photo upload, category hints and browser geolocation. Allow a rough location when GPS is denied.",
                    "Bucket nearby reports by rounded coordinates and compare descriptions with a simple text similarity score.",
                    "Show the top candidates to staff with distance, time gap and score. Never auto-merge without a visible confirmation step.",
                    "Add a labelled evaluation file so threshold changes can be checked against known duplicate and distinct pairs.",
                ],
            },
            {
                "title": "Build the staff workflow and SLA clock",
                "summary": "Staff need a fast queue, an audit trail and a deadline that recalculates from real events.",
                "steps": [
                    "Create the staff queue with filters for ward, category, department, status and SLA risk.",
                    "Implement merge and split actions that move reports between issues without deleting either report or its history.",
                    "Compute the SLA deadline from stored status events. Pause on waiting states and escalate when the remaining time crosses a threshold.",
                    "Add a moderation action for abusive or invalid reports, with a reason that appears in the audit log.",
                ],
            },
            {
                "title": "Build the public status experience",
                "summary": "The public page should prove progress without turning residents into a data source for harassment.",
                "steps": [
                    "Publish a map and list that show category, rough area, status and resolution time while hiding names, contacts and exact addresses.",
                    "Show a resolved-this-month summary by ward with average time to resolution and the number of open issues.",
                    "Make the public page read from a projection that contains only public fields, not from the staff table with hidden columns.",
                    "Add a simple report lookup by reference code so a resident can follow their own issue without creating an account.",
                ],
            },
            {
                "title": "Test corrections, privacy and the demo",
                "summary": "The correction path is what makes duplicate detection trustworthy.",
                "steps": [
                    "Test a false merge and a false split, including the audit entries and the public counts after each correction.",
                    "Add SLA tests for pause, resume, breach and overnight/weekend boundaries.",
                    "Review every public API response for leaked personal data and add a test that fails if a private field appears.",
                    "Write an operator guide and a demo script covering intake, duplicate merge, correction, resolution and the public report.",
                ],
            },
        ],
    },
    "manabi-web-resume-003": {
        "description": (
            "Ship a contribution finder with a search page, filter sidebar, "
            "repository cards, a score explanation panel and a personal save "
            "pipeline. The backend wraps GitHub search, stores cached repository "
            "metadata and records the user's saved, opened, commented and "
            "pull-request-opened states.\n\n"
            "The final repo should include a cached results view with refresh "
            "time, rate-limit handling, a small evaluation set of repositories "
            "you inspected by hand, and a README that explains every ranking "
            "signal. A reviewer should be able to find a beginner issue, see why "
            "the repository scored well, save it and advance it through the "
            "pipeline without touching the GitHub API directly."
        ),
        "target_roles": [
            {"role": "Full-stack engineer", "how_it_helps": "You combined an external API, caching, ranking and user state in one product."},
            {"role": "Frontend engineer", "how_it_helps": "The filters, score explanations and saved-item pipeline show practical UI work with live third-party data."},
            {"role": "Developer experience engineer", "how_it_helps": "The project is about making contribution paths clearer, which is core developer-experience work."},
        ],
        "build_guide": [
            {
                "title": "Design the search and ranking contract",
                "summary": "Decide what a good first contribution means before calling the API.",
                "steps": [
                    "List the signals you will show: recent commit activity, issue response time, contributing guide, label quality and stars. Give each a clear input and weight.",
                    "Define the result shape: issue, repository, language, labels, last activity, score and the signal breakdown.",
                    "Write down the empty, rate-limited and stale-cache states so the UI does not treat them as success.",
                    "Create a small evaluation sheet with 15-20 repositories you have actually inspected and a note on whether each was welcoming.",
                ],
            },
            {
                "title": "Build the GitHub client and cache",
                "summary": "The wrapper must respect pagination, rate limits and conditional requests.",
                "steps": [
                    "Implement search and repository lookup calls with pagination and a server-side token. Keep the token out of the browser.",
                    "Cache responses with ETags and a fetched-at timestamp. Serve cached data with an age label when the API refuses or rate-limits.",
                    "Batch repository metadata fetches instead of one request per card. Store only the fields the ranking and UI need.",
                    "Add backoff and a clear error object for unauthorized, rate-limited and partial-response cases.",
                ],
            },
            {
                "title": "Implement explainable ranking",
                "summary": "Every score should be reconstructable from visible inputs.",
                "steps": [
                    "Compute each signal separately and normalize it against the current result set or a documented range.",
                    "Combine the signals into one score, then render a breakdown with the raw value and the points contributed.",
                    "Add filters for language, label, minimum stars, recent activity and repository age.",
                    "Run the ranking against your evaluation sheet, adjust weights and write down what changed.",
                ],
            },
            {
                "title": "Build search, saved issues and progress",
                "summary": "The user needs a path from curiosity to a first pull request.",
                "steps": [
                    "Build the search page with URL-synced filters, result pagination and a cache-age banner.",
                    "Add a repository detail panel with score inputs, contributing-guide status and direct links to the issue and repository.",
                    "Implement save, hide and progress states. Persist them per user and show a simple saved-issues board.",
                    "Add an empty state that suggests removing a narrow filter instead of showing a blank page.",
                ],
            },
            {
                "title": "Evaluate, document and demo",
                "summary": "The ranking is the claim; the evaluation is the evidence.",
                "steps": [
                    "Add tests for cache hits, rate-limit fallback, filter combinations and pipeline transitions.",
                    "Write a short evaluation note with the repositories inspected, the false positives and the final thresholds.",
                    "Document the API limits, caching policy and how to run the app with a personal token locally.",
                    "Record a demo that searches, explains a score, saves an issue and moves it to pull-request-opened.",
                ],
            },
        ],
    },
    "manabi-web-resume-004": {
        "description": (
            "The finished hub combines a live map and filterable board, nearby "
            "matching, and a fulfilment lifecycle from proposed to delivered. "
            "Coordinators work with role-based access, review duplicates and "
            "keep an audit trail, while offline snapshots, queued actions with "
            "conflict review, SMS or WhatsApp fallbacks, partial fulfilment and "
            "daily reports make it usable under real response conditions."
        ),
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
        "build_guide": [
            {
                "title": "Design the data model and permissions",
                "summary": "Start with the records, roles and privacy rules that make the coordination workflow possible.",
                "steps": [
                    "Define models for needs, offers, matches, deliveries, users and fulfilment events.",
                    "Give needs and offers fields for category, quantity, unit, urgency, location, status and timestamps.",
                    "Define roles such as public reporter, volunteer, coordinator and administrator, and specify what each can create, update, assign and view.",
                    "Separate public location and contact information from restricted fields at the API and database-query level.",
                    "Seed a realistic disaster-response scenario with requests and offers across multiple locations.",
                ],
            },
            {
                "title": "Build the map and matching engine",
                "summary": "Make it easy to see where resources are needed and where they are available.",
                "steps": [
                    "Create map and list views with category, urgency and status filters.",
                    "Use PostGIS or another geospatial solution to find nearby complementary needs and offers.",
                    "Rank suggested matches using distance, category compatibility, quantity and urgency.",
                    "Let coordinators propose and accept matches while reserving available quantities to prevent double allocation.",
                    "Support partial fulfilment and keep unmatched quantities visible.",
                ],
            },
            {
                "title": "Implement fulfilment and real-time updates",
                "summary": "A match should represent an actual coordination process, not just two connected records.",
                "steps": [
                    "Design a lifecycle such as proposed, accepted, assigned, picked up, delivered and cancelled.",
                    "Record every transition with the responsible user, timestamp and optional note.",
                    "Add WebSocket or SSE updates so changes appear on other connected clients without refreshing.",
                    "Fall back to polling when real-time connections are unavailable.",
                    "Build a coordinator dashboard showing open needs, unmatched offers, active deliveries and completed requests.",
                ],
            },
            {
                "title": "Add offline support and notification fallbacks",
                "summary": "This is one of the most important parts of the project: the hub must keep working when the network does not.",
                "steps": [
                    "Use a service worker to cache the application shell and IndexedDB to store the last known board and pending actions.",
                    "Queue offline changes with unique IDs and synchronize them when the connection returns.",
                    "Detect conflicting updates and provide a review workflow instead of silently overwriting data.",
                    "Add a clear stale-data indicator and show the last successful synchronization time.",
                    "Integrate an SMS provider or WhatsApp Business API for selected notifications, including delivery status where the provider supports it.",
                ],
            },
            {
                "title": "Add duplicate review, security and reporting",
                "summary": "Make the platform accountable and safe to use.",
                "steps": [
                    "Suggest possible duplicate reports using location, category and time, but leave the final decision to a coordinator.",
                    "Preserve original records when reports are linked or merged, including their event history.",
                    "Log access to private contact details and restrict it to authorized roles.",
                    "Add offer verification states so unverified resources remain distinguishable from confirmed ones.",
                    "Generate daily reports for open needs, unmatched offers, active deliveries and completed fulfilments.",
                ],
            },
            {
                "title": "Test the system under realistic conditions",
                "summary": "Test failures, not just the happy path.",
                "steps": [
                    "Write tests for matching rules, quantity reservations, role permissions and fulfilment transitions.",
                    "Simulate two coordinators trying to assign the same offer and verify that resources cannot be double-allocated.",
                    "Test offline edits, repeated submissions, reconnects and conflicting updates.",
                    "Run a two-browser disaster drill: create a need, match an offer, disconnect one browser, complete a delivery and reconnect.",
                    "Verify that reports match the board and document the architecture, permissions, offline behavior and notification setup in the README.",
                ],
            },
        ],
    },
    "manabi-web-resume-005": {
        "description": (
            "The complete platform adds HS-code product classifications, "
            "versioned source documents, dependency tracking, a source-review "
            "workflow and a coverage dashboard that exposes missing or outdated "
            "combinations. The strongest demo selects a product and market, opens "
            "a cited requirement, asks a supported question, then asks something "
            "outside the sources and shows the refusal."
        ),
        "target_roles": [
            {"role": "Full-stack engineer", "how_it_helps": "You built guided workflows, structured regulatory data, source management and export planning in one platform."},
            {"role": "Backend engineer", "how_it_helps": "Versioned records, source dependencies, validation, coverage checks and document processing are practical backend work."},
            {"role": "AI application engineer", "how_it_helps": "You can explain retrieval pipelines, source-grounded answers, citation enforcement, refusal behavior and evaluation."},
            {"role": "Data engineer", "how_it_helps": "You designed a pipeline for collecting, processing, indexing, versioning and updating regulatory documents."},
        ],
        "build_guide": [
            {
                "title": "Design the regulatory data model and source collection",
                "summary": "Start with a small, verified dataset instead of collecting hundreds of documents.",
                "steps": [
                    "Choose three product categories, one origin country and three destination markets, then collect official customs, trade and regulatory sources for each combination.",
                    "Define records for products, HS codes, countries, requirements, sources, source versions and coverage.",
                    "Link every requirement to the exact source version and relevant passage that supports it.",
                    "Store publication dates, last-reviewed dates, source URLs, jurisdiction and verification status.",
                    "Define how outdated, unavailable and conflicting sources will be handled.",
                ],
            },
            {
                "title": "Build the checklist and coverage engine",
                "summary": "The checklist should come from structured regulatory records, not hand-written pages.",
                "steps": [
                    "Create a guided selection flow for origin country, destination and product.",
                    "Generate checklists grouped into documents, customs duties, labeling, product regulations and shipping considerations.",
                    "Show the explanation, applicable conditions, source reference and last-reviewed date for every requirement.",
                    "Add progress tracking, user notes and printable reports with citations.",
                    "Build a coverage matrix that identifies missing and unverified information, with filters for mandatory, conditional and informational items.",
                ],
            },
            {
                "title": "Build source versioning and review workflows",
                "summary": "Regulatory information should never change silently.",
                "steps": [
                    "Store source versions separately instead of overwriting previously reviewed content.",
                    "Track the requirements associated with each source and flag affected items when a source changes.",
                    "Build a reviewer dashboard showing outdated sources, changed documents and affected checklist items.",
                    "Add a comparison view for source versions and require reviewer approval before updated requirements appear.",
                    "Keep an audit history of who reviewed and approved each change.",
                ],
            },
            {
                "title": "Implement grounded AI retrieval and citations",
                "summary": "The assistant should explain available information without pretending to know more than its sources.",
                "steps": [
                    "Extract text from approved documents into passages with stable identifiers and metadata such as source id, version, section, page and jurisdiction.",
                    "Implement retrieval with PostgreSQL full-text search and pgvector, and pass only approved passages to the model.",
                    "Require citations for factual claims and validate that cited passages were actually retrieved.",
                    "Return a clear refusal when evidence is missing, outdated, conflicting or insufficient.",
                    "Log questions, retrieved passages, citations and refusal reasons for evaluation.",
                ],
            },
            {
                "title": "Build the user workflow and export reports",
                "summary": "Make the platform approachable for someone exporting a product for the first time.",
                "steps": [
                    "Build an onboarding flow that collects product, origin country, destination market and shipment context.",
                    "Display the checklist with progress tracking, source freshness indicators and saved export plans.",
                    "Add an AI assistant beside the checklist so users can ask about specific requirements.",
                    "Generate downloadable reports with checklist status, source links, review dates and unresolved gaps.",
                    "Show the guidance-not-legal-advice disclaimer and recommend confirmation with trade or customs professionals.",
                ],
            },
            {
                "title": "Test accuracy, traceability and source coverage",
                "summary": "For this project, correctness matters more than the number of supported countries.",
                "steps": [
                    "Test that every published requirement has a valid supporting source and source version.",
                    "Verify that every AI answer includes valid citations from retrieved passages.",
                    "Test unsupported questions, conflicting sources and outdated information to ensure the assistant refuses when appropriate.",
                    "Create a simulated regulation update and verify that affected checklist items are identified.",
                    "Evaluate retrieval with known questions and passages, then document the source policy, coverage limits, versioning model and AI architecture in the README.",
                ],
            },
        ],
    },
    "manabi-web-resume-006": {
        "description": (
            "The complete planner imports one or more GTFS feeds, exposes a "
            "journey API, and renders each itinerary with vehicle legs, "
            "walking transfers, departure and arrival times, and waiting "
            "periods on an interactive map. A single query returns both the "
            "fastest arrival and the fewest-transfer option so the trade-off "
            "is visible instead of hidden in one score.\n\n"
            "Finish with feed validation, service-calendar and overnight-trip "
            "tests, saved journeys and recent searches, and a benchmark that "
            "compares routing performance against a baseline. A reviewer "
            "should be able to choose two stops and a departure time, see a "
            "valid multi-leg journey, compare alternatives, and understand "
            "exactly when each vehicle departs."
        ),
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
        "build_guide": [
            {
                "title": "Import and process transit data",
                "summary": "A correct routing engine starts with a clean, validated timetable.",
                "steps": [
                    "Find a public GTFS feed and import stops, routes, trips, stop times, and service calendars.",
                    "Validate missing files, duplicate IDs, invalid references, and inconsistent schedules.",
                    "Normalize service dates, time zones, and overnight trip times.",
                    "Build indexed timetable data for efficient route searches.",
                ],
            },
            {
                "title": "Implement the routing engine",
                "summary": "Use RAPTOR or Connection Scan so every journey respects departure times and transfers.",
                "steps": [
                    "Model stops, routes, trips, and individual timetable connections.",
                    "Implement RAPTOR or Connection Scan for time-dependent route discovery.",
                    "Support fastest-arrival and fewest-transfer objectives.",
                    "Add walking transfers with configurable distance and transfer-time limits.",
                    "Test routes against a small dataset with known expected results.",
                ],
            },
            {
                "title": "Build the backend APIs",
                "summary": "Return structured itineraries that a thin frontend can render without rebuilding the timetable.",
                "steps": [
                    "Create endpoints for stop search, journey planning, and GTFS feed management.",
                    "Return structured itineraries containing vehicle legs, walking transfers, departure times, arrival times, and waiting periods.",
                    "Add endpoints for fastest and fewest-transfer alternatives.",
                    "Handle invalid stops, unavailable services, and missing feed data with meaningful errors.",
                    "Add caching for frequently requested routes.",
                ],
            },
            {
                "title": "Build the journey planning interface",
                "summary": "The map and itinerary list should explain the journey, not just draw lines.",
                "steps": [
                    "Create origin and destination search with autocomplete.",
                    "Add departure date and time selection.",
                    "Display alternative journeys with total duration, transfers, and walking distance.",
                    "Visualize transit routes and walking connections on an interactive map.",
                    "Add saved journeys, favourite stops, and recent searches.",
                ],
            },
            {
                "title": "Add feed management and performance analysis",
                "summary": "Operational feeds and measured performance are what make this production-shaped.",
                "steps": [
                    "Build a dashboard for importing and monitoring GTFS feeds.",
                    "Add automatic feed validation and update checks.",
                    "Support GTFS-Realtime service alerts if available.",
                    "Benchmark routing performance against a baseline implementation.",
                    "Test weekend schedules, overnight trips, missing services, and complex transfers.",
                    "Document the routing algorithm, feed format, API, and deployment process.",
                ],
            },
        ],
    },
    "manabi-web-resume-007": {
        "description": (
            "The complete platform adds authenticated shopper and merchant "
            "experiences on top of the parser. Merchants create and edit "
            "payment profiles, generate QR codes in the supported formats, "
            "download or disable them, and follow scan and sandbox activity from "
            "a dashboard. Every generated code is parsed back through the same "
            "validation pipeline before it is saved.\n\n"
            "Finish with a sandbox checkout that simulates success, failure, "
            "cancellation and pending states, a parser suite built from valid, "
            "malformed, ambiguous and unsupported fixtures, and a privacy model "
            "that stores masked references and metadata only. The best demo "
            "rejects a malformed code with a reason, confirms a valid payment "
            "field by field, generates a merchant code, round-trips it through "
            "the parser, and completes a clearly labelled sandbox transaction "
            "without storing a credential or a raw payload."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "Built camera scanning, QR previews, merchant dashboards, and interactive payment confirmation flows. Handled asynchronous operations, form validation, responsive layouts, and detailed error states."},
            {"role": "Full-stack engineer", "how_it_helps": "Developed authentication, merchant management, QR generation, parser APIs, and transaction simulation. Designed database models and connected frontend workflows with backend services."},
            {"role": "Backend engineer", "how_it_helps": "Implemented modular parsers, format detection, validation pipelines, and API endpoints. Handled malformed input, validation errors, data consistency, and external routing rules."},
            {"role": "Fintech engineer", "how_it_helps": "Worked with UPI and EMV-based payment formats. Implemented payment metadata validation, sandbox boundaries, and privacy-conscious data handling."},
        ],
        "build_guide": [
            {
                "title": "Understand payment formats and define the architecture",
                "summary": "Start by understanding the data you're working with before writing the application.",
                "steps": [
                    "Collect public documentation for UPI payment links, Bharat QR, EMV merchant-presented QR codes, and supported payment links.",
                    "Define the supported fields for each format, including merchant information, amount, currency, reference IDs, and payment destination.",
                    "Design a shared payment data structure that every parser will return.",
                    "Define the application's safety boundaries: no real payment processing, no collection of payment credentials, and no storage of complete sensitive payloads.",
                    "Plan the database entities for users, merchants, generated QR codes, and sandbox activity.",
                ],
            },
            {
                "title": "Build the backend and parser engine",
                "summary": "The parser engine is the most important part of the project.",
                "steps": [
                    "Implement a format detector that identifies the likely format and explains why it was selected.",
                    "Build independent parsers for each supported format. Keep format-specific logic separate rather than putting everything into one large function.",
                    "Add validation for required fields, incorrect amounts, unsupported currencies, malformed data, and invalid payment destinations.",
                    "Convert successfully parsed payloads into a common payment object.",
                    "Expose REST API endpoints for parsing and validating payment payloads.",
                    "Write automated tests using valid, malformed, ambiguous, and unsupported payload fixtures.",
                ],
            },
            {
                "title": "Build the scanning and payment interface",
                "summary": "Now connect the parser engine to a usable frontend.",
                "steps": [
                    "Build a QR scanner using the device camera, with image upload and manual paste as alternatives.",
                    "Display the detected format and parsed payment details in a clean confirmation screen.",
                    "Show merchant information, amount, currency, and warnings before allowing the user to continue.",
                    "Implement payment routing using supported application deep links or sandbox checkout pages.",
                    "Handle denied camera permissions, unreadable images, invalid QR codes, and unsupported destinations.",
                    "Make the interface responsive and provide clear feedback for every important action.",
                ],
            },
            {
                "title": "Add merchant accounts and QR generation",
                "summary": "This phase turns the scanner into a full-stack platform.",
                "steps": [
                    "Implement user authentication and merchant profile management.",
                    "Allow merchants to create and edit payment profiles with supported payment details.",
                    "Build a QR generator that produces codes for the supported payment formats.",
                    "Add QR previews, downloads, and the ability to disable or delete generated codes.",
                    "Parse generated QR codes using the same parser pipeline to verify that their contents are valid.",
                    "Add a merchant dashboard showing generated codes and their usage statistics.",
                ],
            },
            {
                "title": "Implement sandbox transactions and activity tracking",
                "summary": "Build a realistic testing environment without handling actual money.",
                "steps": [
                    "Create a sandbox checkout page with simulated success, failure, cancellation, and pending states.",
                    "Store simulated transaction metadata, including merchant reference, amount, format, status, and timestamp.",
                    "Build an activity dashboard with filters for date, status, and payment format.",
                    "Clearly distinguish simulated activity from actual payment processing.",
                    "Add history management, including the ability to clear test activity.",
                ],
            },
            {
                "title": "Security, testing, and deployment",
                "summary": "Finish by making the application reliable and easy to evaluate.",
                "steps": [
                    "Validate all incoming API data and enforce payload size and input limits.",
                    "Prevent unsafe redirects, arbitrary URL schemes, and untrusted destinations.",
                    "Add rate limiting to public parsing endpoints and authentication protection to merchant operations.",
                    "Test edge cases such as conflicting amounts, missing fields, duplicate references, unsupported schemes, and malformed QR images.",
                    "Document supported formats, API endpoints, database structure, privacy rules, and setup instructions.",
                    "Deploy the frontend and backend, configure the database, and add a demo with sample QR codes and sandbox transactions.",
                ],
            },
        ],
    },
    "manabi-web-resume-008": {
        "description": (
            "The complete platform has a shopper catalogue with per-store stock, "
            "a reservation hold, a pickup code and a staff phone flow for barcode "
            "updates. Each stock change is an auditable event, and reservations "
            "expire automatically so available units return to the shelf view.\n\n"
            "Finish with a race-condition test for the last unit, a staff "
            "reconciliation report and in-store QR links that open the right "
            "product and store. The strongest demo shows two shoppers racing for "
            "the final unit, one reservation holding it, the other receiving a "
            "clear out-of-stock response, and a pickup reducing stock exactly "
            "once."
        ),
        "target_roles": [
            {"role": "Full-stack engineer", "how_it_helps": "You built catalogue, inventory, reservations, staff tools and audit history end to end."},
            {"role": "Backend engineer", "how_it_helps": "Transactional stock handling, expiry and race-condition tests are the strongest part of the project."},
            {"role": "E-commerce engineer", "how_it_helps": "Reservation holds, pickup state and stock consistency are core commerce problems."},
        ],
        "build_guide": [
            {
                "title": "Model catalogue, stores and stock events",
                "summary": "Availability is a transaction log, not a number someone edits.",
                "steps": [
                    "Define product, store, stock level, stock event, reservation and pickup records.",
                    "Choose the availability rule: on-hand minus active holds. Store events for reservation, release, pickup and manual adjustment.",
                    "Add store-specific product visibility and in-store QR mappings.",
                    "Seed two stores, a hundred products and a few live reservations so the shopper and staff views have realistic data.",
                ],
            },
            {
                "title": "Build transactional reservations",
                "summary": "The last unit is the whole project. Make the race safe in the database.",
                "steps": [
                    "Reserve stock inside a transaction using a row lock or conditional update that checks available quantity.",
                    "Set an expiry timestamp and a background job that releases expired holds back to available stock.",
                    "Record every reservation and release event with the reservation id so pickups cannot decrement stock twice.",
                    "Add a test that fires two reservations for the last unit at the same time and asserts exactly one succeeds.",
                ],
            },
            {
                "title": "Build the shopper pickup flow",
                "summary": "Shoppers need confidence about what is available at which store.",
                "steps": [
                    "Create catalogue and product pages with per-store availability, pickup window and clear reservation state.",
                    "Show a pickup code and instructions after reservation. Allow cancellation before the hold expires.",
                    "Add store search and a filter for items available nearby.",
                    "Make out-of-stock and expired-hold states explicit rather than silently removing the button.",
                ],
            },
            {
                "title": "Build the staff scan and reconciliation flow",
                "summary": "Staff work on a phone with one hand, so the flow must be fast and forgiving.",
                "steps": [
                    "Build a barcode-scan screen that updates stock or marks a pickup in two taps.",
                    "Show the recent stock events for a product with the source: reservation, pickup or adjustment.",
                    "Add a reconciliation view that lists reservations without pickups and stock levels that disagree with the event sum.",
                    "Protect staff actions with a store-scoped role and log the staff member on every event.",
                ],
            },
            {
                "title": "Test, demo and document the consistency story",
                "summary": "The resume claim is stock correctness, so prove it under load and failure.",
                "steps": [
                    "Add tests for expiry, cancellation, double pickup, manual adjustment and concurrent reservations.",
                    "Run a small load test with parallel reservations and verify available stock never goes negative.",
                    "Create an in-store QR demo that opens a product page for the correct store.",
                    "Write the stock model, transaction rules and setup in the README, then record the last-unit demo.",
                ],
            },
        ],
    },
    "manabi-web-resume-009": {
        "description": (
            "The complete system covers student applications, document upload, "
            "reviewer verification, approver decisions, finance disbursement "
            "records and an admin report. Every state transition has a role, a "
            "reason and an audit entry, and students see a clear status timeline "
            "without emailing the office.\n\n"
            "Finish with rejection and resubmission paths, mock payment records, "
            "permission-boundary tests and an export that reconciles approved "
            "amounts against disbursements. A reviewer should be able to follow "
            "one application from submission through rejection, resubmission, "
            "approval and mock payment without ever seeing a document they are "
            "not allowed to open."
        ),
        "target_roles": [
            {"role": "Full-stack engineer", "how_it_helps": "You built the student flow, role model, workflow and reporting layer together."},
            {"role": "Backend engineer", "how_it_helps": "Permissions, state transitions, audit logs and reconciliation are real backend concerns."},
            {"role": "Product engineer", "how_it_helps": "You can explain a workflow with rejection, resubmission and finance handoff, not just a single form."},
        ],
        "build_guide": [
            {
                "title": "Model roles, applications and documents",
                "summary": "A workflow is a state machine with permissions, not a status dropdown.",
                "steps": [
                    "Define student, reviewer, approver, finance and admin roles, plus application, document, decision and disbursement records.",
                    "Draw the application state machine: draft, submitted, under review, changes requested, approved, rejected, paid and closed.",
                    "Decide document visibility per role and store the rule with the document type.",
                    "Seed one application in each important state so every role has something to test against.",
                ],
            },
            {
                "title": "Build submission and document handling",
                "summary": "Students need a clear checklist and a safe upload path.",
                "steps": [
                    "Build the application form with required fields, document slots, size limits and file-type validation.",
                    "Store documents with private access and signed, short-lived download links.",
                    "Add draft save, submit confirmation and a status timeline that explains what happens next.",
                    "Implement the rejection path with a reason and a resubmission flow that keeps the previous version.",
                ],
            },
            {
                "title": "Build the review and approval workflow",
                "summary": "Every transition should check the actor, the current state and the reason.",
                "steps": [
                    "Build a reviewer queue with document verification, notes and request-changes actions.",
                    "Build an approver view that only shows verified applications and records a decision with a reason.",
                    "Enforce transitions on the server and log actor, old state, new state, timestamp and reason for every change.",
                    "Add an audit view for admins that filters by application, actor and action.",
                ],
            },
            {
                "title": "Build finance records and reporting",
                "summary": "The report must be derived from the workflow, not typed in separately.",
                "steps": [
                    "Create mock disbursement records tied to an approved application and a signed-off amount.",
                    "Build a finance queue with a clear paid and pending state. Label every payment as mock or test mode.",
                    "Add an export that reconciles approved amounts, recorded disbursements and open items.",
                    "Show a student-facing payment status without exposing internal reviewer notes.",
                ],
            },
            {
                "title": "Test permissions, audit and the full case",
                "summary": "The strongest evidence is a complete case that proves the boundaries held.",
                "steps": [
                    "Add tests that a student cannot read another student's documents and a reviewer cannot approve.",
                    "Test every illegal state transition and assert that no audit entry is created for a rejected action.",
                    "Run one end-to-end case through rejection, resubmission, approval and mock payment.",
                    "Document the role matrix, workflow diagram, setup and data limits in the README.",
                ],
            },
        ],
    },
    "manabi-web-resume-010": {
        "description": (
            "The complete builder adds categories, search, analytics, enquiry "
            "tracking, optional custom domains and test-mode plan limits, with "
            "tenant-aware media cleanup. The strongest demo creates two shops, "
            "proves cross-shop access fails for products, settings, uploads and "
            "enquiries, then publishes a storefront, scans its QR code and opens "
            "a prefilled WhatsApp order on a phone-sized viewport."
        ),
        "target_roles": [
            {"role": "Full-stack engineer", "how_it_helps": "You built shop onboarding, catalogue management, public storefronts and customer enquiries in one SaaS-style product."},
            {"role": "Backend engineer", "how_it_helps": "Tenant isolation, ownership checks, authentication, media handling and subscription limits are practical backend work."},
            {"role": "Frontend engineer", "how_it_helps": "The storefront editor, live preview, theme customization and responsive public pages show product-focused UI work."},
        ],
        "build_guide": [
            {
                "title": "Design the tenant model and access rules",
                "summary": "Multi-tenancy is the foundation, so get ownership right before building the storefront.",
                "steps": [
                    "Define shop, owner, product, category, theme, enquiry and subscription records with a shop id on every tenant-owned row.",
                    "Implement one shared authorization layer that checks the signed-in user's access to a shop before any protected read or write.",
                    "Define slug validation, uniqueness rules and reserved routes that shop slugs cannot claim.",
                    "Choose the public and private boundary: a slug identifies a published storefront but never grants owner access.",
                    "Write automated tests proving one owner cannot read, update or delete another shop's data.",
                ],
            },
            {
                "title": "Build owner onboarding and catalogue management",
                "summary": "A non-technical owner should publish a credible catalogue without a manual.",
                "steps": [
                    "Implement registration, login, shop creation and an owner dashboard with clear draft and published states.",
                    "Add product create, edit, reorder, archive, category and availability management.",
                    "Add image uploads with file-size and type limits plus tenant-aware storage paths.",
                    "Add shop settings for business information, opening hours, contact details and pickup or delivery notes.",
                    "Validate names, prices, images and contact details before a shop can be published.",
                ],
            },
            {
                "title": "Build the storefront editor and public pages",
                "summary": "Separate the owner's management experience from the customer's browsing experience.",
                "steps": [
                    "Create reusable themes with configurable colors, layouts, logos and banners.",
                    "Build a live preview that reflects editor changes before publishing.",
                    "Resolve public storefront pages by slug and render only published shops.",
                    "Add product detail pages with images, prices, descriptions and availability.",
                    "Add categories, search, sorting and responsive mobile layouts.",
                ],
            },
            {
                "title": "Add WhatsApp enquiries and QR codes",
                "summary": "The storefront should do more than display products.",
                "steps": [
                    "Generate prefilled WhatsApp enquiry links with product, shop and product URL details.",
                    "Generate QR codes for shop pages and individual product pages.",
                    "Record enquiry clicks with the product, shop, timestamp and source.",
                    "Build an enquiry history for owners with new, contacted and completed states.",
                    "Handle archived products, unpublished shops and invalid URLs with clear customer pages.",
                ],
            },
            {
                "title": "Add plans, analytics and operational controls",
                "summary": "Extend the builder into a more complete SaaS product without faking payments.",
                "steps": [
                    "Add an optional test-mode subscription system with product, image and storefront limits.",
                    "Enforce plan limits on the server and show remaining allowance in the dashboard.",
                    "Track storefront visits, popular products and enquiry activity.",
                    "Add tenant-safe media cleanup for deleted or unused images.",
                    "Log publish, unpublish, plan and settings changes in an owner-visible activity list.",
                ],
            },
            {
                "title": "Test tenant isolation and prepare the demo",
                "summary": "The strongest claim should be demonstrable, not just described.",
                "steps": [
                    "Seed two or more shops with different owners, products and themes.",
                    "Attempt cross-tenant API access with direct product IDs and confirm every request fails.",
                    "Test ownership checks for image uploads, settings changes and enquiry records.",
                    "Publish a shop, open its branded URL, scan its QR code and start a WhatsApp enquiry.",
                    "Test slug collisions, unpublished storefronts, plan limits and image validation, then document the tenant model and demo in the README.",
                ],
            },
        ],
    },
    "manabi-web-resume-011": {
        "description": (
            "For this brief, build and publish one narrow TypeScript package: "
            "a zero-dependency human-duration formatter and parser that handles "
            "inputs such as 90, 1h 30m and 2 days 4 hours. Export a tiny typed "
            "API, document every function and test the edge cases users will hit: "
            "negative values, decimal hours, rounding and invalid input.\n\n"
            "Finish with ESM and CommonJS builds, generated declarations, source "
            "maps, CI tests, bundle-size checks, a changelog and an automated "
            "release. A reviewer should be able to install the package from a "
            "tarball or npm, see the examples in the README and trace one version "
            "from a pull request to a published release note."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You can show typed API design, package consumption and compatibility work that frontend teams rely on."},
            {"role": "Library / platform engineer", "how_it_helps": "Build outputs, types, compatibility policy and releases are the core of library maintenance."},
            {"role": "Developer experience engineer", "how_it_helps": "Docs, examples, bundle-size checks and release automation are direct developer-experience work."},
        ],
        "build_guide": [
            {
                "title": "Define the API and compatibility policy",
                "summary": "A small package needs a sharp promise about what it will and will not do.",
                "steps": [
                    "Write the two or three exported functions and their input and output types before writing implementation code.",
                    "Decide the supported runtimes, module formats, TypeScript versions and the semantic-versioning policy.",
                    "List explicit non-goals such as time zones, localization or calendar math so the scope stays narrow.",
                    "Create a short design note with examples and the error behavior for invalid input.",
                ],
            },
            {
                "title": "Implement and test the utility",
                "summary": "The code is small; the edge cases are the project.",
                "steps": [
                    "Implement the parser and formatter with pure functions and no dependencies.",
                    "Add tests for zero, negative, decimal, overflow, whitespace, mixed units and malformed input.",
                    "Add property-style or table-driven tests to cover round-trip parsing and formatting.",
                    "Check tree-shaking and bundle size, then remove any code that does not earn its place.",
                ],
            },
            {
                "title": "Build the package outputs",
                "summary": "Consumers should not need to know how the package was built.",
                "steps": [
                    "Configure ESM and CommonJS outputs with generated declarations and source maps.",
                    "Set exports, files and sideEffects correctly so bundlers resolve the right entry.",
                    "Add a smoke test that installs the packed tarball into a tiny consumer project and imports it both ways.",
                    "Verify the published file list contains only the build, types, README and license.",
                ],
            },
            {
                "title": "Add CI, releases and documentation",
                "summary": "A package is a maintenance product, not a folder of helpers.",
                "steps": [
                    "Run lint, typecheck, tests and the tarball smoke test in CI on every pull request.",
                    "Set up conventional commits, changelog generation and a release workflow that publishes only after the checks pass.",
                    "Write a README with install, API reference, examples, error behavior and a compatibility table.",
                    "Add a CONTRIBUTING note and a versioned upgrade example so consumers know how to handle breaking changes.",
                ],
            },
            {
                "title": "Publish and prove consumption",
                "summary": "The final proof is another project using the package.",
                "steps": [
                    "Publish a dry-run tarball and inspect the contents before releasing.",
                    "Publish version 1.0.0 and install it into a small demo app that uses the formatter in a real UI.",
                    "Record the bundle-size result and add it to the README.",
                    "Link the release, changelog and demo from the repo description.",
                ],
            },
        ],
    },
    "manabi-web-resume-012": {
        "description": (
            "The finished queue has a persistent Postgres job store, independent "
            "workers, retries with backoff, delayed and recurring schedules, "
            "named queues, priorities and a dead-letter path. Row-level locking "
            "keeps claims exclusive, while heartbeats and lease expiry reclaim "
            "work from crashed workers. It also includes idempotent handlers, an "
            "operator dashboard with replay controls, fault-injection tools and "
            "a k6 load test that records throughput, queue latency and recovery "
            "time."
        ),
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
        "build_guide": [
            {
                "title": "Design the job model and state machine",
                "summary": "Start with the database because it is the source of truth.",
                "steps": [
                    "Define job, attempt, worker, schedule and dead-letter records.",
                    "Store the payload, handler name, priority, scheduled time, attempt count, lease expiry and execution timestamps.",
                    "Define job states: queued, running, retry-wait, succeeded, dead and cancelled.",
                    "Design the claim operation using PostgreSQL transactions and FOR UPDATE SKIP LOCKED.",
                    "Define the delivery guarantee as at-least-once and document the responsibilities of job handlers.",
                ],
            },
            {
                "title": "Build the worker engine",
                "summary": "Workers should be independent processes that can start, stop and recover without losing persisted work.",
                "steps": [
                    "Implement the worker lifecycle: claim, execute, heartbeat, complete and fail.",
                    "Add lease expiry and reclamation so abandoned jobs become available again.",
                    "Implement exponential backoff with jitter and configurable maximum attempts.",
                    "Support multiple workers claiming jobs concurrently without processing the same active lease.",
                    "Add graceful shutdown so workers stop accepting new jobs and handle in-progress work safely.",
                ],
            },
            {
                "title": "Add scheduling and execution controls",
                "summary": "Extend the queue beyond immediate execution.",
                "steps": [
                    "Add delayed jobs that execute at a specified time.",
                    "Support recurring schedules using a scheduler that creates or releases due jobs.",
                    "Add priority levels and named queues for different workloads.",
                    "Configure worker concurrency and maximum execution time.",
                    "Prevent recurring schedules from accidentally creating duplicate jobs when multiple scheduler instances run.",
                ],
            },
            {
                "title": "Build the operator dashboard",
                "summary": "Give operators enough information to understand what the system is doing.",
                "steps": [
                    "Show queued, running, completed, retrying and dead-letter job counts.",
                    "Display worker status, heartbeat age, active jobs and processing capacity.",
                    "Create a job detail page with payload preview, attempt history, execution duration and error information.",
                    "Add filters for queue, handler, status, priority and time range.",
                    "Allow authorized operators to retry, replay, cancel or inspect failed jobs.",
                ],
            },
            {
                "title": "Test failures and duplicate execution",
                "summary": "This is where the project demonstrates real distributed-systems knowledge.",
                "steps": [
                    "Create sample handlers for database writes, slow jobs and jobs that consistently fail.",
                    "Add a fault-injection mode that kills workers during execution and simulates dropped database connections.",
                    "Verify that expired leases are reclaimed and unfinished jobs are eventually processed again.",
                    "Test idempotency by delivering the same job multiple times and checking that its side effect occurs only once.",
                    "Test concurrent workers claiming jobs and verify that active leases are not assigned twice.",
                ],
            },
            {
                "title": "Load-test and document reliability",
                "summary": "Measure actual behavior instead of simply claiming the queue is scalable.",
                "steps": [
                    "Use k6 or a similar tool to submit thousands of jobs under different workloads.",
                    "Measure throughput, queue wait time, execution duration, failure rate and recovery time.",
                    "Kill workers during a load test and observe how quickly the queue returns to a healthy state.",
                    "Write integration tests for lease expiry, retries, dead-letter transitions, scheduling and duplicate delivery.",
                    "Document delivery guarantees, failure scenarios, benchmark results, architecture decisions and known limitations.",
                ],
            },
        ],
    },
    "manabi-web-resume-013": {
        "description": (
            "The finished platform predicts visible passes from cached TLE "
            "data and shows them on a synchronized globe and sky chart. Finish "
            "with accounts, saved locations, alerts, reference-pass validation, "
            "and tests for coordinate transforms and pass detection."
        ),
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
        "build_guide": [
            {
                "title": "Build the satellite data layer",
                "summary": "Start with reliable TLE data, a clean satellite model, and an observer location.",
                "steps": [
                    "Select a public TLE data provider and retrieve orbital elements for supported satellites.",
                    "Parse TLE records into structured satellite objects and reject malformed entries.",
                    "Store orbital elements with satellite identifiers, source information, and retrieval timestamps.",
                    "Implement caching and automatic refresh based on data age.",
                    "Create a location model supporting latitude, longitude, and observer elevation.",
                ],
            },
            {
                "title": "Implement orbital calculations",
                "summary": "Use SGP4 to turn orbital elements into passes a person can understand.",
                "steps": [
                    "Integrate an SGP4 implementation to calculate satellite positions over a selected time window.",
                    "Convert calculated positions into observer-relative azimuth and elevation.",
                    "Detect satellite rise, maximum elevation, and set events.",
                    "Calculate the Sun's position and determine whether the observer has sufficiently dark skies.",
                    "Check satellite illumination to identify passes that are potentially visible.",
                    "Move repeated calculations into a Web Worker to avoid blocking the interface.",
                ],
            },
            {
                "title": "Build the tracking interface",
                "summary": "Give the observer a searchable catalog and two synchronized views of the pass.",
                "steps": [
                    "Create a satellite search and selection interface with basic orbital information.",
                    "Add location detection and manual coordinate selection.",
                    "Build an upcoming passes dashboard with time, duration, direction, and maximum elevation.",
                    "Render satellite positions and ground tracks on a 3D globe.",
                    "Create a sky chart showing the satellite's path relative to the observer.",
                    "Add a timeline that synchronizes the globe and sky chart as the satellite moves.",
                ],
            },
            {
                "title": "Add accounts and observation planning",
                "summary": "Turn predictions into a personal observation plan.",
                "steps": [
                    "Implement user authentication and profile management.",
                    "Allow users to save favourite satellites and multiple observation locations.",
                    "Build configurable alerts for upcoming passes based on visibility and elevation thresholds.",
                    "Store prediction history and user observation preferences.",
                    "Add weather and cloud-cover information through a suitable weather API.",
                    "Create shareable tracking pages for selected satellites and upcoming passes.",
                ],
            },
            {
                "title": "Add backend APIs and data management",
                "summary": "Make the platform reliable with cached data, background refreshes, and clear failure states.",
                "steps": [
                    "Build APIs for satellite catalogs, orbital element retrieval, and prediction metadata.",
                    "Implement caching to reduce unnecessary requests to external data providers.",
                    "Add background jobs for refreshing orbital elements and preparing upcoming pass information.",
                    "Store users, saved satellites, observation locations, and alert configurations in PostgreSQL.",
                    "Handle external provider failures, stale data, invalid coordinates, and unavailable predictions.",
                ],
            },
            {
                "title": "Validate, test, and deploy",
                "summary": "Prove the predictions, test the edge cases, and ship with clear limits.",
                "steps": [
                    "Write tests for SGP4 calculations, coordinate transformations, and pass detection.",
                    "Compare predicted passes against independent reference predictions.",
                    "Test different observer locations, time zones, and satellite visibility conditions.",
                    "Benchmark performance with multiple satellites and longer prediction windows.",
                    "Document orbital data sources, calculation assumptions, accuracy limitations, and API endpoints.",
                    "Deploy the application and provide sample locations and satellite tracking demonstrations.",
                ],
            },
        ],
    },
    "manabi-web-resume-014": {
        "description": (
            "The complete sandbox lets a user choose a start orbit and target "
            "orbit, compare Hohmann and bi-elliptic transfers, inspect each "
            "delta-v burn and then propagate the chosen trajectory through an "
            "RK4 integrator. The heavy work runs in a Web Worker while the "
            "interface shows step size, simulated time, energy drift and a live "
            "3D trajectory.\n\n"
            "Finish with an analytic transfer check, a JPL Horizons validation "
            "case, a gravity-assist scenario and a README that separates model "
            "assumptions from results. A reviewer should be able to see why one "
            "transfer is cheaper, run it, and understand the cost of a larger "
            "integration step."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You built a responsive simulation UI around real numerical work."},
            {"role": "Scientific software engineer", "how_it_helps": "You can explain integrators, error and validation against an external reference."},
            {"role": "Game / graphics engineer", "how_it_helps": "Trajectory rendering, camera controls and worker-driven updates are practical graphics work."},
        ],
        "build_guide": [
            {
                "title": "Define the orbital model and units",
                "summary": "Most simulation bugs are unit bugs or mismatched frames.",
                "steps": [
                    "Choose the central body, gravitational parameter, distance unit and time unit, and document them in one constants module.",
                    "Represent state as position and velocity and define the coordinate frame used for rendering.",
                    "Implement circular-orbit helpers for radius, speed and period with tests.",
                    "Write the Hohmann and bi-elliptic delta-v formulas with worked examples before building the UI.",
                ],
            },
            {
                "title": "Build transfer comparison",
                "summary": "The user needs to understand the trade before seeing the animation.",
                "steps": [
                    "Create inputs for start radius, target radius and transfer type, with clear ranges and units.",
                    "Compute total delta-v, burn count and transfer time for Hohmann and bi-elliptic transfers.",
                    "Show a side-by-side comparison with the assumptions and the point where one becomes cheaper.",
                    "Add validation for impossible or degenerate orbits instead of returning NaN.",
                ],
            },
            {
                "title": "Implement the RK4 propagator",
                "summary": "The trajectory must come from the integrator, not a scripted path.",
                "steps": [
                    "Implement an RK4 step for point-mass gravity with a configurable time step.",
                    "Track energy and angular momentum so drift can be displayed honestly.",
                    "Move integration into a Web Worker and stream state samples back with a cancel path.",
                    "Add step-size controls and show what happens to energy error when the step grows.",
                ],
            },
            {
                "title": "Render and control the trajectory",
                "summary": "The visual layer should make the physics inspectable.",
                "steps": [
                    "Render the central body, orbit paths, burns and the moving spacecraft on a 3D scene.",
                    "Add camera controls, pause, play, speed and a timeline scrubber.",
                    "Show burn markers with delta-v and time, and highlight the current orbital state.",
                    "Keep rendering decoupled from the worker so the UI stays responsive during a long run.",
                ],
            },
            {
                "title": "Validate, document and demo",
                "summary": "A trajectory that ignores error teaches the wrong lesson.",
                "steps": [
                    "Test the analytic transfer delta-v against hand calculations.",
                    "Validate one simple propagated state against a JPL Horizons reference within a stated tolerance.",
                    "Add one gravity-assist scenario or clearly document it as an extension.",
                    "Write the assumptions, error display and validation results in the README, then record the comparison demo.",
                ],
            },
        ],
    },
    "manabi-web-resume-015": {
        "description": (
            "The finished molecule explorer accepts a SMILES string or a compound "
            "name, resolves structures through PubChem when needed, renders the "
            "molecule in 3D and computes molecular weight, logP, hydrogen-bond "
            "donors and acceptors locally. It explains the Lipinski rule-of-five "
            "item by item instead of returning a bare pass or fail.\n\n"
            "Finish with lazy-loaded chemistry bundles, cached structure lookups, "
            "a two-molecule comparison and substructure search over a small "
            "library. The demo should show a failed lookup degrading cleanly, a "
            "local property calculation with its formula, and a comparison that "
            "explains which rule changed and why."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You integrated a heavy scientific library into a responsive, accessible browser interface."},
            {"role": "Full-stack engineer", "how_it_helps": "PubChem lookup, caching, local compute and the comparison flow form a complete application."},
            {"role": "Science software engineer", "how_it_helps": "You can explain the property calculations, their limits and the educational scope."},
        ],
        "build_guide": [
            {
                "title": "Choose the chemistry stack and scope",
                "summary": "Use a real library and state its limits before building the UI.",
                "steps": [
                    "Pick a browser-compatible chemistry library for parsing, properties and rendering, and verify its bundle size.",
                    "Define the supported inputs: SMILES and compound names, with clear errors for salts, mixtures and invalid strings.",
                    "Write the property list and the exact Lipinski thresholds you will display.",
                    "Add a visible educational disclaimer that this is not a medical or research decision tool.",
                ],
            },
            {
                "title": "Build input and structure resolution",
                "summary": "The same molecule can arrive as a name, a SMILES string or a PubChem record.",
                "steps": [
                    "Build a SMILES input with validation and a small example gallery.",
                    "Add compound-name lookup through PubChem with rate-limit handling and a cached response.",
                    "Normalize the molecule and store the canonical identifier so comparisons and caching are stable.",
                    "Show a clear error panel when lookup fails, including suggestions to try a SMILES string.",
                ],
            },
            {
                "title": "Compute and explain properties",
                "summary": "The educational value is in the explanation, not just the number.",
                "steps": [
                    "Compute molecular weight, logP, donors and acceptors with the chemistry library.",
                    "Render each Lipinski rule with the measured value, threshold, pass state and a plain-language note.",
                    "Add a property table with units and the source of each value.",
                    "Test a few known molecules against published values and document any differences.",
                ],
            },
            {
                "title": "Add 3D rendering and comparison",
                "summary": "Visual and side-by-side views turn a calculator into an explorer.",
                "steps": [
                    "Render the molecule in 3D with rotate, zoom and reset controls.",
                    "Add a two-molecule comparison with aligned property rows and highlighted differences.",
                    "Add substructure search over a small seeded library and show matching molecules.",
                    "Lazy-load the rendering and chemistry bundles so the initial page stays small.",
                ],
            },
            {
                "title": "Test performance and document the limits",
                "summary": "A heavy scientific bundle needs evidence that the app remains usable.",
                "steps": [
                    "Measure initial load, first molecule render and comparison time on a mid-range device.",
                    "Add tests for invalid SMILES, failed PubChem lookup and cache hits.",
                    "Document the property method, known limitations and educational scope in the README.",
                    "Record a demo that shows local computation, a rule explanation and a two-molecule comparison.",
                ],
            },
        ],
    },
    "manabi-web-resume-016": {
        "description": (
            "The complete lab accepts a pasted or fetched DNA or protein sequence, "
            "runs Needleman-Wunsch or Smith-Waterman and animates the scoring "
            "matrix and traceback. It also finds open reading frames, translates "
            "codons and maps restriction sites on the same sequence. Scoring "
            "controls change the alignment visibly.\n\n"
            "Finish with a shared tested algorithm core, rate-limited public "
            "sequence lookup, a cache and an explanation panel for every scoring "
            "choice. A reviewer should be able to paste a short sequence, step "
            "through the matrix, trace the best alignment and see why a gap "
            "penalty changed the result."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "The step-by-step matrix and traceback show advanced state and visualization work."},
            {"role": "Bioinformatics engineer", "how_it_helps": "Alignment, translation and ORF logic are directly relevant domain skills."},
            {"role": "Software engineer / educator", "how_it_helps": "You can explain a dynamic program and make its intermediate state understandable."},
        ],
        "build_guide": [
            {
                "title": "Implement the alignment core",
                "summary": "The algorithm must be testable without the animation.",
                "steps": [
                    "Define a scoring model with match, mismatch, gap-open and gap-extend values.",
                    "Implement global Needleman-Wunsch and local Smith-Waterman with a shared matrix and traceback layer.",
                    "Return the score, aligned sequences and the traceback path as data.",
                    "Add tests for identical, shifted, gapped and empty sequences against hand-checked results.",
                ],
            },
            {
                "title": "Build the step-through visualization",
                "summary": "The matrix is the teaching artifact, so make its state visible.",
                "steps": [
                    "Render the matrix with row and column labels, scores and the current cell highlight.",
                    "Add step, play, pause and reset controls that update from a precomputed trace, not a second implementation.",
                    "Show the recurrence for the current cell with the chosen predecessor highlighted.",
                    "Render the traceback path and the final alignment side by side.",
                ],
            },
            {
                "title": "Add ORF, translation and restriction tools",
                "summary": "One sequence input should power several small teaching tools.",
                "steps": [
                    "Implement six-frame translation with a clear codon table and stop-codon handling.",
                    "Find open reading frames above a configurable minimum length and show their strand and frame.",
                    "Map common restriction sites and show cut positions on the sequence.",
                    "Keep all tools operating on the same normalized sequence and share the input state.",
                ],
            },
            {
                "title": "Fetch public sequences safely",
                "summary": "External sequence data needs caching, validation and clear provenance.",
                "steps": [
                    "Add NCBI or UniProt lookup by accession with a server-side request and rate-limit handling.",
                    "Validate and normalize the returned sequence, and show the accession and source beside it.",
                    "Cache fetched sequences and handle invalid accessions and network failures with clear messages.",
                    "Allow pasted FASTA input and parse headers without losing the sequence.",
                ],
            },
            {
                "title": "Test the teaching path and document it",
                "summary": "The project succeeds when a learner can explain the result.",
                "steps": [
                    "Add tests for scoring changes that flip a gap placement or switch from global to local alignment.",
                    "Verify the ORF and translation tools against a short known sequence.",
                    "Document the scoring model, algorithm choice and public-data limits in the README.",
                    "Record a demo that steps through a matrix and explains one traceback decision.",
                ],
            },
        ],
    },
    "manabi-web-resume-017": {
        "description": (
            "The complete simulator builds a contact network of households, "
            "schools and workplaces, runs infection states over daily steps and "
            "adds vaccination, masking and school-closure interventions. The user "
            "can pause, step and change parameters mid-run while charts show "
            "infections, hospital demand and the reproduction number.\n\n"
            "Finish with a classic SIR comparison, an uncertainty view, a fit to "
            "a small case-count dataset and a visible assumptions panel. The demo "
            "should show two runs with the same starting conditions but different "
            "network structure, then explain why the peak changed."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You built a responsive simulation UI with charts, controls and long-running state."},
            {"role": "Data / scientific software engineer", "how_it_helps": "Network modelling, fitting and uncertainty display are directly relevant."},
            {"role": "Full-stack engineer", "how_it_helps": "The project combines simulation logic, data fitting and a complete interface."},
        ],
        "build_guide": [
            {
                "title": "Define the network and disease model",
                "summary": "The network is the intervention surface; the disease model is the time step.",
                "steps": [
                    "Define person, contact edge, setting, infection state and daily event records.",
                    "Generate a synthetic population with households, schools and workplaces, and document the contact assumptions.",
                    "Choose states such as susceptible, exposed, infectious, hospitalized, recovered and deceased.",
                    "Write the transition rules and parameters in one module with units and defaults.",
                ],
            },
            {
                "title": "Build the simulation loop",
                "summary": "Move the model into a worker before adding any UI complexity.",
                "steps": [
                    "Implement a daily step that updates states from contacts, recovery and intervention effects.",
                    "Add a seeded random generator so runs are reproducible.",
                    "Run the loop in a Web Worker and stream daily summaries to the UI.",
                    "Support pause, step, reset and parameter changes without rebuilding the page.",
                ],
            },
            {
                "title": "Add interventions and comparison",
                "summary": "Interventions should change explicit parameters, not hidden constants.",
                "steps": [
                    "Add vaccination coverage and timing, masking effectiveness and school-closure windows.",
                    "Show every active intervention and its parameter values beside the charts.",
                    "Implement a classic SIR run with the same population size for comparison.",
                    "Let the user clone a run and change one assumption to see the difference.",
                ],
            },
            {
                "title": "Fit a small real dataset",
                "summary": "A model that cannot meet data is only a toy animation.",
                "steps": [
                    "Load a small public case-count series and align its dates with simulation days.",
                    "Fit one or two parameters with a simple grid or least-squares search and show the fit quality.",
                    "Display uncertainty by running several parameter sets and shading the outcome range.",
                    "Label the result as an educational model, not a forecast.",
                ],
            },
            {
                "title": "Validate assumptions and demo the trade-offs",
                "summary": "The resume story is honest modelling, including what the model cannot say.",
                "steps": [
                    "Add tests for deterministic runs with a fixed seed and for intervention parameter changes.",
                    "Check that the SIR comparison and network run use consistent population and time units.",
                    "Document the contact assumptions, fitting limits and uncertainty method in the README.",
                    "Record a demo that compares two networks and explains the peak difference.",
                ],
            },
        ],
    },
    "manabi-web-resume-018": {
        "description": (
            "The complete lab draws a one-dimensional potential barrier or well, "
            "launches a wave packet and solves the time-dependent Schrodinger "
            "equation on a configurable grid. It shows probability density and "
            "the real and imaginary parts of the wave function, then compares "
            "measured transmission with the analytic rectangular-barrier result.\n\n"
            "Finish with a stable numerical scheme, visible grid and time-step "
            "controls, WASM or GPU acceleration and a validation panel that shows "
            "when the approximation leaves tolerance. The demo should show a "
            "wave packet partially tunneling, reflect, and explain the effect of "
            "barrier width and energy."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You built a real-time scientific visualization with performance constraints."},
            {"role": "Web performance engineer", "how_it_helps": "WASM or GPU compute for a numerical solver is a strong performance story."},
            {"role": "Scientific software engineer", "how_it_helps": "You can discuss numerical stability, validation and approximation limits."},
        ],
        "build_guide": [
            {
                "title": "Choose the numerical scheme",
                "summary": "Stability and boundary conditions decide whether the animation means anything.",
                "steps": [
                    "Pick a time-dependent 1D solver approach and document its stability condition.",
                    "Define the grid, time step, spatial domain and absorbing boundaries.",
                    "Implement a Gaussian wave packet initial state and normalize it.",
                    "Write a small command-line or test harness that prints total probability over time.",
                ],
            },
            {
                "title": "Implement the solver core",
                "summary": "Get a correct numerical result before building the visual layer.",
                "steps": [
                    "Implement the update step for the chosen scheme with real and imaginary components kept separate.",
                    "Add a potential barrier and well that can be changed without recompiling the core.",
                    "Track probability conservation and warn when it drifts beyond a threshold.",
                    "Test the free-particle case and a rectangular barrier against known behavior.",
                ],
            },
            {
                "title": "Move compute to WASM or the GPU",
                "summary": "A smooth animation is part of the teaching value.",
                "steps": [
                    "Profile the plain JavaScript solver and identify the update loop as the bottleneck.",
                    "Move the update loop to WebAssembly or a GPU shader and copy only the visible field back to the UI.",
                    "Keep the grid size and time step user-configurable, with a warning for unstable combinations.",
                    "Add a fallback path for browsers without the accelerated backend.",
                ],
            },
            {
                "title": "Build the interactive lab",
                "summary": "The user should change the experiment and understand the response.",
                "steps": [
                    "Render probability density and the real and imaginary parts with a clear legend and axis labels.",
                    "Add controls for barrier height, width, packet energy and initial position.",
                    "Add play, pause, step and reset controls, plus a live time readout.",
                    "Show transmission and reflection measurements from the simulated field.",
                ],
            },
            {
                "title": "Validate against the analytic result",
                "summary": "The tolerance panel is what separates a lab from a demo.",
                "steps": [
                    "Compute analytic transmission for a rectangular barrier and compare it with the measured simulation result.",
                    "Show the difference, the tolerance and a warning when the grid is too coarse.",
                    "Test probability conservation and a few barrier widths, and document the error trend.",
                    "Record a demo that changes barrier width and explains the tunneling change.",
                ],
            },
        ],
    },
    "manabi-web-resume-019": {
        "description": (
            "The complete project is a small React-like library with element "
            "creation, a virtual DOM, keyed reconciliation, function components, "
            "state and effect hooks, a scheduler and a small event system. A demo "
            "app exercises list reordering, conditional rendering, effects and "
            "state updates against the library.\n\n"
            "Finish with focused tests for each layer, a benchmark against React "
            "for mount and keyed-list updates, and a short design note that "
            "explains the differences from React. The strongest demo opens a "
            "debug view showing the work loop, the previous and next trees and "
            "the exact nodes reused during a keyed update."
        ),
        "target_roles": [
            {"role": "Frontend engineer", "how_it_helps": "You can explain rendering, reconciliation and hook semantics from implementation experience."},
            {"role": "UI platform engineer", "how_it_helps": "A small renderer, scheduler and effect system are the core of UI platform work."},
            {"role": "Full-stack engineer", "how_it_helps": "The project shows deep client-side architecture and test discipline."},
        ],
        "build_guide": [
            {
                "title": "Build elements and the first renderer",
                "summary": "Start with a tree that renders once before adding updates.",
                "steps": [
                    "Define the element shape and a createElement helper with props and children.",
                    "Write the DOM renderer for host elements, text nodes, fragments and basic props.",
                    "Add tests for nested children, null children, attributes and event listeners.",
                    "Build a static demo page that renders through the library only.",
                ],
            },
            {
                "title": "Add reconciliation and keys",
                "summary": "The update path is the project; a single render is not enough.",
                "steps": [
                    "Implement a diff that compares previous and next element trees and patches the DOM.",
                    "Add keyed child reconciliation and tests for insert, remove, reorder and replace.",
                    "Handle component boundaries and props changes without remounting every subtree.",
                    "Build a debug panel that shows the previous tree, next tree and reused nodes.",
                ],
            },
            {
                "title": "Add function components, hooks and scheduling",
                "summary": "State and effects need a defined order and a work loop.",
                "steps": [
                    "Implement function components and component instances with stable hook slots.",
                    "Add useState with queued updates and a scheduler that batches work.",
                    "Add useEffect with dependency checks, cleanup and a defined run order.",
                    "Test re-renders, conditional hooks, cleanup and state updates inside effects.",
                ],
            },
            {
                "title": "Add events and the demo app",
                "summary": "A library becomes believable when a real app runs on it.",
                "steps": [
                    "Implement event wiring and cleanup for the supported event types.",
                    "Build a demo with a keyed list, a form, conditional panels and an effect that syncs a document title.",
                    "Add a stress control that inserts, moves and removes many rows.",
                    "Compare the observable behavior with the same demo written in React.",
                ],
            },
            {
                "title": "Benchmark, document and explain",
                "summary": "The resume claim is understanding, not replacing React.",
                "steps": [
                    "Benchmark initial mount and a 1,000-row keyed reorder against React under the same conditions.",
                    "Document where the library differs from React and which guarantees it does not provide.",
                    "Write a design note on the scheduler, reconciliation and hooks.",
                    "Record a demo of the debugger showing a keyed update and one effect cleanup.",
                ],
            },
        ],
    },
    "manabi-web-resume-020": {
        "description": (
            "The finished project implements a real Git subset: content-addressed "
            "blobs, trees and commits with SHA-1 hashes, a staging index, commit, "
            "log, branch and checkout, line diff and a three-way merge with "
            "conflict markers. A small web view reads the object store and draws "
            "the commit graph and the object changes behind each command.\n\n"
            "Finish with compatibility tests that read repositories created by "
            "real Git, a merge-base fixture and a clear explanation of what the "
            "implementation does not support. The demo should create a commit, "
            "switch branches, merge a clean change and then show a conflicting "
            "merge with base, ours and theirs in the web view."
        ),
        "target_roles": [
            {"role": "Backend engineer", "how_it_helps": "Content-addressed storage, object graphs and merge logic are strong systems fundamentals."},
            {"role": "Developer tools engineer", "how_it_helps": "Git internals and command behavior are directly relevant to tooling work."},
            {"role": "Full-stack engineer", "how_it_helps": "You built the core engine and a web view that makes it inspectable."},
        ],
        "build_guide": [
            {
                "title": "Build the object store",
                "summary": "Everything else depends on getting blobs, trees and commits exactly right.",
                "steps": [
                    "Implement blob, tree and commit writing with the real object header, SHA-1 hash and zlib compression.",
                    "Implement object reading and walking, including nested trees and commit parents.",
                    "Add tests that read objects written by real Git and verify the hashes match.",
                    "Expose a small debug command that prints the object type, hash and content ladder.",
                ],
            },
            {
                "title": "Add the index and core commands",
                "summary": "The index is the bridge between the working tree and a commit.",
                "steps": [
                    "Implement index add, remove and status with file mode, path, size and hash entries.",
                    "Implement commit, log and branch creation on top of the object store.",
                    "Add checkout for a branch or commit, including restoring and removing files from the working tree.",
                    "Test add, commit, log, branch and checkout against a simple real repository.",
                ],
            },
            {
                "title": "Add diff and three-way merge",
                "summary": "The merge path is the hardest and most valuable part.",
                "steps": [
                    "Implement line diff between two blobs with a stable output format.",
                    "Find the merge base by walking commit parents and implement three-way file merge for the base, ours and theirs.",
                    "Write conflict markers when both sides change the same region, and keep clean changes automatic.",
                    "Add fixtures for clean merge, conflict, delete-vs-edit and add-vs-add cases.",
                ],
            },
            {
                "title": "Build the web inspection view",
                "summary": "The web page should explain the object graph, not just print logs.",
                "steps": [
                    "Read the repository and expose commits, parents, trees and refs to the web view.",
                    "Draw the commit graph with branch labels and highlight the selected commit.",
                    "For each commit, show the tree diff and the object hashes behind the changed files.",
                    "Add a merge view that shows base, ours, theirs and the resulting conflict markers.",
                ],
            },
            {
                "title": "Prove compatibility and document limits",
                "summary": "Real Git compatibility is the strongest evidence for this project.",
                "steps": [
                    "Clone or create a small repository with real Git and run your reader against it.",
                    "Compare your log, diff and merge output with Git for the same fixture and document intentional differences.",
                    "Write the supported command matrix and unsupported features in the README.",
                    "Record a demo showing a clean merge and a conflicting merge in the web view.",
                ],
            },
        ],
    },
    "manabi-web-resume-017": {
        "description": (
            "The complete platform turns the simulation into a saved, shareable "
            "experiment. Users build a custom population, choose SIR or SEIR, "
            "combine interventions with separate timing and effectiveness, and "
            "pause, step or change parameters mid-run without losing the run. A "
            "comparison view puts several scenarios beside each other and reports "
            "peak infections, total infections, recovery rates and outbreak "
            "duration.\n\n"
            "Keep the simulation engine in its own module and run it in a Web "
            "Worker so long simulations never block the interface. Add a seeded "
            "random generator so runs can be reproduced, then use repeated runs "
            "with different seeds to show an outcome range instead of a single "
            "line. Import a small public case-count dataset, fit one or two "
            "parameters, and display observed data beside the simulated curve "
            "with the fitting method and dataset limits stated in the UI.\n\n"
            "Finish with accounts, saved configurations, experiment history, "
            "public share links and downloadable reports. The best demo builds a "
            "population, runs a baseline and one intervention, compares the "
            "curves, changes a parameter mid-run, saves the experiment and opens "
            "the share link."
        ),
        "target_roles": [
            {"role": "Full-stack Engineer", "how_it_helps": "Developed user accounts, experiment management, simulation APIs, and persistent result storage. Connected a browser-based simulation engine with backend services and a relational database."},
            {"role": "Backend Engineer", "how_it_helps": "Designed APIs for experiment management, dataset uploads, and simulation result storage. Implemented validation, experiment versioning, and background processing, and modelled users, configurations and simulation results."},
            {"role": "Data / Scientific Software Engineer", "how_it_helps": "Implemented graph-based disease transmission models and statistical comparisons. Worked with stochastic simulations, reproducible random seeds, parameter estimation, and uncertainty visualization."},
        ],
        "build_guide": [
            {
                "title": "Define the population and disease models",
                "summary": "Start with the simulation logic before building the dashboard.",
                "steps": [
                    "Define the core entities: individual, contact edge, household, school, workplace, infection state, and simulation event.",
                    "Build a synthetic population generator that creates individuals and connects them through different social settings.",
                    "Define infection states such as susceptible, exposed, infectious, and recovered. Add hospitalization or death only if the model needs them.",
                    "Implement a classic SIR model and an SEIR model with clearly defined transition rules.",
                    "Define disease parameters such as transmission probability, incubation period, infectious duration, and initial infected population.",
                    "Document the assumptions behind contact frequency, population distribution, and disease transmission.",
                ],
            },
            {
                "title": "Build the simulation engine",
                "summary": "The simulation engine should be independent of the frontend.",
                "steps": [
                    "Implement daily simulation steps that evaluate contacts and update infection states.",
                    "Calculate transmission probabilities using the contact structure and configured disease parameters.",
                    "Add a seeded random number generator so experiments can be reproduced.",
                    "Implement vaccination, masking, and school closure as configurable interventions rather than hardcoded conditions.",
                    "Move the simulation engine into a Web Worker and send progress updates to the main application.",
                    "Add pause, resume, reset, and single-step execution controls.",
                    "Allow parameter changes during execution, with a clear distinction between parameters that can change immediately and those requiring a new simulation run.",
                ],
            },
            {
                "title": "Build the interactive dashboard",
                "summary": "Turn the simulation engine into something users can understand and control.",
                "steps": [
                    "Create a dashboard where users can configure population size, disease parameters, and initial infection count.",
                    "Add controls for starting, pausing, resuming, and resetting simulations.",
                    "Display the number of susceptible, exposed, infectious, and recovered individuals over time.",
                    "Build interactive epidemic curves showing daily infections and cumulative cases.",
                    "Add a contact-network visualization that highlights infected individuals and transmission connections.",
                    "Display active interventions and their configuration alongside the simulation.",
                    "Handle loading states, simulation errors, invalid parameters, and large population limits.",
                ],
            },
            {
                "title": "Add intervention experiments and scenario comparison",
                "summary": "This phase makes the platform useful for exploring different strategies.",
                "steps": [
                    "Allow users to enable and configure vaccination, masking, and school closure.",
                    "Support intervention timing, coverage, and effectiveness as separate parameters.",
                    "Create a baseline simulation without interventions.",
                    "Allow users to duplicate an experiment and modify selected parameters.",
                    "Compare multiple scenarios using peak infections, total infections, outbreak duration, and other model metrics.",
                    "Run repeated simulations with different random seeds and visualize the range of outcomes.",
                    "Ensure comparisons use consistent initial conditions and clearly display any differences in assumptions.",
                ],
            },
            {
                "title": "Add real-world data and model fitting",
                "summary": "Connect the simulation to actual case-count datasets without presenting the results as reliable forecasts.",
                "steps": [
                    "Allow users to import a small public case-count dataset in CSV format.",
                    "Validate the uploaded data, including date formats, missing values, and duplicate records.",
                    "Align observed case counts with simulation timelines.",
                    "Implement a basic parameter-fitting method, such as grid search or least-squares optimization, to find parameters that produce a closer fit.",
                    "Display observed case counts alongside simulated curves.",
                    "Run multiple parameter combinations to demonstrate how different assumptions can produce similar-looking curves.",
                    "Clearly document the fitting method, uncertainty, dataset limitations, and educational scope of the model.",
                ],
            },
            {
                "title": "Add accounts and experiment management",
                "summary": "This phase gives the project its full-stack functionality.",
                "steps": [
                    "Implement user registration, login, and protected dashboard routes.",
                    "Design database tables for users, experiments, simulation configurations, results, and imported dataset metadata.",
                    "Allow users to save, rename, duplicate, and delete experiments.",
                    "Store simulation configurations and result summaries so users can revisit previous work.",
                    "Add public sharing links for selected experiments, with appropriate access controls.",
                    "Build an experiment history page with filters and sorting.",
                    "Add downloadable experiment reports containing charts, parameters, and model assumptions.",
                ],
            },
            {
                "title": "Testing, validation, and deployment",
                "summary": "Finish by making the platform reliable and easy to evaluate.",
                "steps": [
                    "Test disease-state transitions, transmission probabilities, and intervention effects.",
                    "Verify that fixed seeds produce reproducible simulation results.",
                    "Test simulation performance with different population sizes and network structures.",
                    "Check that long-running simulations do not freeze the frontend.",
                    "Validate API inputs, uploaded datasets, and access permissions.",
                    "Document model assumptions, known limitations, API endpoints, and setup instructions.",
                    "Deploy the frontend and backend, configure persistent storage, and provide sample experiments for reviewers.",
                ],
            },
        ],
    },
}
