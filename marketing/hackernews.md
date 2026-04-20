# Hacker News - Show HN

**标题:**
Show HN: SecurityScan Pro – AI-powered code security scanner, free for solo devs

---

**正文:**
Hi HN,

SecurityScan Pro is an AI-driven code security scanner I built to solve a problem I kept hitting: existing tools are either too expensive for side projects or take too long to configure for quick checks.

**What it does:**
- Scans code repositories for security vulnerabilities using AI
- Generates CVSS scores and severity ratings
- Produces PDF security reports suitable for compliance audits
- Returns results in under a minute for most repos

**Pricing:**
- Free: Unlimited scans for personal/open-source projects
- Pro (€29/month): Team collaboration, Slack notifications, priority scanning
- Enterprise (€99/month): SSO, custom scanning rules, API access, on-premise deployment

**Technical details:**
- Backend: Go + Python for the scanning engine
- AI: Fine-tuned models for vulnerability pattern recognition
- Frontend: React + TypeScript
- Infrastructure: Docker containers, auto-scaling based on queue depth

**Why this exists:**
I was consulting for startups and kept seeing teams skip security scans because their enterprise tool license expired, or they couldn't justify $500+/month for a side project. Wanted something you could use instantly without talking to sales.

The free tier isn't a "trial" — it's genuinely unlimited for personal use. The hope is that devs try it on side projects, like it, and bring it to work.

Happy to answer questions about the tech stack, the business model, or security scanning in general.

🔗 https://scanner.eucrossborder.com
