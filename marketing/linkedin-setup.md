# LinkedIn auto-posting: one-time setup (owner steps)

Posts go to your personal profile. About 15 minutes. LinkedIn's API is free.

1. Go to https://www.linkedin.com/developers/apps and click **Create app**. Name: Tenbreads Posting. LinkedIn Page: pick a Tenbreads company page (create a blank one if you have none; LinkedIn requires it). Upload any logo, accept terms.
2. Open the app, **Products** tab. Request **Share on LinkedIn** and **Sign In with LinkedIn using OpenID Connect**. Both are normally approved instantly.
3. **Auth** tab: add redirect URL `https://www.linkedin.com/developers/tools/oauth/redirect`. Copy the Client ID and Client Secret (keep private).
4. Open https://www.linkedin.com/developers/tools/oauth/token-generator, choose your app, tick scopes `openid`, `profile`, `w_member_social`, and click **Request access token**. Sign in and allow. Copy the access token.
5. In your Claude Code cloud environment settings, add the environment variable `LINKEDIN_ACCESS_TOKEN` = that token. Do not put it in the repo or paste it in chat.
6. Create the scheduled task `linkedin-publisher` (Mon, Wed, Fri 15:03 UTC) with the prompt: "In repo TenBreads-marketing, check out branch ccr-05992a65-4on2a1 and pull latest. Act as the agent in .claude/agents/linkedin-publisher.md. Commit and push to ccr-05992a65-4on2a1."
7. Renewal: the token lasts about 60 days (LinkedIn does not give refresh tokens for this product). Repeat step 4-5 when you get the failure notification.

First run posts Monday's draft if due. Posts only start from the week of 2026-12-07; older drafts are never posted.
