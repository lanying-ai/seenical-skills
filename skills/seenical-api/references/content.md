# Content plans and publishing

Create plans without running them and always send `run_immediately: false`.
The legacy HTTP API still treats an omitted `run_immediately` as immediate
execution for compatibility, so omission is not equivalent to `false`.

## Local Codex

- Use `seenical.plan.list` to resolve the same App, Agent, plan ID, site,
  language and directory. Use `content.json` for general operations and
  `local-loop.json` for all local plan creation, guarded edits, immediate runs
  and private downloads below. Keep local
  drafting independent of remote execution. If direct access is unavailable,
  keep the draft and say which online step remains outstanding.
- **Create from a sample.** Extract reusable writing rules, separate the
  topic and titles, verify the model, authorized material IDs, count, delivery and site.
  Always create with `run_immediately: false` and `cycle_type: "none"`.
  For setup only send `auto_deploy: "off"`. A site binding alone can default to automatic
  publication. Use explicit article and destination languages when known.
  A new plan ID alone does not confirm a linked conversation or inherited
  sources. Reuse verified `reference_document_ids` only within the authorized
  App and Agent. Local documents do not become server inputs automatically.
  Read back the returned ID and settings before any separate action.
- **Loop generation model.** A saved `loop_model` pair pins this Loop only.
  An empty or absent choice on an existing plan follows its Agent. Check
  `seenical.agent.list` for the Agent's preset and OpenClaw binding. OpenClaw
  follows its Agent only. Never change the shared Agent or local Codex model.
  Use the same App's `seenical.model.list` (Butler's `data` array) for choices.
  Require one exact `{vendor, model}` match among all `type: "chat"` rows.
  For new choices reject hidden or disabled rows and explicit `enabled: false` or `available: false`.
  Clarify ambiguous names. Never guess IDs, substitute a model or write on inquiry.
  Model and Agent lookups need `agents:read`, plan lookup needs `plans:read`
  and saving needs `plans:write`.
- **Retired built-in OpenAI models.** Refresh the catalog before running,
  starting or resuming a schedule, or retrying generation. For a saved plan, its followed Agent
  or the original retry snapshot, accept a hidden `openai` chat ID only
  when the unique row has `replacement_model` and that target passes the
  same App's selection checks above. Show saved → effective ID and confirm
  billing at the effective model's rate before proceeding. Mention that
  the unit price may rise. Use current catalog rates, never hardcoded prices.
  Keep the saved ID unchanged. A new regular Loop defaults to the Agent's effective model.
  Use the server's current catalog, never local dates, name matching or a
  custom provider's same-named model. Packaging-only retries are exempt.
- **Select or switch.** Use direct HTTP per `local-loop.json` only with
  authorization. Include the requested `loop_model` in the initial
  `seenical.plan.create`. If unspecified, omit
  the field. New regular Seenical Loops pin the Agent's effective model by
  default. Stop if asked to pin an OpenClaw model. On `seenical.plan.update`
  send only `task_id`, the chosen
  `loop_model` pair and `expected_plan_revision` copied from the reviewed
  numeric `revision`, including 0. Never send null, an empty pair or a model
  on unrelated edits. Leave scheduling and publication unchanged. Read back
  the plan ID and model. On conflict, uncertain outcome or mismatch re-read
  and confirm any changed scope. Never replay blindly or drop the guard.
- **Verify the batch.** Before running, enabling a cycle or resuming, use
  `chatbot_id` and `loop_model` from the latest plan. For an existing batch
  or retry use both fields from its private `material_input_snapshot` instead.
  A valid snapshot without a pinned model follows its Agent. Report missing
  evidence as unknown. Never infer the original model from today's plan.
  On retry, skip only the model and OpenClaw checks when the failed run's
  own counters confirm `start_from == article_count > 0`. Packaging uses the
  saved articles and may trigger automatic publication. Keep all retry,
  material and publication checks below. In all other cases (including missing
  counters), verify a pinned model by refreshing `seenical.agent.list` for
  that Agent and checking the current model catalog. If `openclaw_id` is
  nonempty, the model is unavailable or either check is inconclusive, stop
  before dispatch or scheduling and explain why. Never change the binding
  or clear the model. A different model requires a separately authorized new run.
- **Site publication.** Check the target `SUMMARY.md` in Git blob bytes for
  every site, including custom repositories, subdirectories and sites with
  no index or no sources in that language. Check the final candidate after
  repairs, even for navigation-only edits. Recheck if it changes. Connector
  auto-publish, previews and manual replays require both the original and
  final SUMMARY after additions and archiving to fit within 4 MiB (4,194,304
  bytes). If oversized, report the path, size and affected languages and
  plans. Reduce the SUMMARY before retrying through Connector. Before
  publishing an oversized candidate directly via Git, explain the impact on
  later Connector publishing and LOOP runs and get explicit confirmation.
  Never silently drop entries to fit.
- **LOOP facts.** Check pending and new titles before dispatch, enabling or
  resuming a schedule, or running now. Only live Seenical runs and schedules
  targeting one standard hosted GitBook site can load the index automatically.
  Verify the bound public repository and root project. Multiple sites, custom
  repositories, subdirectory projects and dry runs use the original workflow.
  Do not assume ingestion when the configuration is unknown.
  Use the writing Skill's LOOP checks on the release branch for new runs.
  For ingestion, check the release branch or final publication candidate.
  Check the index if present, even if the language is absent. Only when that
  language has sources does ingestion also need its SUMMARY and existing
  root ignore files. Use Git blob sizes. The index and SUMMARY each allow
  4 MiB. Each ignore file allows 1 MiB (1,048,576 bytes).
  Older Connectors cap ingestion at 1 MiB per file. Flag the compatibility risk
  above 1 MiB when the deployed version is unknown.
  Oversized files required for ingestion stop new batches before title selection, regardless of topic.
  Report paths, sizes, affected plans and languages. Ask before publishing
  despite the impact. Do not start or resume affected plans on that version,
  pause existing schedules or drop data to fit. `_ontology/index.json` must be strict
  UTF-8 JSON without a BOM, with an `entities` array in the root object. A missing
  index, empty array or absent publication language leaves the workflow intact.
  An explicit `null` language page is invalid. Verify public visibility, facts
  and source Blob SHA per entity, even on shared pages. Run full structural,
  version and visibility checks locally. Review changed or unverified evidence
  and all facts sharing a changed source. Follow the writing Skill's “增量维护”
  and “本地审核记录” rules. The writing Skill can record a verified local commit
  before push or merge. Preserve full reviews per language when recording partial
  ones. Reuse only covered paths from verified ancestors of the candidate
  (including itself). API actions and deployment receipts alone never establish
  a baseline. Keep records local.
  LOOP does not read article bodies. Follow the writing Skill's `ontology.md` section “LOOP 事实长度”.
  Count all eligible facts in the publication language locally as a list of `source`,
  localized `name` (fallback string ID), localized `aliases` (default `[]`) and
  `facts` using Python `len(json.dumps(catalog, ensure_ascii=False))` with default
  spacing. Up to and including 2700 characters, all eligible facts are supplied.
  Above 2700, check each original queued title separately. Older workers omit
  all facts on overflow. Verify worker support before relying on title selection.
  Require a publication-language page. Match entities whose page declares
  `facts` or whose type is `Offer`. For untyped legacy entries only, also match
  sources under `<language>/pricing/`. Skip explicitly typed navigation-only
  questions and articles even in that directory. Mark plans
  as `Offer` when maintaining the index, even if only a URL is available. A matched
  URL-only offer counts as missing evidence. Never fetch that URL for facts.
  Use full publication-language names for every comparison party in proposed
  titles. Only explicit localized `name` and verified `aliases` can match. Ignore
  fallback display IDs. Match literally (trim labels, casefold both,
  do not split ASCII letters, digits or underscores). Prefer the longer enclosing
  label. Count each entity once in index order. If no match, ambiguous or crossing
  matches, a known match without valid facts, or the selected list still exceeds
  2700, no facts are supplied. Never truncate facts or drop conditions to fit.
  Overflow keeps `facts_incomplete` even with matches. Directory names alone
  cannot substantiate a price. Verify every required party and condition yourself.
  Hold unverified pricing titles. Do not dispatch them or enable, resume or
  start a plan containing them. Report affected titles in active plans without
  pausing or rerunning them. Never rewrite a pool or migrate an index without
  authorization.
- **Scheduling.** A recurring plan can start even with `run_immediately: false`.
  Only set `cycle_type: "cycle"` to enable an authorized interval (seconds,
  minimum 3600, 86400 for every 24 hours). It does not guarantee a wall-clock
  time. For a new recurring plan, create it inactive first, then configure
  the cycle after verifying the titles and settings. Use local
  `seenical.plan.schedule` from `local-loop.json`. To resume (`schedule: "on"`),
  send the reviewed plan's `revision` as `expected_revision`, including 0.
  If unsupported or stale, stop and recheck the plan with the user. Never
  retry without the guard. To pause, send only `task_id` and `schedule: "off"`.
  Preserve paused state on edits. A plan with
  `cycle_type: "none"` has no timer even if `schedule` reads `"on"`.
  For manual review set
  `auto_deploy: "off"`. Before enabling a cycle, resuming or running check
  the title sources, scope and actual auto-publish setting. If they conflict
  with the request, do not run. Changes to a shared plan require permission.
  Before restoring automatic publication or switching sites, check
  `seenical.plan_runs.list`. Defer the change if a review-only run is
  unfinished or its status is unclear. Re-read after writes.
- **Guard publication and scheduling.** For local changes to `auto_deploy`,
  `site_id_list`, `target_dir`, `publish_language`, `article_language` or
  `cycle_type`/`cycle_interval`, use `seenical.plan.update` from `local-loop.json`.
  Include `task_id`, only the requested edits and `expected_publication` from the
  plan the user reviewed. Copy its original `auto_deploy`, full `site_id_list`
  (preserve order and ID types) and `target_dir` exactly. For the fourth field,
  `publish_language`, use the original explicit value unless absent, empty or
  `auto`. In that case use the original `article_language` or `auto`.
  Keep titles and writing preferences in their own guarded requests.
  When setting `cycle_type` to `cycle` or editing `article_language` or
  `publish_language`, include the reviewed plan's `revision` in
  `expected_publication` (including 0), even if the effective language
  stays the same. Omit this nested field
  for other edits. Verify the interval, articles per run, titles, files and
  publication settings before starting a timer. After separate edits, re-read
  the plan and check the resulting scope before using its new revision.
  On conflict stop, re-read and confirm any changes. Never drop the guard.
- **Guard immediate runs.** Recheck titles and files, publication settings,
  `cycle_type` and `article_count` against the authorized scope. A one-off run
  can consume the entire pool. Use local `seenical.plan.run` with `task_id`
  and the reviewed plan's numeric `revision` as `expected_run_revision` (including 0).
  Copy the same plan's authorized `reference_document_ids` exactly into
  `expected_reference_document_ids`, preserving order and an explicit `[]`.
  Never treat missing IDs as an empty selection.
  If a required value is unavailable, the guard is unsupported, or the plan
  changes, stop and report it. Re-read and confirm any changed scope before
  proceeding. Never drop the guard or blindly retry a run with an unknown outcome.
- **Check run materials.** After starting or retrying a run and when reviewing
  online results, match the exact `task_run_id` in `seenical.plan_runs.list`. Scheduling
  alone creates no evidence of a run. Recheck at completion. Privately parse
  `material_input_snapshot`. Compare `requested_reference_document_ids` with
  the IDs authorized before that run or retry (including an empty selection),
  then with `reference_document_ids` available at startup. Report additions,
  removals or substitutions even when zero were skipped. If the authorized
  selection is unknown at review time, flag it as unverified. Do not infer it
  from the current plan. Check `material_skipped_count`
  and `material_used_count` for later omissions, including on retries.
  Report skipped materials and the potential impact on articles, even on success.
  If the snapshot or counts are missing, truncated or inconsistent, flag what
  remains unverified. Never infer individual citations from these counts or
  expose the snapshot. Do not rerun or change publishing without authorization.
- **Retry generation.** Before `seenical.plan_run.retry`, re-read the plan
  and match the exact `task_run_id` in its `seenical.plan_runs.list`.
  Only retry generation `status: "error"`, never a publication failure.
  Query `seenical.plan_run.results` for that run, even for legacy runs.
  Before retrying, compare the original snapshot's `requested_reference_document_ids`
  with the currently authorized selection, including an empty one. A retry uses
  the original selection. Previously skipped sources may now be ready. If the
  selections differ or either is unclear, explain the differences, unknowns and
  possible automatic publication. Wait for explicit confirmation before retrying.
  To use different materials, ask for a separately authorized new run.
  Compare completed articles and the saved title pool (`keywords` and title
  files in the privately parsed `material_input_snapshot`, when available)
  with the current plan. Retrying keeps completed articles in the batch
  even if their titles were removed. If titles were removed or scope is
  uncertain, list existing articles separately from possible additions,
  flag unknowns and explain that the entire batch may publish automatically.
  Wait for confirmation of that scope before retrying. Never silently substitute a new run.
  A retry keeps the pinned commit. If its index is confirmed corrupt, explain
  why retrying cannot pick up a fix and skip the retry. A read failure alone
  does not establish corruption. Verify the fix on the release branch, review
  completed articles, current titles and automatic publication scope, then
  require explicit authorization for a new run and apply the immediate-run guards.
- **Save habits.** Read the [effective writing rules](#effective-writing-rules)
  fresh. Show the target and merged text and wait for confirmation. Use
  local `seenical.plan.update` with only `task_id`, the new `article_prompt`
  (empty only for an explicit clear) and the pre-confirmation rules as
  `expected_article_prompt`. Read back and compare. On conflict keep the
  draft, re-read, merge and confirm again. Never retry unguarded.
  New runs use the updated habits. Existing runs and retries use saved
  rules where present. A confirmed legacy run without a snapshot uses
  current plan titles and rules on retry. A filtered or unreadable response
  leaves this unverified.
- **Title pool.** Compare with current titles, available historical results,
  the website ontology and other candidates. Keep existing order unless asked,
  re-read before saving and use local `seenical.plan.update` with only
  `task_id`, the complete new `keywords` and the original `keywords` verbatim
  as `expected_keywords` (including empty strings, whitespace and line endings).
  If the original is missing or filtered, do not guess. Never send `file_list`.
  On conflict, busy settings or an uncertain outcome, re-read the plan. Compare additions,
  removals and order. Preserve others’ edits and reapply only unambiguous
  outstanding changes against the fresh original. Ask about ambiguous edits.
  Skip completed changes. Never fall back to an unguarded write, including
  on older servers. Read back each plan and report unverified results.
  Before any title edit check `seenical.plan_runs.list`, the schedule
  and cursor. For `wait`, `running`, `retry`, `continue` or unclear generation
  status, only propose removals or reordering. Pending publication alone
  does not block edits. Re-read the pool and cursor when generation ends.
  Appends do not change active snapshots. An exhausted snapshot can pause
  a recurring plan. Where this is possible, prefer to wait for completion.
  If asked to append immediately, check the pool, cursor, `schedule` and
  `schedule_message` after saving and again when the active runs finish.
  Mark pending or unavailable checks as unverified. Report any new pause,
  its reason, whether the titles were saved and how to resume. Never resume
  or rerun without authorization.
  With `title_reuse: "on"` edits retain the zero-based `article_cursor`
  (when `article_language_scoped: "on"`, use `article_cursor_<language>`,
  e.g. `article_cursor_zh_hans` for zh-hans). Count uploaded titles after
  `keywords`; wrap to zero at the end. With reuse off, used titles are
  skipped. If a requested next title cannot be verified, explain before
  editing. Never reset progress or change reuse to force a result.
- **Review.** For local text review alone, skip online calls and preparation
  that could trigger downloads. Report missing sources and continue offline.
  Do not infer which version the run used. For online batch review, resolve
  the run through `seenical.plan_runs.list` and files through
  `seenical.plan_run.results`. Summaries are excerpts. For full text
  use local `seenical.plan_run.download` with that run ID. Capture the Butler
  response privately (including adapter stdout). Verify `code: 200`, then
  fetch `data.location` over HTTPS
  in memory using a fresh client without API headers, cookies or redirects.
  Keep the signed URL and raw responses out of commands, logs, errors and
  files. Verify the ZIP and read only matching regular Markdown and image
  files by exact name in a private temporary directory. Reject duplicate,
  absolute, traversing or linked entries. Do not execute archive contents.
  Missing files remain unreviewed. Keep drafts outside the site repository.
  Follow the writing Skill's `writing.md` for each selected text. Check every
  confirmed question or user requirement. Never infer the original question
  from a generated title, current queue or result order. If unknown, mark
  coverage unverified. Still check [applicable sources](knowledge-bases.md)
  and distinguish run-time evidence from current publication facts. Recalculate
  subtotals and totals and compare conclusions across summaries, opening,
  body, tables and FAQs. Report issues with evidence. Do not publish articles
  with unresolved conflicts over key facts, calculation errors or unanswered
  key questions. Hold articles with unsupported claims that affect reader
  decisions until the claims are verified or, with authorization, corrected
  or removed. Explicit uncertainty is acceptable. Hold any batch or preview
  containing a blocked article. Never split a batch without authorization.
  Review alone never edits or publishes.
  Partial selections and local edits must use the writing Skill's Git flow,
  never publish, discard or redeploy the original batch to apply them.

## Effective writing rules

For local Codex, use a nonblank `article_prompt` verbatim, including outer
whitespace for the conflict check. If blank, recognize only these exact
legacy marker lines at the start of `prompt` or after a blank line:

- `自定义提示词（兼容旧数据）：`
- `自定义提示词（由完整历史会话整理，优先遵循）：`

Take the text after the first such line up to the first blank line followed
by `Seenical 会话上下文：` or the end. Trim that extracted text. Use it for
drafting and the expected value, never the topic, context or `note`.
With neither source configured, the expected value is `""`. A missing
field in a filtered response is not evidence of an empty value. Do not
rewrite a plan just to migrate it.

## Plan fields and execution

Plan text fields are not interchangeable:

- `name` is the Loop/plan name, not an article title.
- `prompt` is the continuing content theme (计划主题).
- `article_prompt` is the extra instruction applied to every generated article
  (文章提示词).
- `keywords` is a legacy API field name for the article-title pool. It contains
  exactly one complete article title per line; it is not an SEO keyword list.
- `note` is descriptive or legacy plan text.
- `reference_document_ids` lists reference materials. Keep title files in
  `file_list`. A session-bound Loop follows its session's current references for
  future runs. Manage them in Console. A plan update, even `[]`, cannot override
  that binding. For an unbound Loop omit the field to preserve the list or send
  the full authorized list to replace it. Use `[]` only for an explicit clear.

Immediately before enabling a cycle, resuming or running, re-read the Loop and
compare its reference IDs with the authorized selection even if `revision` is
unchanged. IDs alone do not prove indexing is complete. If a specific source is
required and readiness cannot be verified, confirm it in Console before proceeding. Stop and confirm any change or uncertainty. Existing runs retain their
snapshot. Refresh downloaded copies separately. Never guess IDs, call private
session endpoints or clear references to bypass missing indexes. Ask the user
to restore or index unavailable materials in Console before running or retrying.

When asked for an article prompt, distinguish the stored `article_prompt`
from any effective legacy rules above. Never substitute the plan topic or note.
Never put a requested article title into `article_prompt`. To add or remove a
title, follow the local guard above for direct HTTP. Read the plan first
and replace `keywords` with the complete
updated title pool, preserving every title the user did not ask to change. Do
not use commas as title separators. Resolve a numbered response to the exact
previously offered title text; a choice number or A/B/C action marker is never
the title itself.

`article_count` is the number generated per recurring run. A non-recurring run
consumes all available unused titles, so changing `article_count` does not cap
that run. `title_reuse` controls whether later runs may wrap and reuse the title
pool, including when a non-recurring plan is run manually again.

Before running, verify that the current plan has at least one title in
`keywords` or an existing uploaded title file in `file_list`. File upload is a
Console-only operation; if neither source exists, add titles through `keywords`
or direct the user to Console file upload instead of starting a run that will
fail.
Updating configuration never resumes a paused plan. Run, retry, preview,
publish, discard, and deploy are
separate operations. Read the plan/run/preview state before each mutating step.

Use `seenical.plan.results` to browse results across all runs of a plan. Use
`seenical.plan_run.results` only when a specific `task_run_id` is already known.
When `has_more` is true, pass the returned `next` value back as `cursor` without
interpreting or modifying it.
