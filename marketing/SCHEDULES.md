# Schedules

All run as cloud scheduled tasks on branch `ccr-05992a65-4on2a1`. Each prompt is standalone: it starts cold, so it re-reads the repo files.

| Agent | When (UTC) | Connectors |
|---|---|---|
| prospector | Mon–Thu 13:07 | none |
| outreach-writer | Mon–Fri 14:23 | Gmail |
| reply-triage | Mon–Fri 15:11, 19:11 | Gmail |
| content-writer | Sun 16:19 | none |
| linkedin-publisher | Mon, Wed, Fri 15:03 | none; needs `LINKEDIN_ACCESS_TOKEN` env var |
| promo-builder | Wed 17:29 (until assets exist, then pause) | none |
| analyst | Fri 20:41 | Gmail |
| orchestrator (digest) | Mon–Fri 12:13 | none |

Times avoid :00/:30 to dodge traffic. Adjust to your timezone once known.

## Pausing
Disable any task via the scheduled-task list. `Auto-send` (outreach only) is ON; set it to OFF in config.md to stop sending. `Public posting` is ON for LinkedIn only; set it to OFF in config.md and disable the linkedin-publisher task to stop it. The LinkedIn token expires about every 60 days; renew it (see marketing/linkedin-setup.md).
