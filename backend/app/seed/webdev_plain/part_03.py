"""Plain-language overrides for MANABI Web Dev resume briefs 011 to 015."""

OVERRIDES = {
    "manabi-web-resume-011": {
        "summary": "Build and publish a small TypeScript package that turns durations like 90, 1h 30m or 2 days 4 hours into clean text and reads them back. Developers can install it from npm or a tarball and use it in browser or Node code.\n\nThe work is mostly in the edges. You ship ESM and CommonJS builds, generated type declarations and source maps, then test negative values, decimal hours, rounding and bad input. CI runs the tests and a bundle-size check, and every version gets a changelog and an automated release.",
        "who_affected": "Frontend and Node developers who need a small typed utility, and maintainers who count on predictable releases.",
        "why_matters": "Small utilities spread through teams, so tests, types and release automation decide whether they save time or become a maintenance burden.",
        "approaches": [
            "Pick one narrow problem and define a small typed API with clear error behavior.",
            "Build ESM and CommonJS outputs with generated declarations and source maps.",
            "Test the edge cases in CI and check bundle size or benchmarks.",
            "Automate releases, changelog entries and publishing to npm.",
        ],
        "resume_kit": {
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A typed utility with tests, a README and a package build that another project can install.",
                    "checks": [
                        "The package exposes a small API with generated type declarations.",
                        "Unit tests cover normal, boundary and invalid inputs.",
                        "A local consumer can install the built package and use it.",
                        "The README shows install steps, usage and one limitation.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "The package ships both module formats, releases on its own and has a written compatibility policy.",
                    "checks": [
                        "ESM and CommonJS builds both work in a small smoke-test consumer.",
                        "CI runs tests, type checks and a build on every pull request.",
                        "Release automation creates version tags and changelog entries.",
                        "The README lists browser and Node support, bundle size or benchmark results.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "You can show typed API design, package use and compatibility work that frontend teams rely on.",
                },
                {
                    "role": "Library / platform engineer",
                    "how_it_helps": "Build outputs, types, compatibility policy and releases are the core of library upkeep.",
                },
                {
                    "role": "Developer experience engineer",
                    "how_it_helps": "Docs, examples, bundle-size checks and release automation are direct developer-experience work.",
                },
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
                    "answer": "Different consumers use different module systems. A dual build saves them from a bundler workaround. I test both in a small consumer project, because a build that compiles can still fail when someone imports it.",
                },
                {
                    "question": "How do you decide the API surface?",
                    "answer": "I start from one real use case. I expose the smallest set of functions that solves it and hold off on options until a second real case needs them. A narrow API is easier to test, document and keep stable.",
                },
                {
                    "question": "How do you handle breaking changes?",
                    "answer": "Semantic versioning, a changelog and a clear compatibility note. A breaking change gets a major version and a migration example. Automation creates the release, but I read the changelog before I publish.",
                },
            ],
            "differentiators": [
                "A real installable package with both module formats, instead of a local helper file.",
                "Automated releases and a compatibility policy, instead of a bare version number.",
                "Tests and docs for the edge cases consumers actually hit.",
            ],
        },
        "build_guide": [
            {
                "title": "Define the API and compatibility policy",
                "summary": "A small package needs a sharp promise about what it will and will not do.",
                "steps": [
                    "Write the two or three exported functions and their input and output types before you write implementation code.",
                    "Decide the supported runtimes, module formats and TypeScript versions, plus the semantic-versioning policy.",
                    "List clear non-goals such as time zones, localization or calendar math, so the scope stays narrow.",
                    "Write a short design note with examples and the error behavior for invalid input.",
                ],
            },
            {
                "title": "Implement and test the utility",
                "summary": "The code is small. The edge cases are the project.",
                "steps": [
                    "Implement the parser and formatter as pure functions with no dependencies.",
                    "Add tests for zero, negative, decimal, overflow, whitespace, mixed units and malformed input.",
                    "Add property-style or table-driven tests for round-trip parsing and formatting.",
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
                    "Check the published file list and keep only the build, types, README and license.",
                ],
            },
            {
                "title": "Add CI, releases and documentation",
                "summary": "A package is a maintenance product, not a folder of helpers.",
                "steps": [
                    "Run lint, typecheck, tests and the tarball smoke test in CI on every pull request.",
                    "Set up conventional commits, changelog generation and a release workflow that publishes only after checks pass.",
                    "Write a README with install, API reference, examples, error behavior and a compatibility table.",
                    "Add a CONTRIBUTING note and a versioned upgrade example, so consumers know how to handle breaking changes.",
                ],
            },
            {
                "title": "Publish and prove consumption",
                "summary": "The final proof is another project using the package.",
                "steps": [
                    "Publish a dry-run tarball and inspect the contents before you release.",
                    "Publish version 1.0.0 and install it into a small demo app that uses the formatter in a real UI.",
                    "Record the bundle-size result and add it to the README.",
                    "Link the release, changelog and demo from the repo description.",
                ],
            },
        ],
    },
    "manabi-web-resume-014": {
        "summary": "Build a physics sandbox for planning spacecraft transfers between orbits. A user picks a start and a target orbit, compares Hohmann and bi-elliptic transfers and sees the delta-v each burn needs.\n\nThen the trajectory runs through an RK4 integrator under point-mass gravity, not a scripted animation. The heavy math runs in a Web Worker so the page stays responsive, and the UI shows step size, energy drift and simulated time. A JPL Horizons case checks the numbers.",
        "who_affected": "Students, space enthusiasts and educators who explore orbital mechanics and mission design.",
        "why_matters": "A visible trajectory that hides integration error teaches the wrong lesson, so validation and an error readout make the sandbox trustworthy.",
        "approaches": [
            "Compute Hohmann and bi-elliptic transfer delta-v with the analytic formulas.",
            "Propagate the state with RK4 under point-mass gravity in a Web Worker.",
            "Show step size, energy drift and simulated time next to the trajectory.",
            "Check a simple case against JPL Horizons and add one gravity-assist scenario.",
        ],
        "resume_kit": {
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A user compares Hohmann and bi-elliptic delta-v for two circular orbits and sees the simulated transfer.",
                    "checks": [
                        "The app computes delta-v for both transfer types from the chosen orbits.",
                        "The transfer animates from the integrated state, not from a fixed path.",
                        "The user can change the start and target orbit radii and see the result update.",
                        "A clear label explains the units and assumptions.",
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
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "You built a responsive simulation UI around real numerical work.",
                },
                {
                    "role": "Scientific software engineer",
                    "how_it_helps": "You can explain integrators, error and validation against an outside reference.",
                },
                {
                    "role": "Game / graphics engineer",
                    "how_it_helps": "Trajectory rendering, camera controls and worker-driven updates are hands-on graphics work.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a mission trajectory sandbox that compared Hohmann and bi-elliptic delta-v and integrated transfers with RK4 in a Web Worker.",
                    "example": "Built a mission trajectory sandbox that compared Hohmann and bi-elliptic delta-v and integrated each transfer with RK4 in a Web Worker without blocking the UI.",
                },
                {
                    "bullet": "Validated simulated positions against JPL Horizons and showed integration error instead of hiding it.",
                    "example": "Validated a reference trajectory against JPL Horizons within a stated tolerance and displayed energy drift, so users could judge the simulation.",
                },
                {
                    "bullet": "Added an inspectable gravity-assist scenario on top of the transfer planner.",
                    "example": "Added a gravity-assist scenario that changed the trajectory and let users inspect the orbital elements before and after the assist.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why use RK4 instead of a simple Euler step?",
                    "answer": "Euler builds up error quickly in orbital motion, and that shows up as drift in energy and position. RK4 gives much better accuracy for about the same step size. I still show the error, because numerical integration is an approximation and not truth.",
                },
                {
                    "question": "Why run the simulation in a Web Worker?",
                    "answer": "Integration and rendering compete for the main thread. A worker keeps the interface responsive while the state propagates. The worker sends position samples or state updates, and the UI draws them.",
                },
                {
                    "question": "How did you validate the physics?",
                    "answer": "I used a simple case with known inputs, compared positions with JPL Horizons over a fixed interval and stated the tolerance. I also checked how energy behaved and made the assumptions visible in the UI.",
                },
            ],
            "differentiators": [
                "A real integrator with visible error, instead of a canned animation.",
                "Validation against an outside reference source.",
                "Worker-based simulation that keeps the UI responsive.",
            ],
        },
        "build_guide": [
            {
                "title": "Define the orbital model and units",
                "summary": "Most simulation bugs are unit bugs or mismatched frames.",
                "steps": [
                    "Choose the central body, gravitational parameter, distance unit and time unit, and document them in one constants module.",
                    "Represent state as position and velocity, and define the coordinate frame used for rendering.",
                    "Implement circular-orbit helpers for radius, speed and period, with tests.",
                    "Write the Hohmann and bi-elliptic delta-v formulas with worked examples before you build the UI.",
                ],
            },
            {
                "title": "Build transfer comparison",
                "summary": "The user needs to understand the trade before the animation starts.",
                "steps": [
                    "Create inputs for start radius, target radius and transfer type, with clear ranges and units.",
                    "Compute total delta-v, burn count and transfer time for Hohmann and bi-elliptic transfers.",
                    "Show a side-by-side comparison with the assumptions and the point where one becomes cheaper.",
                    "Add validation for impossible or degenerate orbits instead of returning NaN.",
                ],
            },
            {
                "title": "Implement the RK4 propagator",
                "summary": "The trajectory has to come from the integrator, not a scripted path.",
                "steps": [
                    "Implement an RK4 step for point-mass gravity with a configurable time step.",
                    "Track energy and angular momentum, so drift can be shown honestly.",
                    "Move integration into a Web Worker and stream state samples back with a cancel path.",
                    "Add step-size controls and show what happens to energy error as the step grows.",
                ],
            },
            {
                "title": "Render and control the trajectory",
                "summary": "The visual layer should make the physics easy to inspect.",
                "steps": [
                    "Render the central body, orbit paths, burns and the moving spacecraft on a 3D scene.",
                    "Add camera controls, pause, play, speed and a timeline scrubber.",
                    "Show burn markers with delta-v and time, and highlight the current orbital state.",
                    "Keep rendering separate from the worker, so the UI stays responsive during a long run.",
                ],
            },
            {
                "title": "Validate, document and demo",
                "summary": "A trajectory that ignores error teaches the wrong lesson.",
                "steps": [
                    "Test the analytic transfer delta-v against hand calculations.",
                    "Validate one simple propagated state against a JPL Horizons reference within a stated tolerance.",
                    "Add one gravity-assist scenario, or clearly document it as an extension.",
                    "Write the assumptions, error display and validation results in the README, then record the comparison demo.",
                ],
            },
        ],
    },
    "manabi-web-resume-015": {
        "summary": "Build a browser tool where a user types or draws a molecule, sees it in 3D and gets basic properties computed on the page. That covers molecular weight, logP, hydrogen-bond donors and acceptors, plus a Lipinski rule-of-five verdict in plain words.\n\nA real chemistry library does the math, so the numbers hold up better than a hand-written table. Structures come from SMILES or PubChem lookups, which need caching and respect for rate limits. The heavy chemistry bundle loads only when someone opens the explorer, so the first page stays fast.",
        "who_affected": "Chemistry students, educators and early-stage researchers who check basic drug-likeness properties.",
        "why_matters": "Property calculations are easy to get subtly wrong, so a transparent explorer built on a tested library teaches the rules and shows its assumptions.",
        "approaches": [
            "Parse a SMILES string or resolve a compound name through PubChem, then draw the molecule in 3D.",
            "Compute weight, logP, donors, acceptors and Lipinski checks with a real chemistry library.",
            "Load the heavy chemistry bundle lazily and cache resolved structures.",
            "Add substructure search and a two-molecule comparison with plain-language notes.",
        ],
        "resume_kit": {
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": "A SMILES string renders in 3D and shows the five Lipinski properties with a clear verdict.",
                    "checks": [
                        "The app parses a valid SMILES string and renders a 3D structure.",
                        "Molecular weight, logP, donors and acceptors are computed locally.",
                        "The Lipinski verdict explains which rule passed or failed.",
                        "Invalid input gives a useful error instead of an empty viewer.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": "Name lookup, lazy loading, substructure search and comparison all work without slowing the first page.",
                    "checks": [
                        "Compound names resolve through PubChem with caching and rate-limit handling.",
                        "The chemistry bundle loads only when someone uses the explorer.",
                        "Substructure search works over a small local library.",
                        "Two molecules can be compared side by side with the property differences highlighted.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Frontend engineer",
                    "how_it_helps": "You brought a heavy scientific library into a responsive, accessible browser interface.",
                },
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": "PubChem lookup, caching, local compute and the comparison flow form a complete application.",
                },
                {
                    "role": "Science software engineer",
                    "how_it_helps": "You can explain the property calculations, their limits and the educational scope.",
                },
            ],
            "resume_bullets": [
                {
                    "bullet": "Built a browser molecule explorer with local Lipinski calculations and 3D rendering, cutting first-load JS by {X}% with lazy loading.",
                    "example": "Built a browser molecule explorer with local Lipinski calculations and 3D rendering, cutting initial JavaScript by 40% by loading the chemistry bundle only on demand.",
                },
                {
                    "bullet": "Added PubChem name lookup with caching and rate-limit handling for {N} compounds.",
                    "example": "Added PubChem name lookup with caching and rate-limit handling, covering 500 compound lookups without going over the public API limits.",
                },
                {
                    "bullet": "Explained each drug-likeness rule in plain language instead of showing a bare pass or fail.",
                    "example": "Explained each Lipinski rule in plain language, so users could see which property failed and why it matters.",
                },
            ],
            "interview_points": [
                {
                    "question": "Why use a chemistry library instead of calculating properties yourself?",
                    "answer": "Lipinski properties have edge cases around aromaticity, protonation and how descriptors are defined. A maintained library is more correct than a quick formula. I keep the explanation custom, but the numbers come from a tested implementation.",
                },
                {
                    "question": "How did you keep the page fast with a large chemistry bundle?",
                    "answer": "The explorer loads the chemistry and 3D bundles only when the user opens it. The landing page never imports them. I also cache resolved structures, so repeat lookups do not refetch or recompute.",
                },
                {
                    "question": "What does the tool not tell the user?",
                    "answer": "It does not predict safety, efficacy or clinical suitability. The Lipinski rules are a rough drug-likeness filter, not a medical verdict. The UI says this plainly and keeps the tone educational.",
                },
            ],
            "differentiators": [
                "Real cheminformatics in the browser with lazy loading.",
                "Plain-language notes next to each rule.",
                "PubChem lookup with caching and visible rate-limit handling.",
            ],
        },
        "build_guide": [
            {
                "title": "Choose the chemistry stack and scope",
                "summary": "Use a real library and state its limits before you build the UI.",
                "steps": [
                    "Pick a browser-compatible chemistry library for parsing, properties and rendering, and check its bundle size.",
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
                    "Normalize the molecule and store the canonical identifier, so comparisons and caching stay stable.",
                    "Show a clear error panel when lookup fails, with a suggestion to try a SMILES string.",
                ],
            },
            {
                "title": "Compute and explain properties",
                "summary": "The teaching value sits in the explanation, more than the number.",
                "steps": [
                    "Compute molecular weight, logP, donors and acceptors with the chemistry library.",
                    "Render each Lipinski rule with the measured value, the threshold, the pass state and a plain-language note.",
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
                    "Add substructure search over a small seeded library and show the matching molecules.",
                    "Lazy-load the rendering and chemistry bundles, so the initial page stays small.",
                ],
            },
            {
                "title": "Test performance and document the limits",
                "summary": "A heavy scientific bundle needs evidence that the app stays usable.",
                "steps": [
                    "Measure initial load, first molecule render and comparison time on a mid-range device.",
                    "Add tests for invalid SMILES, failed PubChem lookup and cache hits.",
                    "Document the property method, known limitations and educational scope in the README.",
                    "Record a demo that shows local computation, a rule explanation and a two-molecule comparison.",
                ],
            },
        ],
    },
}
