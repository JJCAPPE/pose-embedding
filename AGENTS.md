# Project instructions

These rules apply to every automated or human change in this repository.

## Journal, publication and Git identity

- Keep the existing research journal at `journal/journal.tex` up to date as
  work proceeds. Add dated entries for proceedings and progress, issues and
  failed attempts, ideas, decisions and their reasons, and next steps. Link
  supporting evidence and distinguish proposed ideas from tested findings;
  never invent results, time spent or researcher reflections. Preserve earlier
  entries and follow `journal/README.md` when rebuilding the document.
- Keep GitHub and the public tracker site up to date with verified work,
  accepted milestones, consequential blocker changes and closure. Commit and
  push completed, verified repository changes through the existing branch/PR
  workflow, and publish relevant tracker/site updates using existing commands.
  Follow the publication cadence below: batch related updates, preserve guarded
  writes and verify the remote commit and live result. Do not redeploy solely
  for intermediate probes or unchanged status.
- Keep journal entries, commits and public updates within the data, licensing
  and privacy boundaries below. Publish only public-safe summaries; never copy
  private activity logs or owner identity into public loaders or exports.
- Use `JJCAPPE <giacomo.cappelletto@icloud.com>` as both the author and committer
  for commits created locally, unless the researcher explicitly requests a
  different identity. Check `git var GIT_AUTHOR_IDENT` and
  `git var GIT_COMMITTER_IDENT` before committing and verify the resulting
  commit. Use repository-local Git configuration if correction is needed;
  never substitute an agent/bot identity or change global Git configuration.
- At handoff, state what was journaled, committed, pushed and published, and
  report any unfinished synchronization or access blocker accurately.

## Research execution boundaries

For weekly or multi-stage research work:

- Start with a short checklist of the requested outcome, required acceptance
  evidence, explicit non-goals, current blocker and next unmet prerequisite.
  Derive completion from the canonical plan/protocol and authorized decisions.
  Use the existing execution record; do not create another planning system.
- Tie each change, job, diagnostic or review to a named requirement, an observed
  blocker or verification of changed behavior. Prefer the next action that can
  produce accepted evidence. Tooling, test counts and publication activity do
  not establish research completion. Do not expand into later experimental
  stages or unrelated improvements.
- Reuse existing commands and reviewed helpers. Add operational code only for
  a demonstrated missing capability; explain the gap before implementing the
  smallest fix. Do not build a new launcher/verifier/staging framework per
  attempt or add approval gates solely because an earlier agent invented them.
  Preserve frozen source and historical tools; use the authorized correction
  path when an immutable tool is defective.
- Before treating a script failure as a scientific blocker, identify the
  canonical requirement it protects and distinguish a bookkeeping defect from
  failed scientific evidence. Never waive an actual protocol check, numerical
  tolerance, independent validation, access boundary or retention requirement
  to simplify execution. Research changes require an authorized amendment.
- Before each allocated diagnostic, state the hypothesis, smallest decisive
  comparison and how either outcome changes the next action. Verify that the
  intended intervention actually occurred. After two consecutive allocated
  diagnostic attempts on the same blocker that neither narrow its cause nor
  unblock a prerequisite, stop further diagnostic jobs/tool-building for that
  blocker. Report the evidence, schedule/resource impact and one recommended
  next approach for a researcher decision. Carry this count across handoffs;
  continue other independent authorized work. Ordinary local fix/test cycles
  are not allocated diagnostic attempts.
- Run checks appropriate to the change and all required stage validations.
  Repeat broader tests/reviews only for changed inputs, a failure or a specific
  unresolved risk. Required fresh resource, identity and authorization checks
  and independent recertification remain mandatory.
- Reconcile stale tracker state at takeover, then publish accepted task/gate
  milestones, consequential blocker changes and closure. Record intermediate
  submissions, probes and metadata recovery in the operational log; do not
  redeploy solely for those events or unchanged status. Batch related public
  updates, preserve guarded writes, and verify the published result.
- Maintain one concise current-state checkpoint in the existing handoff/status
  mechanism: accepted evidence links, active job/release, blocker, next action
  and next check time. Preserve immutable history without copying it into every
  plan, decision record and prompt. On resume, reconcile current instructions,
  receipts and actual execution state before acting; a saved command is not
  proof that it remains safe or unexecuted.
- Keep one SCC controller. Delegate only bounded work with an explicit output
  and no overlapping remote control. Follow the SCC runbook for allocations,
  locks, storage and polling; never create a duplicate monitor or resume a
  user-paused process without authorization. Keep disposable scratch separate
  from retained evidence and never delete evidence to make space.

## SCC completion alerts and continuation

- Every authorized long-running SCC GPU job and dependent CPU validator must
  have its job ID, launch receipt, research worktree, sole controller and
  earliest eligible check in the existing handoff before control is released.
  Keep the legacy Week 5 Codex automation paused. Observe scheduler metadata
  without a model while a job is queued or running.
- Retain validated terminal `qacct` output outside Git and send a deduplicated
  native Mac alert via `scripts/operations/notify_scc_job.py` when desired
  (or use the optional local watcher if armed). Scheduler disappearance alone
  is never terminal evidence.
- The active controller reconciles the private handoff, launch receipt,
  terminal accounting and actual SCC state before acting. It reviews the
  required independent evidence before the next authorized prerequisite or
  records the researcher action needed. Preserve the scientific acceptance
  gates and the ban on later stages. An alert or successful scheduler exit does
  not accept scientific evidence.
- At an explicit pause, earned closure or researcher-action blocker with no
  independent work, disarm the watcher and verify its state. Stop only a
  confirmed foreground metadata wait in the SCC pane. Never interrupt the
  experiment, restart a working SSH session or resume paused work without
  researcher direction. Keep the Mac and its existing SCC session available
  while waiting, and verify visible notifications during setup.

## Local SCC authentication

- On 2026-10-28 the researcher confirmed that the SCC password was saved at
  `~/.config/pose-embed/scc-password` and authorized its use for requested SCC
  connections. Check availability and the helper's ownership/permission checks
  without displaying its contents. Never print, source, export, commit, upload
  or paste the password into chat, command arguments or tmux buffers.
- Use `scripts/scc_password.py` only as OpenSSH's password callback, with
  `SSH_ASKPASS` set to its absolute local path and `SSH_ASKPASS_REQUIRE=force`.
  Follow [the SSH handoff instructions](docs/protocol/scc-v3-runbook.md#local-ssh-password-handoff),
  including strict host-key checking and one password attempt. Never invoke
  callback mode directly or capture its output. Only the researcher runs
  `--store` in their own Terminal when replacing the saved password.
- Keep one controller of the existing local `remote` tmux session. Inspect
  its current pane/process state and reuse the verified SCC username and host.
  Restart only a confirmed failed or pending login; preserve working sessions
  and active jobs. The callback cannot be added to an already-running SSH
  process. Duo requires a separate response and the researcher's approval.
- Credential access does not authorize research jobs, resume paused work or
  change protocol gates. This file records the mechanism, not the secret or a
  guarantee that a previous connection is still live.

## Canonical intent

- Read `plan/research-plan.v3.md`, `plan/research-plan.v3.json`, and
  `docs/decisions/0004-frozen-one-shot-v3.md` before changing the current plan.
  The v3 website publication does not implement or authorize scientific v3 runs.
  Before changing scientific behavior, also inspect the applicable existing
  v1/v2 protocol and hash-bound configuration. Preserve their history and the
  final tracked prospectus; do not relabel prior artifacts as v3.
- This is independent research. `docs/protocol/independent-research.md`
  supersedes historical advisor sign-off requirements. Record researcher
  decisions and result-blind amendments; retain all scientific and licensing safeguards.
- The December comparison is full contextual recipe versus standard
  contrastive recipe, with SupCon descriptive, frozen MotionBERT, three paired
  seeds, and 20 epochs. The v2 26-method fine-tuned benchmark is historical
  scope. All nine final heads must be trained and locked before novel opening;
  the optional control and post-opening extensions are omitted.
- A null or negative contextual result is a successful scientific result. Never
  adjust a split, corruption, metric, or claim after seeing novel-test outcomes.

## Data and experiment safety

- Never commit NTU data, checkpoints, embeddings, caches, full run artifacts,
  credentials, participant information, or private correspondence.
- Use `POSE_EMBED_DATA_ROOT` and `POSE_EMBED_ARTIFACT_ROOT` for licensed inputs
  and generated runs. Keep only manifests, hashes, configs, compact summaries,
  and permitted final deliverables in Git.
- Final-test commands must validate the locked protocol hash. Do not reuse the
  upstream MotionBERT loop that evaluates the novel classes during training.
- Pair seeds, head initialization, physical `P x K` batches, and query
  corruptions across methods. Gradient accumulation is not a substitute for a
  physical contextual-loss batch.
- Preserve every run manifest. Never overwrite or hand-edit result artifacts.

## Upstream and licensing boundary

- Resolve sources through `third_party/upstreams.toml` and
  `scripts/fetch_upstreams.py`; do not add gitlinks or commit upstream clones.
- The pinned contextual-similarity repository has no license. It is
  reference-only: do not copy, vendor, adapt, or redistribute its code.
- Retain upstream headers and attribution for any permitted minimal MotionBERT
  compatibility port. Do not add a repository-wide license without explicit
  researcher authorization following rights review and applicable BU requirements.

## Tracker and database

- Public pages contain only public-safe plan and progress data. The activity log
  and owner identity must never enter public loaders or exports.
- Supabase RLS is the authorization boundary. Every exposed table requires
  explicit grants and RLS; `authenticated` alone is never authorization.
- Client updates must filter by both row ID and expected `version`, omit
  `version` from the payload, request returned rows, and treat zero rows as a
  concurrency conflict. Database triggers increment versions.
- Never expose a secret/service-role key or add privileged functions to the
  `public` schema. Keep privileged functions in `private`, fix their search
  path, and revoke execution from API roles. The sole narrow exception is the
  fixed-search-path boolean ownership predicate required by RLS and the
  security-invoker `owner_access` view; `private` must remain outside the
  PostgREST exposed-schema list.
- Keep owner UUIDs only in the non-exposed private ownership mapping. App users
  cannot create projects; production ownership is assigned by the administrative
  seed command after the sole Auth user exists.
- Treat `supabase/config.toml` as local-only. Hosted Auth must have public sign-up
  disabled and its Site URL/redirect origins verified against the live Vercel
  deployment before editing is enabled.
- Closed-week task, gate, source-link, and plan edits require an explicit,
  audited reopen reason. Reflections may be added while closed.

## Change discipline and checks

- Preserve unrelated local changes. Make surgical edits and remove only files
  made obsolete by your own change.
- Keep the Python 3.11 `uv` lock and Node 24 `pnpm` lock reproducible.
- Before handoff, run the applicable subset of:

```bash
python scripts/verify_workspace.py
uv sync --locked --group dev
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
uv run pytest
pnpm --filter @pose-embed/tracker lint
pnpm --filter @pose-embed/tracker typecheck
pnpm --filter @pose-embed/tracker test
pnpm --filter @pose-embed/tracker build
supabase db reset
supabase test db supabase/tests --local
supabase db advisors --local --type security --fail-on warn
```

- Record what was verified and any environmental blocker. Do not claim a live
  deployment, remote migration, dataset result, or GPU result without evidence.
