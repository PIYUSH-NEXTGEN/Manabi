"""Plain-language overrides for the MANABI web development resume briefs."""

OVERRIDES = {
    "manabi-web-resume-002": {
        "summary": (
            "Build a public issue tracker for local civic problems such as potholes, broken "
            "streetlights and missed garbage collection. Residents send a photo and a location. "
            "The system groups duplicates, assigns a category and department, and tracks each "
            "issue against a service-level timer. Residents, municipal staff and ward offices "
            "all use it.\n\n"
            "Duplicate detection can start simple. Bucket reports by rounded location, compare "
            "their text with a similarity score and check how close they are in time. Tune the "
            "threshold on a small labelled set so nearby but different problems stay apart. The "
            "rest is careful product logic: an audit trail, clear assignment rules, an SLA clock "
            "that pauses and escalates correctly, and a moderation path for bad reports."
        ),
        "who_affected": (
            "Residents who report local problems, municipal staff who handle complaints and ward "
            "offices that track service levels."
        ),
        "why_matters": (
            "Duplicate reports hide the real backlog, and a missed SLA turns a small civic "
            "problem into a long complaint."
        ),
        "approaches": [
            "Store reports with location, category, photo and a timestamped status history.",
            "Build duplicate candidates from nearby location buckets plus text similarity.",
            "Assign departments with configurable category rules and start an SLA timer.",
            "Give staff a merge, split and moderation view so they can correct automated grouping.",
        ],
        "resume_kit": {
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "Residents submit reports, staff see a queue and each report has a category, status and SLA deadline.",
                    "checks": [
                        "A report captures a photo, a location, a category and a short description.",
                        "Staff can move a report through open, in progress and resolved states.",
                        "Each report shows an SLA deadline and whether it is close to breaching.",
                        "A public page lists issues without names, emails or precise addresses.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Nearby reports of the same problem collapse into one issue, and staff can fix the grouping when automation is wrong.",
                    "checks": [
                        "Location buckets and text similarity suggest duplicates with a visible score.",
                        "Staff can merge duplicates and split a bad merge without losing the original reports.",
                        "The audit trail records who changed status, when and why.",
                        "The public page groups resolved issues by ward and shows average resolution time.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You built the public intake, staff workflow, duplicate logic and reporting layer end to end.",
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": "Duplicate matching, SLA state machines, audit records and privacy rules are practical backend design work.",
                },
                {
                    "role": "Product engineer",
                    "how_it_helps": "You can explain the trade-off between false merges and a duplicate backlog, which is the central product problem.",
                },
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
                    "example": "Added staff merge and split controls. False duplicate matches could be corrected without deleting either resident's report.",
                },
            ],
            "interview_points": [
                {
                    "question": "How did you tune duplicate detection?",
                    "answer": "I started with a labelled sample and tried location buckets plus text similarity. I looked at false merges separately from missed duplicates. A false merge hides a distinct problem, so I chose a conservative threshold and added a staff correction screen.",
                },
                {
                    "question": "How does the SLA clock work?",
                    "answer": "The clock starts when a report is accepted and lands in the right category. Status changes are stored with timestamps. Paused states such as waiting on a resident stop the clock. The deadline is recalculated from the stored history instead of a single mutable field.",
                },
                {
                    "question": "What is public and what is private?",
                    "answer": "The public page shows category, status, rough area and resolution time. It hides names, contact details, precise coordinates and photos that could identify someone. Staff see the full report after signing in.",
                },
            ],
            "differentiators": [
                "A correction path for duplicate detection instead of pretending the classifier is always right.",
                "An SLA model built on an auditable status history, not a mutable due date.",
                "A public page designed around privacy, not a second admin table.",
            ],
        },
        "build_guide": [
            {
                "title": "Model reports, issues and service levels",
                "summary": "Keep a resident report separate from the issue staff work on. That split makes duplicate handling possible.",
                "steps": [
                    "Define report, issue, status event, department, category and SLA policy records. A report can point at one issue. An issue can have many reports.",
                    "Store rough location for public views and precise coordinates for staff. Write down the rule for what leaves the building.",
                    "Write the status transition table: open, triaged, assigned, in progress, paused, resolved and reopened. Record who changed it, when and why.",
                    "Seed three wards, five categories, department routing rules and a small set of duplicate and non-duplicate reports.",
                ],
            },
            {
                "title": "Build intake and duplicate candidates",
                "summary": "Accept reports quickly, then score possible duplicates without merging them silently.",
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
                    "Add merge and split actions that move reports between issues without deleting either report or its history.",
                    "Compute the SLA deadline from stored status events. Pause on waiting states and escalate when the remaining time crosses a threshold.",
                    "Add a moderation action for abusive or invalid reports, with a reason that appears in the audit log.",
                ],
            },
            {
                "title": "Build the public status experience",
                "summary": "The public page should show progress without turning residents into a data source for harassment.",
                "steps": [
                    "Publish a map and list that show category, rough area, status and resolution time while hiding names, contacts and exact addresses.",
                    "Show a resolved-this-month summary by ward with average time to resolution and the number of open issues.",
                    "Make the public page read from a projection with only public fields, not from the staff table with hidden columns.",
                    "Add a simple report lookup by reference code so a resident can follow their issue without an account.",
                ],
            },
            {
                "title": "Test corrections, privacy and the demo",
                "summary": "The correction path is what makes duplicate detection trustworthy.",
                "steps": [
                    "Test a false merge and a false split, including the audit entries and the public counts after each correction.",
                    "Add SLA tests for pause, resume, breach and overnight and weekend boundaries.",
                    "Review every public API response for leaked personal data. Add a test that fails if a private field appears.",
                    "Write an operator guide and a demo script covering intake, duplicate merge, correction, resolution and the public report.",
                ],
            },
        ],
    },
    "manabi-web-resume-003": {
        "summary": (
            "Build a search tool for developers who want a useful first contribution. It queries "
            "GitHub issues labelled for beginners, filters by language and topic, and ranks "
            "repositories by signs that predict a good first experience: recent activity, a "
            "contributing guide, issue response time and how often maintainers close outside "
            "pull requests. New contributors, maintainers and bootcamp mentors use it.\n\n"
            "The ranking explanation is the interesting part. Every score shows its inputs so a "
            "user can tell whether a repository is friendly or simply popular. Add filters for "
            "language, label, recent activity and minimum stars. Test the ranking against a "
            "small set of repositories you have actually read."
        ),
        "who_affected": (
            "New contributors looking for a first pull request, maintainers who label beginner "
            "issues and bootcamp mentors."
        ),
        "why_matters": (
            "A welcoming issue list turns curiosity into a merged pull request. A bad pick "
            "wastes days and discourages new contributors."
        ),
        "approaches": [
            "Search GitHub issues by label, language and recency, then fetch repository metadata in batches.",
            "Cache API responses with ETags and show when cached data was last refreshed.",
            "Rank repositories with signals you can explain: activity, contributing guide, response time and issue turnover.",
            "Let users save issues and track their own contribution progress.",
        ],
        "resume_kit": {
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
                        "The ranking shows the exact signals behind each score, with more than a bare number.",
                        "Conditional requests and caching reduce repeated API calls and display cache age.",
                        "Users can filter by recent activity, stars, labels and language.",
                        "A saved issue shows a simple progress state: saved, opened, first comment, pull request opened.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "You combined an external API, caching, ranking and user state in one product.",
                },
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "The filters, score explanations and saved-item pipeline show practical UI work with live third-party data.",
                },
                {
                    "role": "Developer experience engineer",
                    "how_it_helps": "The project makes contribution paths clearer, which is core developer-experience work.",
                },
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
                    "answer": "I use signals I can explain: recent commits and issue activity, a contributing guide, how fast maintainers answer beginner issues and whether issues get closed. I show each signal so the user can ignore a score they disagree with.",
                },
                {
                    "question": "How do you handle GitHub rate limits?",
                    "answer": "I cache responses with ETags and batch repository lookups instead of one request per card. I page only what the user needs and back off when the remaining quota is low. The UI shows cached data and its age instead of failing silently.",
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
        "build_guide": [
            {
                "title": "Design the search and ranking contract",
                "summary": "Decide what a good first contribution means before you call the API.",
                "steps": [
                    "List the signals you will show: recent commit activity, issue response time, contributing guide, label quality and stars. Give each one a clear input and weight.",
                    "Define the result shape: issue, repository, language, labels, last activity, score and the signal breakdown.",
                    "Write down the empty, rate-limited and stale-cache states so the UI does not treat them as success.",
                    "Create a small evaluation sheet with 15-20 repositories you have inspected and a note on whether each was welcoming.",
                ],
            },
            {
                "title": "Build the GitHub client and cache",
                "summary": "The wrapper has to respect pagination, rate limits and conditional requests.",
                "steps": [
                    "Build the search and repository lookup calls with pagination and a server-side token. Keep the token out of the browser.",
                    "Cache responses with ETags and a fetched-at timestamp. Serve cached data with an age label when the API refuses or rate-limits.",
                    "Batch repository metadata fetches instead of one request per card. Store only the fields the ranking and UI need.",
                    "Add backoff and a clear error object for unauthorized, rate-limited and partial-response cases.",
                ],
            },
            {
                "title": "Implement explainable ranking",
                "summary": "Every score should be rebuildable from inputs the user can see.",
                "steps": [
                    "Compute each signal on its own and normalize it against the current result set or a documented range.",
                    "Combine the signals into one score, then show a breakdown with the raw value and the points each one added.",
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
                "summary": "The ranking is the claim. The evaluation is the evidence.",
                "steps": [
                    "Add tests for cache hits, rate-limit fallback, filter combinations and pipeline transitions.",
                    "Write a short evaluation note with the repositories inspected, the false positives and the final thresholds.",
                    "Document the API limits, caching policy and how to run the app with a personal token locally.",
                    "Record a demo that searches, explains a score, saves an issue and moves it to pull-request-opened.",
                ],
            },
        ],
    },
}
