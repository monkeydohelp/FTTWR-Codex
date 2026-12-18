# FTTW-R GitHub branch and release workflow

Engineering note — 2026-10-24

## Branch and checkout roles

- `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test` is the active development/test checkout. In `monkeydohelp/FTTWR-Codex`, the `main` branch is the Test/development line; there is not a separate branch named `test`.
- The sibling installed `FTTW-R` directory is the stable runtime installation. The GitHub `stable` branch is a cleaned, downloadable snapshot with the game-ready mod under `FTTW-R/`.
- Treat `FTTW-R Test` as the candidate source of truth. Do not develop directly in the installed stable folder, and do not copy a raw Test folder over stable: folder names, INI, theme paths, Python mod identity, and player-facing text differ intentionally.
- Keep candidate/build evidence in the Test lane manifest and report whether it is static, compiled, deployed, or human-runtime verified. Static validation alone is not runtime acceptance.

## Updating GitHub `main` (Test/development)

1. Freeze the candidate state and record the exact source revision, Test DLL SHA-256, validation results, and remaining runtime checks in `FTTWR_BUILD_LANE.json` and the relevant engineering report.
2. Review `git status`, tracked diffs, and untracked files from the Test checkout. Include all intentional Test source, content, documentation, and runtime assets needed to reproduce or run the candidate, including `Assets/CvGameCoreDLL.dll` when publishing a build. Exclude generated PDBs, compiler/intermediate output, caches, logs, temporary staging directories, and recoverable `DevKit/Backups` unless a specific artifact is deliberately part of the repository.
3. Stage in an isolated publishing worktree/clone if the installed checkout's ownership or permissions prevent safe Git metadata writes. Set that clone's push remote explicitly to `https://github.com/monkeydohelp/FTTWR-Codex.git`; do not alter global Git configuration or operate from a stale clone.
4. Inspect the staged name/status list and diff, verify that no unrelated or private files were staged, run the applicable XML/schema and whitespace checks, then make a normal commit on `main`. Push without force. Do not reset or clean the active Test checkout to make publishing easier; preserve its uncommitted work.
5. Fetch/inspect GitHub `main` after the push and confirm its head is the commit just created. Compare the published file list and DLL hash against the frozen candidate manifest. If the local Test lane has later edits, report that main is a snapshot and repeat the controlled sync after those edits are ready.

## Promoting a Test candidate to GitHub `stable`

1. Promote only a frozen candidate with reviewed gameplay/content scope, successful XML/schema and reference checks, a successful DLL build where source changed, and the applicable runtime/save-load checks. If any runtime checks remain, label them explicitly rather than implying they passed.
2. Build the release tree from that exact Test candidate. Package the runtime directories `Art`, `Assets`, `PrivateMaps`, `Resource`, and `Settings`; include the game-ready `FTTW-R.ini` and release README/manifest. Do not package `.git`, `CvGameCoreDLL_Source`, development tooling, backups, PDBs, build intermediates, or temporary audit files.
3. Convert the Test identity to the stable identity consistently: rename the INI to `FTTW-R.ini`, set its mod name to `FTTW-R`, update the theme resource path and Python mod name/display name, and remove Test-only wording from player-facing release text. Search the release tree for stale `FTTW-R Test` references and review every remaining match. Preserve content while normalizing legacy text encoding only when needed for the declared encoding.
4. Before replacing the installed stable snapshot, create a recoverable backup of its prior contents. Copy the reviewed release tree into the sibling `FTTW-R` installation, then compare file counts, relative paths, and SHA-256 hashes against the release staging tree; verify the deployed DLL hash. Keep backup, package, and candidate manifests distinct.
5. Update the GitHub `stable` branch as a cleaned snapshot in the `FTTW-R/` subdirectory, with a release manifest that records the source candidate/revision, DLL hash, file count, static/build/runtime evidence, known limitations, and date. Use an isolated publishing clone when required, inspect the exact staged tree, commit normally, and push without force.
6. Verify GitHub `stable` points to the new commit, inspect the branch archive structure, and confirm the archive contains `FTTW-R/FTTW-R.ini`, the expected runtime payload, and the manifested DLL. The branch archive is the downloadable release artifact: `https://github.com/monkeydohelp/FTTWR-Codex/archive/refs/heads/stable.zip`.

## Order and rollback

For a normal release, finish and freeze the Test candidate, synchronize its intentional development state to GitHub `main`, then create and publish the cleaned stable snapshot from that same candidate. A requested stable-first promotion is still valid, but `main` must subsequently be synchronized from the preserved Test candidate; the stable package is not a substitute for the full Test/development tree.

Never force-push either branch to repair a mismatch. If a published snapshot is wrong, preserve the current branch state, prepare a corrected snapshot from the intended candidate, and push a normal follow-up commit. Keep the previous stable installation backup until the new installation and GitHub archive are verified. Report the candidate SHA, `main` commit, `stable` commit, deployed DLL hash, package validation, and outstanding human-runtime checks separately.
