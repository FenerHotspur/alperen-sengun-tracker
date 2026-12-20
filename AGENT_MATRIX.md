# Autonomous AI Agents & Compatibility Evaluation

All 8 specialized roles are **operational today at zero cost** inside GitHub Actions using deterministic Python/Node scripts (`scripts/agents_orchestrator.py`).

## Operational Agents (Free GitHub-Native)
| Agent | Responsibility | Implementation | Status |
| --- | --- | --- | --- |
| 1. Chief Engineer | Architecture & Python syntax checks | `py_compile` across `scripts/*.py` | OPERATIONAL |
| 2. Self-Healing Engineer | Backup manifest & rollback verification | `scripts/self_heal.py` | OPERATIONAL |
| 3. Researcher | Verified stats freshness & daily digest | `scripts/daily_digest.py` + `data/stats.json` | OPERATIONAL |
| 4. Heritage Curator | Collection coverage & profile integrity | `data/humanity_archive.json` checks | OPERATIONAL |
| 5. Design Guardian | Palette tokens & `as_lang` sync protection | Static token scan across HTML pages | OPERATIONAL |
| 6. QA Engineer | Mobile viewport meta & inline JS syntax | `node --check` + viewport audit | OPERATIONAL |
| 7. Security Guardian | Client secret scan & workflow permissions | Regex secret scan + YAML permissions check | OPERATIONAL |
| 8. Chief Editor | Duplicate IDs, HTTPS URLs & EN/TR parity | Schema & bilingual parity check | OPERATIONAL |

## External AI Platform Evaluation
- **GitHub Copilot Coding Agent:** Optional; requires Copilot plan/subscription — not enabled by default to maintain zero recurring cost.
- **GitHub Agentic Workflows:** Optional preview feature; requires repository opt-in and review before enabling automated PR creation.
- **Anthropic Claude:** Used interactively for audited deployments and PR handoffs (no background API key stored).
- **OpenAI Codex:** Not configured; requires a paid API key.
- **Google Gemini API:** Not configured; requires an external API key and quota.
