# Baseline and discrepancy register

## Route and script inventory
All 13 root HTML files reference /assets/js/data-social.js then /assets/js/main.js, both deferred. Additional files below load before them, in /assets/js/. No page references the output of build.js. Retain each original .html URL and its extensionless form through one canonical redirect where needed. These are proposed destinations. No routing change applied.

|Source stem|Destination|Additional JS|Content treatment|
|---|---|---|---|
|index|/|data-methodology.js|Commercial headline and overview, move belief and process to Doctrine|
|about|/about|data-convictions.js|Operating model, Duka ownership, Doctrine link|
|work|/solutions|data-infrastructure.js|Four service lines, also remap /services|
|paamoja|/products|journey-data.js|Paamoja and Duka in development|
|careers|/careers|data-values.js|Disciplines only, no applications|
|contact|/contact|none|Separate closed business and supplier routes|
|doctrine|/doctrine|data-doctrine-chain.js, data-doctrine-methodology.js|About and footer access only|
|research-journal|/research-journal|data-journal.js|Noindex pending decision|
|privacy-policy|/privacy|none|Reconcile processing before publication|
|terms-of-service|/terms|none|Review IP, use, limits and external links|
|cookie-policy|/cookies|none|Verify actual storage before publication|
|disclaimer|/disclaimer|none|Keep limits pending legal review|
|404|404 response|none|Keep navigation and real error status|

## Doctrine inventory
- Index problem landscape, philosophy, fair chance for honest effort and method → Doctrine opening and six stages. Retain problem-first reasoning and technology last. Home data-methodology supplies Observe, Listen, Research, Validate, Design the Institution, Build What Can Be Trusted.
- About convictions, values and learning loop plus data-thinking (Observe, Understand, Validate, Design, Build, Learn) → About rationale and Doctrine evidence and iteration. Do not substitute that loop for the mandated sequence.
- Doctrine foundation, purpose, beliefs, responsibilities, process, refusal criteria, claimed work and open questions → Doctrine principles, constraints and open questions. Hold achievement claims for evidence. Preserve original chain People, Potential, Structure, Trust, Progress and methodology Purpose Alignment, Observe, Understand, Design, Build, Validate, Improve in source. Owner to reconcile with Problem, Understanding, Institution, Technology and Home sequence.
- Work interconnected domains and Paamoja observed-problem narrative → service context and product rationale, withholding operational claims. Careers values → disciplines only. Journal Issue Identification and Discovery & Listening entries retained in original, no retirement. No approval to delete or publish rewritten material.

## Configured dependencies and discrepancies
|ID|Observed source or evidence|Consequence and closure|
|---|---|---|
|D01|HANDOVER describes a build-free site. npm build targets src/js/main.js. Browser results below.|Keep served script untouched. Review a single tested entry and remove dormant telemetry from any intended build.|
|D02|Root wrangler.toml declares preview and production D1, KV and Queue producers. Worker TOML uses staging and production consumers, D1, KV, Durable Objects, cron, retry and dead-letter configuration.|Environment names differ. Verify effective bindings, routing, region, isolation, queue depth, dead letters and expiry in read-only operator evidence. Do not assume distinct resources.|
|D03|functions/api/contact.js uses KV keys containing IP and email, Turnstile verification with remote IP, then D1 contact_submissions with name, email, message, consent metadata, raw IP, user agent, status and expiry. AES-encrypted payload goes to Queue. workers/schema.sql contains a legacy 90-day value.|Source establishes potential exposure. No confirmed data. Obtain minimised counts, purpose, access and actual retention evidence. No generic table reuse or assumed schedule.|
|D04|workers/_worker.js dispatches batches and expiry deletion, exports rate-limiter.js Durable Object. Contact uses KV. workers/queue-consumer.js decrypts, updates D1 status and calls SendGrid. TOML comments instead refer to Postmark.|Supersedes original Postmark inference. Establish actual provider, secret presence without values, worker versions, cron results, error logs and mailbox copies. Neither provider confirmed active.|
|D05|Earlier GETs showed email decoder and local scripts, no form seen. Repository contains a contact endpoint. Privacy assertions and live traffic are unverified.|Check deployments, route inventory, cookies, edge injection and aggregate receipt evidence with operator. No submissions authorised.|
|D06|Root deploy commands, public configuration identifiers and mutable action tags exist. No dev branch at initial fetch. Ruleset required one review across all branches.|Restrict release inputs, private bindings, pin actions, dependency and secret review. Recheck protection and integration base before any remote write.|
|D07|Original ZIP was workspace-only. No private filing or December handover supplied.|Provide personal Page files and reproducible bundle. Reviewer access and independent reproduction still outstanding.|
|D08|Static site, Pages functions and Worker source coexist. No verified Kenya host or production admin.|Keep all collection off. Require separate data, identity, backup and staging reviews.|

## Browser experiment and future acceptance
Execution log provides script arrays, digests, errors, menu states after click and Escape, blocked requests and explorer innerText lengths. The latter are diagnostic only. Chromium at 360 × 800 loads local HTML under a synthetic origin. The handler intercepts every request. It serves local files and aborts other requests without forwarding bodies. No Cloudflare injection, redirects or production headers are emulated.

Current main.js opens and closes on all 13 pages. The generated bundle throws ReferenceError (v is not defined) on all 13. src/js/modules/ui.js begins with a stray v. Removing only that character in a scratch build clears the error, yet navigation still fails on all 13 and all attempt POST /api/telemetry. The module targets .site-nav, .nav-toggle and .nav-menu while the pages use .bl-nav and .bl-nav-burger. Six explorer hosts retain shorter text with both bundles. src/js/main.js boots telemetry, nav, UI, canvas and form. It lacks the served VerticalExplorer implementation. Swapping script paths is unsafe.

Proposed repair acceptance, unexecuted: clean build, assert exactly one intended entry per route or documented script-free alternative, all dependencies in order, zero exceptions and zero telemetry. Exercise menu keyboard, focus and Escape, each explorer tab and content, journal, social links, reduced motion, canvas fallback and closed contact on desktop and mobile in Chromium, Firefox and WebKit. Repeat under approved staging headers with cache invalidation. Compare approved content and network traces before switching.

## Scope and owner queue
Commercial site with cloud infrastructure, managed IT, software and integrations, domains and business email. No provider, SLA, location, certification or availability claims. No CRM, recruitment, supplier management, newsletter, analytics, client records or Paamoja participant data. Waitlist belongs outside this site. Personal records for funding analysis exceed the stated opt-in purpose. No IdeaArena interactions. Legal publication requires verified behaviour.

O1 Doctrine phrase placement. O2 separate corporate and Paamoja taglines. O3 partnership category remains off. O4 IdeaArena URL. O5 Paamoja repository and waitlist URL. O6 operator and recovery deputy. O7 enquiry responders, targets, storage and closure. O8 stray CV disposition. O9 visitor and security log scope. O10 journal disposition. O11 approved periods per activity including audit and backup. O12 service status, suppliers and terms. O13 public details, legal address and mail routes. O14 live domains, bindings and deployments. Also obtain private source reconciliation, administrator scope, processor and transfer review, budget and stack approval. No silent defaults.
