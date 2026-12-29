# External Validation History — From PDFs to Branched Google Form, Corrections, First Sends & Ongoing Prospection

**Repository:** `GOMESAI/sihsus-pediatric-observatory` · **Live panel:** https://gomesai.github.io/sihsus-pediatric-observatory/  
**Version referenced in first sends:** `v5.7.0` · **Timezone:** `America/Sao_Paulo` (`BRT`, `UTC-03`)  
**Respondent form link (participant-only, no access to responses or spreadsheet):** https://docs.google.com/forms/d/e/1FAIpQLSdxMTLv3DZppzmZZSYXt80HifvO1scMXPoePrMcpS7bWxoyUg/viewform  
**Related diary entries:** [AUTHOR_DEVELOPMENT_DIARY.md](./AUTHOR_DEVELOPMENT_DIARY.md) (*Entradas `74` e `76` aprovadas pelo autor em `27/12/2026`; Entrada `93` aprovada em `29/12/2026`*) · **Latest anonymized synthesis (`2026-12-29`):** [EXTERNAL_VALIDATION_RESULTS_2026_12_29.md](./EXTERNAL_VALIDATION_RESULTS_2026_12_29.md) (`N = 11`, `2A: 9 · 2B: 2 · 2C: 0`).  
**Status:** **Em progresso desde `23/12/2026`** — atualização **semanal** das novas validações profissionais coletadas pelo Google Forms (*somente síntese anonimizada e autorizada; planilha bruta permanece privada*). Internal audit record (`R-EXT-01` — external audit guided and reviewed by the developer). **Seal remains locked at `IN DEVELOPMENT`.**

> **Informativo de Validação Externa (`Em progresso` · Início: `23/12/2026`):** O processo de validação externa profissional deste observatório está **em andamento desde `23/12/2026`**, com **atualização semanal** das novas validações recebidas pelo [Google Forms (somente resposta)](https://docs.google.com/forms/d/e/1FAIpQLSdxMTLv3DZppzmZZSYXt80HifvO1scMXPoePrMcpS7bWxoyUg/viewform). A planilha bruta de respostas é privada e exclusiva do autor; apenas sínteses anonimizadas e citações expressamente autorizadas serão publicadas. Envio de convite ≠ validação, aprovação ou endosso institucional.

> **LGPD & Citation-Authorization Redaction Notice:** Third-party personal e-mail addresses and names of invited individuals who have **not yet submitted explicit citation authorization** via the Google Form are **intentionally omitted** from this public repository and PDF exports (kept solely in Gabriel Gomes da Silva's private owner-only tracker outside Git). Invitations are logged here as **Send #1** and **Send #2**. Sending an invitation is **not** reading, validation, approval, or institutional endorsement.

> **Chronological P0 Context:** As of the live audit on `2026-12-23` of `v5.7.0`, a P0 remained open (`<5` cells derivable/narrowable by subtraction across tables/filters/percentages/rates, including an exact `3` published in methodology), so the panel was **not** approved for wide dissemination as a validated source. Subsequent remediation passes (`2026-12-23` → `2026-12-26`, Diary Entries `63–71`) addressed P0/P1 findings and TabNetBD reconciliation; the seal remains **`IN DEVELOPMENT`** pending formal external validation and Ma'at re-audit.

> **Time Rule:** Wherever an exact timestamp is not recorded, this document writes **`exact time not recorded`** — never invented.

---

## 1. Chronology (`2026-12-22` → `2026-12-23`)

### `2026-12-22` (*exact time not recorded*)
- **Primary idea:** External validation using **three separate PDF forms**, one per audience, with no overlap:
  1. Health, clinical, management, and academic (`2` pages);
  2. Technical and engineering (`5` pages);
  3. Health data science (`5` pages).
- All three PDFs completed; three model Gmail drafts created/updated addressed to Gabriel himself (no external send).

### `2026-12-23` (*exact times not recorded unless stated*)
- Three PDFs updated and certified, adding a selectable validation-device item (phone, computer, or both; soft recommendation to also open on computer for tables/filters — never computer-only). Health profile options explicitly included **Psychologist** and **Nursing technician** at Gabriel's request.
- **Developer decision (Gabriel):** Validation would **not** be conducted by PDF. Migrated to a **single branched Google Form** covering health, technical/engineering, and health data science. Presentations are shown personally by Gabriel (never attached to invitation emails). Only **two links** go in invitations: (1) live panel, (2) Google Form.
- **Automation:** Form created inside Gabriel's Google account via an OAuth-authorized generator project (**`Gerador — Validação Observatório Pediátrico SIH/SUS`**) with permission to view/manage forms in Google Drive, after Gabriel approved Google prompt #44 and OAuth authorization (*exact time of OAuth step not recorded*). Kept private in Gabriel's account (not shared with third parties) for audit/recreation.
- **Form structure:** (1) Identification, context & consent → (2) Branching: `2A` Health/clinical/management/academic · `2B` Technical/engineering · `2C` Health data science → (3) Common final evaluation (niches A/B/C, methodology, privacy, usefulness, recommendation). Started at **`52`** questions in `5` sections; temporarily **`53`** after a mandatory race/color item was added, then removed (see Item 7 below).
- **Response spreadsheet & permissions:** Linked to private spreadsheet **`Validação — Observatório Pediátrico SIH/SUS (respostas)`** (tab `Respostas ao formulário 1`), email notifications enabled. Only Gabriel is owner/editor of Form and spreadsheet; respondent link allows participating only (no edit access, response editing disabled, participant copy disabled, spreadsheet general access restricted).
- **Controlled tests:** Three identified test responses (`TESTE PETE APAGAR`), one per track (health, data science, technical), submitted, verified in Form and spreadsheet, and deleted from both. Verified state after cleanup: **`0` responses**, headers only.
- **Item-by-item review flow:** Assistant optimizes for clear, delimited items one by one in chat; Gabriel edits/confirms; assistant verifies/updates/shows; only then inserted into the Form. Order executed: health → technical → data science.
- **Verified final Form state (`2026-12-23`):** **`51` questions** (`57` items incl. headers/page breaks), **`0` responses**, branching verified (`Health → 2A`, `Technical → 2B`, `Data science → 2C`, converging to common section), average real time stated consistently as **`10 to 20 minutes`** everywhere (no isolated `"20 minutes"` remained).
- **Model Gmail drafts:** All three drafts updated in place (kept unsent, addressed to Gabriel himself, no attachments, `v5.7.0` copy-paste version block, only panel + Form links, `"A validação é pelo Google Forms."`, personal presentation without attachment, zero patient/sensitive data, `AIH ≠ patient`, no incidence/prevalence/causality claims).
- **Send #1 — Health track (personal friend):** Exact sending time on `2026-12-23`: **`exact time not recorded`**. Subject: `Convite para validação — SIH/SUS Pediatric Observatory`. Personalized warm greeting, explicit criteria, thanks, reply-confirmation request, spaced copy-paste version block (`v5.7.0`), `"A validação é pelo Google Forms."` (removed `"not by PDF"`). Approved verbatim by Gabriel (`"Ok, pode enviar"`). *Note:* referenced `v5.7.0` while an update was in progress; if the version changes, a complementary follow-up email requires Gabriel's explicit approval before sending. *(Name and e-mail omitted pending explicit citation authorization / LGPD minimization.)*
- **Send #2 — Health, management & academic track (pediatrician, shift colleague):** Sent and verified on **`2026-12-23 at 12:27 America/Sao_Paulo`**. Subject: `Convite para validação — SIH/SUS Pediatric Observatory`. No attachments, copy-paste block `v5.7.0`, informal respectful tone (`"você"`, not `"senhora"`), referencing shift contact and partial presentation, track corrected to `"gestão e acadêmica"`, optional closing invitation to forward the email to other professionals if she judges the project's evolution favorably. Approved verbatim by Gabriel. *(Name and e-mail omitted pending explicit citation authorization / LGPD minimization.)*
- **Parallel context (`2026-12-23`, not validation sends):** Live health-manager & epidemiological data-science audits found partial fixes and the P0 above still open; Gabriel subsequently initiated the separate 10-agent simultaneous blind-audit alternative path (see Diary Entry `70`).

---

## 2. All 20 Item-by-Item Corrections (`[FACT]` vs. `[INFERENCE]`)

1. **Three separate PDFs → single branched Google Form.** `[FACT: Gabriel's decision, 2026-12-23.]` *Why:* one link, branching by profile, structured comparable responses, automatic spreadsheet, notifications; presentation shown personally, not attached. `[INFERENCE]`
2. **Estimated time kept at `10 to 20 minutes`** (not tightened to `10–15`), stated as average real time to review + respond. `[FACT]` *Why:* realistic expectation respecting validator time. `[INFERENCE]`
3. **Complete copy-paste template wherever applicable:** `"(Copie, preencha e cole abaixo na resposta.)"` `[FACT: Gabriel's rule.]` *Why:* reduces doubt and standardizes responses. `[INFERENCE]`
4. **Health suggestions merged into final priority-improvements question** (only merge executed). Final wording: *"Você tem sugestões para melhorar o observatório? Se sim, quais são prioritárias? Responda livremente, em ordem de prioridade. Sem sugestões, escreva: Sem sugestões."* `[FACT]` *Why:* eliminates duplication and concentrates open suggestions in one analyzable field. `[INFERENCE]`
5. **Removed *"antes da divulgação ou do piloto"*** from final questions; verified absent from titles/help texts. `[FACT]` *Why:* avoids framing validation around a stage that does not match project state or adding pressure. `[Partly supported; pressure point is INFERENCE]`
6. **Items 6 and 7 kept separate** by Gabriel's express correction: (6) which niche should be prioritized first (`A / B / C / None in current state / No opinion`); (7) justification comparing value, risk, correction effort, and readiness. Niche scores `1–5` or `"Not evaluated"`. `[FACT]` *Why:* choosing a priority ≠ justifying the criterion. `[INFERENCE]`
7. **Race/color question EXCLUDED from the Form** (`2026-12-23 11:28 -03`, Gabriel's final decision). `[FACT]` *Why:* do not ask validators to validate a sensitive breakdown while mapping/completeness is not methodologically proven; never create false data. `[FACT — recorded rule]` Panel rule remains: prove with rigor or remove entirely. Zero orphan race/color text remained in the Form.
8. **Error-severity item gained `"Sem erros/não aplicável"`.** Recorded options: `No error`; `Low`; `Medium`; `High`; `Critical`; `No errors/not applicable`. `[FACT]` *Why:* allow recording absence of a problem without forcing severity. `[INFERENCE]` **PENDING:** `"Nenhum erro"` and `"Sem erros/não aplicável"` are redundant — remove one **only** with Gabriel's decision.
9. **Item 19 reformulated and optional:** *"O que deve ser preservado no projeto? Exemplo: [indicador/tela/recurso] — por que preservar. (Copie, preencha e cole abaixo na resposta.)"* `[FACT]` *Why:* capture strengths not to lose without creating completion friction. `[INFERENCE]`
10. **Validated-version field mandatory** with copy-paste block: `"v5.7.0 — https://gomesai.github.io/sihsus-pediatric-observatory/"`. `[FACT]` *Why:* traceability/reproducibility; never mix responses across versions. `[Strong INFERENCE]`
11. **OS/browser optional**, help text examples only (`Android/Chrome`, `iOS/Safari`, `Windows/Chrome`). `[FACT]` *Why:* helps reproduce defects with low friction. `[INFERENCE]`
12. **Citation authorization mandatory:** `name + institution` · `institution/profile only without name` · `no identifiable citation (anonymized/aggregated only)`. `[FACT]` *Why:* explicit consent before citing identity. `[INFERENCE]`
13. **Validation device:** phone, computer, or both; soft recommendation to also check computer for tables/filters — never computer-only. `[FACT]` *Why:* interpret UX in real context. `[INFERENCE]`
14. **Health track:** practical decisions/questions mandatory (`2+` examples); missing/excess/misdefined indicators optional with template; includes **Psychologist** and **Nursing technician**. `[FACT]`
15. **Technical track `2B` optimized & verified live:** (1) `1–5` mandatory grid (performance, stability, phone/responsiveness, navigation, accessibility, clarity of errors/empty screens, consistency, security/privacy/downloads); (2) *"What did you actually test?"* mandatory checkboxes; (3) optional problem description with template (no patient data); (4) mandatory most serious problem (`none → critical`); (5) optional specific technical fix. `[FACT]` *Why:* separate broad scoring from concrete fixes. `[INFERENCE]`
16. **Data-science track `2C` optimized & verified live:** (1) `1–5` mandatory grid (source/period/update, numerators/denominators/inclusion-exclusion, quality/consistency, missingness/duplicates/small numbers, comparability, rates/proportions/groupings, reproducibility/documentation/metadata, undistorted visuals); (2) *"What did you actually examine?"* mandatory checkboxes; (3) optional biases/limitations template; (4) optional recommended checks/analyses template; (5) optional specific data/documentation fix. `[FACT]`
17. **Invitations reduced to 2 links** (panel + Form), no attachments, `"A validação é pelo Google Forms."`, email reply confirmation request, citation only with authorization. `[FACT]` *Why:* clear action path, less overload. `[INFERENCE]`
18. **Send #1 personalization:** warm personal-friend tone (`"meu irmão"`), affection, criteria, thanks, reply confirmation, spaced copy-paste version block. `[FACT]` *Why:* personal bond drives longer-lasting organic word-of-mouth dissemination (Gabriel's stated reasoning on `2026-12-23`, noting generalized outreach can also complement data gathering). `[FACT as Gabriel's stated view]`
19. **Send #2 personalization:** `"você"` (not `"senhora"`), shift contact + partial presentation, track `"gestão e acadêmica"`, optional closing invitation to forward if favorable. `[FACT]` *Why:* tone matching a trusted colleague; organic forwarding. `[INFERENCE + Gabriel's stated prospection reasoning]`
20. **Common-section proposals NOT all individually confirmed:** Do **not** treat unconfirmed draft wording for interpretation risks, methodology/transparency, privacy/ethics/governance, concerns, usefulness/ease/trust/recommendation `0–10`, errors, final recommendation, justification, contact acceptance, or comments as approved final wording without confirmation or live Form verification. `[FACT — scope limit]`

---

## 3. Non-Negotiable Precision & Privacy Checklist

- `AIH ≠ patient` (one child or adolescent aged `0–17` may generate multiple AIHs). Never write `"X patients/children treated"` for AIH counts.
- Descriptive hospital observatory only — **no** incidence, prevalence, risk, or causality claims; **no** generalization from SIH/SUS admissions to the entire population or outpatient/private care.
- Never claim `"data validated"`, `"audit approved"`, `"ready for wide dissemination"`, or `VERIFIED EVIDENCE` seal while any P0/P1 remains open; **no** institutional endorsement (`HUCF/Unimontes`, `UFMG`, health secretariats, etc.) without documented authorization.
- Never claim race/color is proven/fixed without reproducible proof of dictionary mapping, categories, and completeness.
- Removing names alone is **not** anonymization: complementary suppression must cover totals, marginals, crossed filters, percentages, rates, CIs, charts, GIFs, PDFs, CSVs, methodology text, and form syntheses.
- Never invent replies, deadlines, roles, institutions, or commitments for any validator. Raw response spreadsheet remains **owner-only** (Gabriel).

---

## 4. Ongoing Prospection Operating Rules & Planning Targets

- **Targets (planning only — NOT sends; confirm current names/emails/addresses before any contact):** `8` clinical/management/academic · `6` data science · `5` technical validators; institutional sequence: `HUCF/Unimontes → UFMG ObservaPED → Secretaria Municipal de Saúde de Montes Claros → SES-MG`.
- **Per-send gate:** one person at a time; personal contact first; show Gabriel the **complete exact text** (recipient, subject, body, links, version block) and send **only** after his explicit approval for **that** person. Authorization for one send never authorizes the next.
- **Version check before each send:** verify live panel version and update the copy-paste block if changed from `v5.7.0`. If a version changes after an invite was sent (e.g., Send #1), draft a complementary follow-up email and send only with approval.
- **Format invariant:** only 2 links (panel + Form), `10 to 20 minutes`, zero attachments, personal presentation by Gabriel, no patient/sensitive data, `AIH ≠ patient`, reply-confirmation request, citation only with authorization, optional forwarding request when approved.
- **Private tracker fields (owner-only outside Git):** person, track, sent date/time (`America/Sao_Paulo`), version referenced, reply/confirmation, form completion, citation authorization.
- **When responses arrive:** publish only anonymized authorized synthesis; log every resulting correction item by item (why, date/time, version); re-audit `<5` derivability and race/color proof before any wider dissemination or seal change.

---

## 5. Second Revision (`2026-12-24` — Part 2, Diary Entry `76` `DRAFT`)

- **Technical/engineering track (`2B`):** expanded from `5` to `10` mandatory multiple-choice questions (`6` GitHub code organization; `7` source-to-chart reproducibility; `8` GitHub Actions `"Quality, Privacy & Security"` checks with example; `9` `<5` complementary-suppression derivability with subtraction example; `10` mobile and slow-internet rendering). Reviewed by an organization/orthography specialist agent; verified live after reload (**form total at that milestone: `56` questions**).
- **Common identification:** `"Student"` split into `"Student — health area"`, `"Student — technology"`, `"Student — other area"`, plus optional `"If you are a student, what is your course?"`.
- **Health data science track (`2C`):** expanded from `5` questions with `(6)` residence vs occurrence, `(7)` `AIH ≠ patient`, `(8)` correct population rates, `(9)` race/color completeness/reliability, `(10)` `2015–2025` as `11` complete calendar years (`6–10` mandatory marked options + optional comment), and `(11)` final open question on extending current niches or adding a new branch. Reviewed by specialist agent; verified live.
- **Health/clinical/management/academic track (`2A`):** dropped duplicative *"limits clear to avoid wrong decisions"* item; Q5 rewritten in formal PT-BR (*"Há risco de interpretação incorreta dos dados nos âmbitos clínico, assistencial ou de gestão?"*, example: `AIH ≠ paciente`); added `(6)` residence vs occurrence, `(7)` `AIH ≠ patient`, and `(8)` final open question/niche item (same example as `2C`). Reviewed by PT-BR language/orthography specialist agent.
- **Residence × occurrence integration prompt (`2026-12-24`):** drafted for niches `A/B/C` (charts, comparatives, verifiable infrastructure, blocking gates, Triad diary); code rollout later tracked in Diary Entry `75` (`01faa3e`) and UI null-safety hotfix (`8e2027b`).
- **Open items:** raw responses remain private. **Live Form hygiene completed on `2026-12-29`** (Item #8 deduplicated to `5` options ending with `Nenhum erro / não aplicável`; example string updated `v5.7.0 → v5.7.1`; Section 3 / 5th Form page `Q20` rewritten as conditional contact/re-evaluation with `Sim` / `Talvez (depende da disponibilidade)` / `Não`, leaving `2B Q10` untouched; `11` responses & `73` cards preserved). Item #20 scope limit remains historical context. **Seal remains `IN DEVELOPMENT`.**

---

## 6. First Anonymized Synthesis (`2026-12-29` — Read-Only Extraction)

- **Snapshot:** [`docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md`](./EXTERNAL_VALIDATION_RESULTS_2026_12_29.md) (exact Form == Sheet parity: **`11` responses**, `2026-12-23` → `2026-12-28`, `BRT`).
- **Live Form check (`2026-12-29`):** `5` sections, `73` question cards (`66` core + `7` optional follow-ups; `75` total cards incl. `2` title-only blocks; `74` response inputs incl. separate auto `E-mail*`), `132` spreadsheet columns (`124(DT)–132(EB)` empty legacy columns left untouched to safeguard live sync). All `2026-12-24` expansions (`2A`, `2B`, `2C`, split Student profiles) are live.
- **Aggregates (anonymization retained by developer decision):** Track `2A = 9`, `2B = 2`, **`2C = 0`** (*critical gap; prospection ongoing!*); Device `Mobile = 7`, `Both = 3`, `Computer = 1`; Citation auth `8` name+institution, `2` institution/profile only, `1` anonymized/aggregated only; Final `7` approve w/o reservations, `3` non-blocking adjustments, `1` after adjustments & re-validation.
- **Fixed `v5.7.1` bugs & open critical signal:** Two `v5.7.1` technical observations reported on `2026-12-28` (dark-mode print & `CID-10 / competência` search) were fixed in `b8d238e` / `99b8163` and re-verified live on `2026-12-29` — authorized technical acknowledgment recorded in Diary **Entry `92`** (`≠ peer review / ≠ endorsement`). Separately, `1` Track `2B` response scored Privacy `2/5` and marked `"Sim"` on `<5` derivability **without** specifying a derivable cell — flagged as **open for follow-up**, not dismissed.
- **No peer review, validation completion, or institutional endorsement is claimed; global seal stays `IN DEVELOPMENT`.**
