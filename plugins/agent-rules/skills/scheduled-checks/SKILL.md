---
name: scheduled-checks
description: Design recurring checks with a deterministic preflight that starts agent triage only for results requiring attention. Use for CI, scheduled reports, and operational monitoring.
---

# Scheduled Checks

1. Resolve an exact run or event ID before reading status. If the service API fails or returns missing or unfamiliar data, report a preflight error.
2. Treat running, healthy, and actionable terminal outcomes separately. Let the scheduler check again later for running work. Record healthy outcomes locally when useful.
3. For actionable results, start triage with the ID, link, status, and a short diagnostic. Deduplicate by run ID and outcome so a scheduled retry cannot create repeated triage tasks.
4. Keep the job's existing review and approval rules in the triage task. A scheduled check provides evidence and starts the authorized response.
5. Verify the preflight with fixtures for clean, running, failed, duplicate, and unknown responses.
