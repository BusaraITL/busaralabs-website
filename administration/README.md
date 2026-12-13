# Separate G2 administration foundation

Local, synthetic, disposable verification only. This directory has no deployment entry point. It stays outside the static publication allowlist. Run verification as an unprivileged user on Linux. Use an isolated machine, a clean environment and a trusted PostgreSQL 17 binary directory containing initdb, postgres and pg_ctl. Never run the migrations against an existing database.

## Scope and architecture

Django 5.2 LTS and PostgreSQL 17 support versioned editorial metadata, database-enforced row restrictions and atomic audit events. The first migration creates page and digest records and the corresponding event schema. The second adds a separate test role for each of content, privacy, enquiry operations and audit. No test role can log in. The harness uses PostgreSQL peer authentication for the ephemeral cluster owner and assumes these roles only inside tests. A temporary Django signing secret exists in process memory only.

The data model has no contact, login, survey, waitlist, applicant or other personal fields. Revision digests refer only to synthetic fixture text. No HTTP socket opens. Django's in-process test client reaches a catch-all denial with CSRF middleware enabled. No form parsing, approval, publication, user access, operational status change or delivery path is exposed. The local email backend raises before any message can leave the process. No queue or edge service is used.

## Reproduce

From this directory with Python 3.12 and an isolated virtual environment outside the checkout:

    python -m venv /absolute/new/venv
    /absolute/new/venv/bin/python -m pip install --no-cache-dir -r requirements.txt
    /absolute/new/venv/bin/python -m pip check
    PYTHONDONTWRITEBYTECODE=1 /absolute/new/venv/bin/python -u verify.py /absolute/path/to/postgresql/17/bin

The harness refuses PG*, DATABASE_*, DJANGO_*, MAIL_*, EMAIL_* and SMTP_* settings. It creates a new private directory under /tmp, starts PostgreSQL on a private Unix socket without a TCP listener, performs system and migration drift checks, applies and reverses both migrations, reapplies them, then runs the Django suite on a second fresh database. The database is dropped, the server stopped and the workspace discarded on normal completion or a handled test error. The fixture's --no-sync option is for disposable data only. No persistence or backup claim follows.

## Execution evidence

Python 3.12.14, Django 5.2.20, psycopg 3.3.10, PostgreSQL 17.12 on Linux x86-64. requirements.txt lists all six resolved Python distributions. The lab used a locally unpacked Debian 13 package postgresql-17_17.12-0+deb13u1_amd64.deb with SHA256 72443dcedfa0bdfa79dafdf414c18498b89929eeee1555e987c87154f3082fea. Its digest matched the package index checked against Debian's signed trixie InRelease using sqv. No system package, shared service or cloud resource was installed.

Exact initial command, exit 1:

    PYTHONDONTWRITEBYTECODE=1 ../../work/backend/.venv/bin/python verify.py ../../work/backend/pg17/usr/lib/postgresql/17/bin

See evidence/initial-failure.txt. Nine of ten passed. The dummy backend counts accepted messages even when discarding them, so the assertion expecting zero failed. The fixture generated no external mail. Replaced the dummy with an explicit denial backend verified before test setup. The revised test passes an empty list and requires PermissionError.

Exact final command, exit 0:

    PYTHONDONTWRITEBYTECODE=1 ../../work/backend/.venv/bin/python -u verify.py ../../work/backend/pg17/usr/lib/postgresql/17/bin

See evidence/final.txt. Ten tests, zero failures, errors or skips. pip check also exited 0. The expected 403 and 404 lines represent direct requests from the in-process Django test client only.

|Requirement|Evidence from editorial/tests.py|Limit|
|---|---|---|
|Environment isolation|test_postgres_unix_only and test_external_configuration_rejected|No deployed binding or tenant checks|
|Closed web paths|test_collection_admin_and_exports_closed verifies refusals without queries for six paths|No live origin tested|
|Disabled email|test_delivery_disabled and startup backend type check|No mailbox, processor or routing verification|
|Authorised content scope|test_scoped_read_and_transactional_event, test_forbidden_write_does_not_log_success and test_officer_cannot_read_content|Only synthetic database role boundaries|
|Revision integrity|test_db_rejects_invalid_or_duplicate_digest and test_draft_append_only|No public publication path|
|Event privileges|test_no_direct_audit_mutation covers direct INSERT, UPDATE, DELETE and TRUNCATE under each test role|Owner can modify the schema and bypass policies|

## Open gates

No operator authentication, MFA, session lifecycle, content editor, rights handling or personal record workflows are provided by this foundation. The test-only privileged migration owner, role names and trigger must not be reused for a live service. The event table records draft inserts only. It is neither an independent immutable sink nor a personal-data access ledger. Actual actor binding, role separation across independent identities, read and denial audit, protected storage, deletion and recovery, access review, dependency security review and production stress tests remain outstanding.

All future applications, data, keys, files and backups require reviewed Kenya hosting and isolated environments. Operator scope, legal basis, schedules, processor contracts, mailbox handling, incident ownership, staging and owner approval remain unresolved. No data flows or service availability are authorised by these tests.
