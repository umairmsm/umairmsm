<p align="center">
  <picture>
    <source media="(max-width: 768px)" srcset="assets/banner-mobile.svg">
    <img src="assets/banner.svg" width="100%" alt="Mohomed Umair, Operations Support Specialist (L3). Sophos firewalls, VPN, voice and Microsoft 365. Open to global remote, UTC+5:30. The animation shows a failed server module being replaced: an agent's fix passes a review gate, scoped access, a customer-data exclusion and an audit log before production recovers.">
  </picture>
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/mohomedumair">LinkedIn</a> · Open to global remote · UTC+5:30
</p>

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-01-mobile.svg">
    <img src="assets/section-01.svg" width="100%" alt="Section 01: What I do">
  </picture>
</p>

I'm **Mohomed Umair**, Operations Support Specialist (L3). **Fourteen years in IT, the last four supporting a multi-site business fully remotely:** firewalls, site-to-site VPN, voice, Microsoft 365 and servers. I also put the guardrails in before AI agents get near production.

- **How I work:** evidence first, then analysis, then the fix
- **Hours:** UTC+5:30, with follow-the-sun cover for EU mornings and APAC
- **Open to:** remote L3 and infrastructure engineering roles worldwide

### Day to day

I start from what users see and work back through the evidence until the fault is explained, not just gone. That means checking firewall and site-link health, taking escalated voice and mail problems, and verifying that backups genuinely ran instead of trusting that they were scheduled. I plan changes so that a fix at one site does not break another. When a fault sits with a provider or needs a site contact, I stay with it until the affected users confirm it is fixed. Then I write it up: the symptom, the real fault, the change, and what prevents a repeat.

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-02-mobile.svg">
    <img src="assets/section-02.svg" width="100%" alt="Section 02: Infrastructure I run">
  </picture>
</p>

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/estate-mobile.svg">
    <img src="assets/estate.svg" width="100%" alt="A remote engineer connected to a head office, which links to Microsoft 365 and to every branch over site-to-site VPN">
  </picture>
</p>

### Root-cause cases

Each case is written up the same way: what it affected, how far it reached, what I decided, what stops a repeat, and what the evidence showed.

#### SQL backups stopped after a server clock jump

- **Impact:** SQL backups stopped silently. Until they ran again, any restore would have had to rely on an older backup.
- **Scope:** The backup schedules and the server clock, not the databases themselves.
- **Decision:** Fix the schedules and the clock together. Running a backup by hand would have left the next scheduled run stuck in the future.
- **Prevention:** Hardened time sync, and backups checked by whether they actually ran, not by whether a schedule exists.
- **Evidence:** The backup schedules carried future dates, written when the server clock jumped.

#### VPN tunnels dropped after a central policy sync

- **Impact:** VPN tunnels kept dropping, and a site loses its link whenever its tunnel is down.
- **Scope:** Firewalls that hold local settings and also take policy from central management.
- **Decision:** Treat it as two sources of configuration in conflict, not a bad line. A fix made only on the local firewall would have lasted until the next sync.
- **Prevention:** Settle whether central policy or the local firewall owns a setting before changing it, so a sync cannot undo the change.
- **Evidence:** The central policy sync was overwriting the local firewall settings.

#### Mail migration from Postfix to an Exchange Online tenant

- **Impact:** Everyone who uses company mail depends on this move. Mailboxes moved before the tenant is ready can mean failed sign-ins or misrouted mail.
- **Scope:** Tenant readiness first: identities, mail routing and the cutover sequence. Mailboxes come after that.
- **Decision:** Treat readiness as the real work, and move no mailboxes until the tenant is ready for them.
- **Prevention:** Use readiness as a gate. Identities, mail routing and the cutover order are settled before a mailbox moves, so problems surface while mail still flows the old way.
- **Evidence:** Readiness is judged on the state of the tenant's identities, mail routing and cutover sequence, not on how many mailboxes have been copied.

#### One-way audio, owned end to end

- **Impact:** Callers could hear only one side of the conversation.
- **Scope:** The whole call path: handsets, phone system, network and voice provider.
- **Decision:** Own the fault from start to finish instead of passing it between handsets, provider and network, then correct the SIP NAT settings.
- **Prevention:** With the SIP NAT settings corrected, the phone system no longer advertises its private address. That address is the first thing to check if one-way audio comes back.
- **Evidence:** The phone system was advertising a private address, which the far end cannot send audio to.

### Symptom vs. real fault

| Case | What it looked like | What was actually wrong |
|---|---|---|
| **SQL backups** | Backups had simply stopped | A server clock jump wrote backup schedules dated in the future |
| **VPN tunnels** | An unreliable line, with tunnels that kept dropping | A central policy sync overwrote the local firewall settings |
| **Mail migration** | A job of moving mailboxes | A tenant-readiness job: identities, mail routing and cutover sequence had to come first |
| **Voice** | One-way audio that could be blamed on handsets, provider or network | The phone system advertised a private address, and its SIP NAT settings needed correcting |

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-03-mobile.svg">
    <img src="assets/section-03.svg" width="100%" alt="Section 03: Core skills">
  </picture>
</p>

#### Network and voice

Sophos firewalls, site-to-site VPN and SD-WAN between sites, and SIP voice running across them. I troubleshoot these as one path, because a voice fault can turn out to be a network or NAT fault.

#### Microsoft

Microsoft 365, with Exchange Online for mail and Microsoft Entra ID for identity and access, alongside Windows Server.

#### Linux, containers and monitoring

Linux servers and Docker containers, with Traefik routing traffic to them, Prometheus collecting metrics and Grafana making those metrics readable.

#### Automation

PowerShell, Python and Bash for repeatable admin work, GitHub Actions for automated checks, n8n for workflows, and Claude Code for agent work behind the guardrails below.

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-04-mobile.svg">
    <img src="assets/section-04.svg" width="100%" alt="Section 04: Featured work">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/umairmsm/wsl2-devbox"><img src="assets/card-wsl2-devbox.svg" width="380" alt="wsl2-devbox: one command builds it, a verify script proves it"></a>
  <a href="https://github.com/umairmsm/agent-loop-kit"><img src="assets/card-agent-loop-kit.svg" width="380" alt="agent-loop-kit: every agent commit goes through a gate"></a>
  <a href="https://github.com/umairmsm/second-brain-kit"><img src="assets/card-second-brain-kit.svg" width="380" alt="second-brain-kit: an always-on assistant with no shell access"></a>
  <a href="https://github.com/umairmsm/agent-skills-kit"><img src="assets/card-agent-skills-kit.svg" width="380" alt="agent-skills-kit: skills matched to your stack"></a>
</p>

**Infrastructure**

- [**wsl2-devbox**](https://github.com/umairmsm/wsl2-devbox): a repeatable WSL2, Docker and DDEV setup, installed off the system drive, with a verify script and CI.
- **n8n-gcp-deploy**: low-cost n8n on Google Cloud, with automatic HTTPS and fixes for low-memory servers.

**AI agents with guardrails**

- [**agent-loop-kit**](https://github.com/umairmsm/agent-loop-kit): builder agents write code; Claude Code independently gates every commit.
- [**second-brain-kit**](https://github.com/umairmsm/second-brain-kit): a hardened personal knowledge base whose chat assistant gets no shell access.
- [**agent-skills-kit**](https://github.com/umairmsm/agent-skills-kit): a skill library and context scaffolder for Claude Code and Antigravity.
- [**wp-site-kit**](https://github.com/umairmsm/wp-site-kit): WordPress from an empty folder to production, with read-only reviewer agents.

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-05-mobile.svg">
    <img src="assets/section-05.svg" width="100%" alt="Section 05: Protecting production">
  </picture>
</p>

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/flow-mobile.svg">
    <img src="assets/flow.svg" width="100%" alt="An agent change passes a review gate, scoped access, a customer-data exclusion and an audit log before production">
  </picture>
</p>

These come before agent access, not after an incident.

- **Review gate:** changes get an independent check before they land.
- **Scoped access:** agents get the access the task needs and no more.
- **No customer data:** customer data is kept out of an agent's reach.
- **Audit log:** what an agent did can be traced afterwards.

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-06-mobile.svg">
    <img src="assets/section-06.svg" width="100%" alt="Section 06: Roadmap">
  </picture>
</p>

Open work from my public repos. No dates, and nothing here is finished yet.

- [ ] **agent-loop-kit:** gate presets for [Python](https://github.com/umairmsm/agent-loop-kit/issues/2), [TypeScript/JavaScript](https://github.com/umairmsm/agent-loop-kit/issues/1) and [Rust](https://github.com/umairmsm/agent-loop-kit/issues/3)
- [ ] **agent-loop-kit:** webhook alerts for [Slack](https://github.com/umairmsm/agent-loop-kit/issues/5) and [Discord](https://github.com/umairmsm/agent-loop-kit/issues/4)
- [ ] **agent-skills-kit:** [Windows / PowerShell setup guide](https://github.com/umairmsm/agent-skills-kit/issues/5)
- [ ] **second-brain-kit:** [read-only Obsidian vault MCP server template](https://github.com/umairmsm/second-brain-kit/issues/2)

<p>
  <picture>
    <source media="(max-width: 768px)" srcset="assets/section-07-mobile.svg">
    <img src="assets/section-07.svg" width="100%" alt="Section 07: Education and contact">
  </picture>
</p>

- **BSc Cyber Security**, University of Gloucestershire
- **Qualifi Level 5 Diploma in IT – Networking**

**Hiring for a remote L3 or infrastructure role?** [Message me on LinkedIn](https://www.linkedin.com/in/mohomedumair).
