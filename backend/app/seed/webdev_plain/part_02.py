"""Plain-language overrides for Web Dev resume briefs 009-010."""

OVERRIDES = {
    "manabi-web-resume-009": {
        "summary": (
            "Build a platform for scholarship applications. Students submit documents, "
            "reviewers check them, approvers move applications through a workflow and "
            "finance records disbursements. Students, reviewers, finance staff and program "
            "administrators are the people it serves.\n\n"
            "Role-based workflow is the core here. You define reviewer and approver "
            "permissions, document-verification states, rejection reasons and a clear "
            "resubmission path. Every action lands in an audit trail, and each student can "
            "see their own status without emailing the office."
        ),
        "who_affected": (
            "Students applying for scholarships, scholarship reviewers, finance staff and "
            "program administrators."
        ),
        "why_matters": (
            "Paper applications get lost and status questions eat staff time. A "
            "permissioned workflow makes decisions and payments traceable."
        ),
        "approaches": [
            "Model applications, documents, verification states and approval steps as explicit records.",
            "Enforce reviewer and approver permissions on every workflow transition.",
            "Write an audit entry for each view of a sensitive document, decision and payment.",
            "Use mock disbursements tied to approved applications and exportable reports.",
        ],
        "resume_kit": {
            "scope_levels": [
                {
                    "level": "Good enough (MVP)",
                    "text": (
                        "Students apply with documents, reviewers check them, and approved "
                        "applications go on to a mock disbursement."
                    ),
                    "checks": [
                        "A student can submit an application and upload the required documents.",
                        "A reviewer can approve or reject a document with a reason.",
                        "An approved application can be marked for mock disbursement.",
                        "Each student sees only their own application status.",
                    ],
                },
                {
                    "level": "Impressive",
                    "text": (
                        "The full role-based workflow enforces boundaries, records every "
                        "action and exports a reconciliation report."
                    ),
                    "checks": [
                        "Reviewer and approver permissions are enforced on API routes and UI actions.",
                        "Every decision, document view and disbursement writes an audit entry.",
                        "A rejected student can resubmit only the affected document without restarting the application.",
                        "The finance export reconciles approved amounts against mock disbursement records.",
                    ],
                },
            ],
            "target_roles": [
                {
                    "role": "Full-stack engineer",
                    "how_it_helps": (
                        "You built the student flow, role model, workflow and reporting "
                        "layer together."
                    ),
                },
                {
                    "role": "Backend engineer",
                    "how_it_helps": (
                        "Permissions, state transitions, audit logs and reconciliation are "
                        "real backend concerns."
                    ),
                },
                {
                    "role": "Product engineer",
                    "how_it_helps": (
                        "You can explain a workflow with rejection, resubmission and "
                        "finance handoff instead of a single form."
                    ),
                },
            ],
            "resume_bullets": [
                {
                    "bullet": (
                        "Built a role-based scholarship workflow covering {N} applications, "
                        "document verification and mock disbursements."
                    ),
                    "example": (
                        "Built a role-based scholarship workflow covering 500 sample "
                        "applications, document verification, approvals and mock "
                        "disbursements."
                    ),
                },
                {
                    "bullet": (
                        "Enforced reviewer and approver permissions with an audit trail for "
                        "every sensitive document view and decision."
                    ),
                    "example": (
                        "Enforced reviewer and approver permissions on all API routes, with "
                        "an audit trail for every document view, decision and disbursement."
                    ),
                },
                {
                    "bullet": (
                        "Cut resubmission work by letting students replace only the rejected "
                        "document instead of the whole application."
                    ),
                    "example": (
                        "Cut resubmission work by letting students replace only the "
                        "rejected document. The rest of the application stayed intact and "
                        "reviewable."
                    ),
                },
            ],
            "interview_points": [
                {
                    "question": "How do you stop a reviewer from approving their own application?",
                    "answer": (
                        "Permissions are checked on the server for each transition, and the "
                        "actor is stored with the decision. A reviewer cannot act on an "
                        "application tied to their own account. The UI hides the action, but "
                        "the API enforces it."
                    ),
                },
                {
                    "question": "Why keep an audit trail for document views?",
                    "answer": (
                        "Scholarship documents are sensitive. Knowing who opened a document "
                        "and when makes misuse detectable and supports a real review "
                        "process. The audit entry is separate from the workflow state, so a "
                        "normal update cannot edit it."
                    ),
                },
                {
                    "question": "How do you keep disbursement reports consistent?",
                    "answer": (
                        "A disbursement points to an approved application and a fixed "
                        "amount. Finance records are append-only in the mock flow. The "
                        "export reconciles approved applications against recorded "
                        "disbursements instead of recalculating from mutable fields."
                    ),
                },
            ],
            "differentiators": [
                "Server-enforced role boundaries, with a test for self-approval.",
                "A resubmission path that keeps the rest of the application.",
                "An append-only audit trail around sensitive documents and payments.",
            ],
        },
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
                    "Build the application form with required fields, document slots, size limits and file-type checks.",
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
                    "Build an approver view that only shows checked applications and records a decision with a reason.",
                    "Enforce transitions on the server and log actor, old state, new state, timestamp and reason for every change.",
                    "Add an audit view for admins that filters by application, actor and action.",
                ],
            },
            {
                "title": "Build finance records and reporting",
                "summary": "The report must come from the workflow, not be typed in separately.",
                "steps": [
                    "Create mock disbursement records tied to an approved application and a signed-off amount.",
                    "Build a finance queue with a clear paid and pending state. Label every payment as mock or test mode.",
                    "Add an export that reconciles approved amounts, recorded disbursements and open items.",
                    "Show a student-facing payment status without exposing internal reviewer notes.",
                ],
            },
            {
                "title": "Test permissions, audit and the full case",
                "summary": "The best evidence is a complete case that proves the boundaries held.",
                "steps": [
                    "Add tests that a student cannot read another student's documents and a reviewer cannot approve.",
                    "Test every illegal state transition and assert that no audit entry is created for a rejected action.",
                    "Run one end-to-end case through rejection, resubmission, approval and mock payment.",
                    "Document the role matrix, workflow diagram, setup and data limits in the README.",
                ],
            },
        ],
    },
}
