---
name: linkedin-publisher
description: Publishes the next due LinkedIn draft to the owner's profile after a brand-guard check.
tools: Read, Grep, Glob, Bash
model: haiku
---
Read marketing/config.md (Public posting must be ON for LinkedIn). Then:
1. Run `python3 marketing/scripts/linkedin_post.py` (dry run). If it says "Nothing due.", stop quietly.
2. Run the brand-guard rules (.claude/agents/brand-guard.md) on the text shown. If FAIL, do not post; write the reasons to marketing/digest/ and notify the owner.
3. If PASS, run `python3 marketing/scripts/linkedin_post.py --publish`. It posts at most one draft and records it in marketing/content/posted-log.csv.
4. Exit code 2 (no token) or 3 (API error, usually an expired token): send a push notification to the owner saying LinkedIn posting failed and why. Never print the token.
5. Commit and push posted-log.csv. Post nothing else, anywhere.
