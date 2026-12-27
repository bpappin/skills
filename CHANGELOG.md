# Changelog

Notable changes, in prose, for anyone who has not been watching the
commits — including future you.

**Optional.** Nothing depends on this being current: skills carry their
own `metadata.version`, and that is what the update check reads. Keep it
up when a change is worth explaining, skip it when it is not. If you
ever publish a release, whatever is here becomes its notes.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

Nothing yet.

## [2026.12.27]

### Added

- **The light set has `triage`.** The light skills covered work that starts from a plan - research, a decision, a PRD, slices - and had nowhere for work that arrives sideways: a bug mentioned in passing, a "we should", something found in the middle of another story. `to-stories` and `housekeeping` both said such work becomes a new story file, which meant writing acceptance criteria for something nobody had decided to do. Light `triage` captures it as a file in `docs/stories/` with a purpose and its open questions and no criteria, in the same `STRY-` sequence so the ID survives, and later triages it: ready (`todo`, with criteria and `AFK` or `HITL`), `needs-info` with notes in the file, or `dropped` with the reason - and a rejected enhancement is recorded by concept in `docs/reference/out-of-scope.md` so it is recognised when it comes back. It is written for a project with no tracker, so the full skill's role tags, dimensions, priority field, agent-brief comment and setup check are not there; the story body is the brief. Light `to-stories` and `project-docs` now know the two new statuses and where captures live, and the set's README and `WORKFLOW.md` count twelve.

### Changed

- **`git-guardrails-claude-code` has an override, and blocks commits.** The hook refused every push with no way to allow one, so a user who did want the agent to push either did it by hand or took the hook out. It was worse with two copies: every wired hook checks every command, so where a newer copy at user level had an override and an older copy sat in the project, the project copy went on refusing after the user had allowed the command, and the message did not say which copy had spoken. The script now runs on two hooks. It refuses commit and push unless the user opens a message with the word `git-ok`, which allows both in that session for ten minutes, and it refuses `reset --hard`, `clean -f`, `branch -D`, `checkout .`, `restore .` and a forced push regardless. The word counts only at the start of a message the user typed - past any note the app has put in front of it, since an app that prepends a status block to every message otherwise leaves the override dead for the whole session; the marker is a file per session under the user's own Claude directory, outside the repository; and a command that names that directory is refused, so an agent cannot switch the override on. Copies at project and user level share the marker, so one switches it on for both. Two things to know when updating: commits are blocked now, which they were not, and a copy already in a project's `.claude/hooks/` was put there by hand and is not touched by the installer - replace it with the new script. `git-guardrails-gemini` is unchanged.
- **The document skills say what they are not for.** Choosing skills from their descriptions alone, a smaller model turned on `to-prd` and `to-adr` for a UI design task, and `project-docs` beside `to-adr` for a decision. Nothing in `to-prd` or `to-adr` ruled out interface design, though `to-rad` already did; both now do, and point at `to-ux` where the suite has it. `project-docs` did say it does not author documents, but in the abstract; it now names what it is not for writing. to-adr 1.6, to-prd 1.7, project-docs 1.46; light to-adr 1.3, to-prd 1.5, project-docs 1.14.
- **The installer registers the tracker with more agents, and says which ones it missed.** The registration step wrote the tracker's MCP server into six agents' own configs and nothing else, so every other agent loaded the skills from `.agents/skills` and then had none of the tracker tools those skills call: skills visible, tools absent, and nothing in the installer's output to say why. It now also writes the server to `~/.agents/mcp.json`, the shared file that tools following the `.agents` convention read, merging with the entries already there and leaving the file readable by the user only, since it holds the token. It registers directly with Cursor, Kiro, Zed, OpenCode, Grok, Pi, Cline and OpenClaw as well, each checked against an installed build or the tool's own documentation; the per-agent writes that were already there stay, because those agents do not read the shared file. The step ends by naming every installed agent it could not set up and why, with the endpoint to add by hand: a config with comments that a rewrite would lose, an agent whose add command asks for the token itself, one whose format is not confirmed. Two details worth knowing. An agent's own add command is only run after its help shows the header option, because several agent CLIs treat arguments they do not recognise as a prompt, and on such a build the command would send the token to a model. And OpenCode's file is written directly rather than through its add command, which records its arguments, token included, in a log. The stale-token check covers the new registrations. Applies to the GitHub connection as well as YouTrack.

## [2026.12.04]

### Changed

- **A finished story moves to review without a question first.** `story-workflow` told the agent to confirm with the user before every completion move, so each story that passed its completion check stopped to ask, and the answer was always yes. The review or testing column is not done: it means the implementer thinks the work is finished and it is waiting to be verified, the move is reversible, and that column is where the person's look at the work happens. The agent now makes that move itself and says that it did. Confirmation is kept for the move that has no check after it - straight to the done column on a board with no review column, and closing an issue on GitHub without a project board. Setting State to its resolution follows the same rule as the Stage move it goes with, and the skill now says to read the project's fields first: a project with only one of the two fields refuses the other. The `story_complete_story` tool's answer said to confirm with the user and now says the same as the skill; app 0.7.1, and a deployed app keeps the old wording until it is redeployed. story-workflow 1.33.

- **`to-rad` has a shorter description**, in both skill sets. It was inside the 1024-character limit but three times the length the standard suggests, and every installed skill's description is loaded at the start of every session. The boundaries it draws are unchanged: a "DD" is a RAD, UI design is not, and a decision already made is an ADR.

### Fixed

- **A link between two articles opened nothing in YouTrack.** `yt-sync.sh` pushed the relative path a document uses in the repo (`../decisions/PROJ-A-7_title.md`), and YouTrack serves its pages with a base of `/`, so the path resolved against the site root and landed on "can't find it". Writing the article's ID beside the link did not help a reader: YouTrack renders a bare ID as the article's title, so the title appeared twice and the first one was still dead. The sync now translates at the API boundary - `articles/PROJ-A-7` in YouTrack, a relative path on disk - in both directions, including an article URL pasted in the browser, and leaves code spans, fenced blocks and links to anything that is not an article as written. A new document's links to other new documents get their IDs in the same sync. Articles that still hold path links are converted on the first sync after the update, so expect that run to report every linking article as pushed. One visible cost: YouTrack's "Items mentioned here" panel counts bare IDs and may not list articles linked this way. Moves are now applied before content is compared, so re-parenting a section is no edit to the articles that link into it; following a move also keeps the trailing slash on a directory link and leaves an image's bare filename alone, where it used to become a path and break the embed. The sync state is saved before the pushes that follow a move or an ID rename, so a failed request there cannot turn a moved file into a second article. Covered by `trackers/youtrack/tests/sync-links.py`, which runs the real script against the stand-in API and fails each of those pushes in turn. The GitHub wiki sync already rewrote links both ways and is unchanged, and `light-skills/` has no sync. project-docs 1.45.

- **A new document in a section that had moved in YouTrack got a second section of its own.** When a section was renamed or re-parented in the KB, `yt-sync.sh` moved the files it tracked and left behind anything it did not: a document written since the last sync stayed in the old directory, which no article owned any more, so the sync created a duplicate section there and filed the document under it. No failure was needed. A section's move is now its directory's move: untracked documents, images and anything else beside them follow it, links to and from them are rewritten, and the document is created under the section it was written in. A file whose place is taken is left where it is, reported, and not created in that run. A dry run reports the same plan.

- **A sync that failed while creating articles created them again on the retry.** `yt-sync.sh` recorded new articles only when the whole run had finished, so one failed request left every article created before it unknown to the next run, which made a second article of each. Recording them was not enough by itself: the retry lays the tree out from YouTrack, where a section whose children were never created looks like a leaf, so it flattened the section and created another one for the files left behind. Each article is now recorded as soon as it is created and marked `settling`, keeps its path on the retry, and takes its final name once the rest exist. An article pulled for the first time is recorded at once for the same reason. A request the server carried out but whose response was lost still cannot be recorded, and the binding says to check for that article first. `trackers/youtrack/tests/sync-links.py` fails each creation in turn, once and twice over, and compares the retry with a run that never failed. project-docs 1.45.

## [2026.11.17]

### Fixed

- **A story tool given an argument name it did not know answered a different question.** `story_project_dimensions` takes `projectKey`. Called with `project` instead - the name the binding's own config file uses - it dropped the argument without a word, found no project named, and fell back to the caller's focused story. Focus is one value per account, not per project, so where one account serves several projects it points wherever the last agent left it: the call came back with another project's subsystems and topical tags, correctly labelled and easy to miss, and an agent proposes what it is handed. Every `story_*` tool had the same silent drop, and for the ones that write it meant ticking criteria or logging work on the wrong story. In the story-tools app (0.7.0) every tool now refuses an argument name it does not declare, lists the names it takes, and says which one was probably meant. `story_project_dimensions` also accepts `project`, never takes the project from focus - it refuses a call that names neither a project nor an issue - and reports how it resolved the project. The bindings in `to-issues`, `triage` and `story-workflow` say to name the project on every call and check the answer. The app has to be redeployed for any of this to take effect.

## [2026.11.15]

### Fixed

- **Issue links kept going in backwards.** The tracker's built-in `link_issues` takes `issueToLinkId`, `targetIssueId` and `linkType`, and makes the *target* the subject of the sentence: "target *subtask of* issueToLink". Its parameter descriptions read the other way - "the issue to link from" is the object - and the YouTrack bindings in `to-issues`, `triage`, `story-workflow` and `story-reconcile` named the tool without saying which way round it runs. An agent following the names made the parent a subtask of its own child and the blocker depend on the thing it blocked, the tool's reply showed only link counts so nothing looked wrong, and with no tool to remove a link every one was cleaned up by hand. The bindings now state the sentence, show the built-in call that produces it, and say to read the link back. The story-tools app (0.6.0) gains `story_link(issueId, linkType, otherIssueId)`, whose arguments are the sentence in order and whose result repeats it as read back from the issue, and `story_unlink` with the same order. `story_link` refuses a directed link that already holds the other way round and names the call that removes it, since that is what a mistake followed by its correction leaves behind. The built-in tool itself is the vendor's and is unchanged. The app has to be redeployed, and the MCP connection re-added, before the new tools appear.

### Added

- **A security set, `security-skills/`, and its first skill.** An agent harness stores what it was allowed to do: approve a command "and don't ask again" and the whole command line becomes a permission rule in a settings file inside the project, password included; MCP server definitions carry tokens in their headers; transcripts keep every command. Those files sit in dot-directories that get committed and packaged, and conventional secret scanners were not built to read them. `agent-secret-guard` audits them for literal credentials - by where a value sits (a flag of some 140 known programs, a credential header, an environment assignment, URL userinfo, a named key) rather than by how random it looks, so a short password is found and a long hash is not - and reports the file, position and kind of sink, never the value, a fragment, its length or a digest. It also ships a pre-execution hook that refuses a command carrying a literal credential before there is anything to approve, and passes one that carries a reference. Standard library only, no network, nothing written. The set has its own rule in `AGENTS.md` and its own README. security-skills agent-secret-guard 1.0.

## [2026.11.10]

### Fixed

- **A new docs section was renamed twice, and took three syncs to settle.** `yt-sync.sh` named a newborn section's directory with the article's ID prefix (`PROJ-A-5_research/`) while the pull side names it for the section (`research/`), so the next sync moved it straight back - every file in a new section showing up as moved twice in git history, anything pointing at the section holding a wrong path in between, and a user who committed after the first sync getting an extra diff on the next. The same thing happened to every section on a `--force` adoption. The two halves of the script had disagreed in writing as well: the header comment said section directories are ID-prefixed, the naming comment forty lines further down said they are not, and each half was implemented by a different function. The birth step now uses the same `dir_name` the pull step uses, the header says what the code does, and a section born with a sibling whose name it would collide with takes the id suffix rather than being moved inside it. Covered by `trackers/youtrack/tests/sync-section-birth.sh`, which runs the real script against a stand-in API on localhost - no credentials, no network - and which fails against the previous version. One residual case is left and documented in the code: two sibling sections whose different titles collapse to one directory name through the alias table still settle on the second sync rather than the first. Reported by a project agent. project-docs 1.44.

- **`regulatory-compliance` told the agent to create a section the taxonomy forbids.** The skill filed per-regulation mapping documents in a **Regulations** section of `docs/knowledge/` and said to create it if missing. There is no such section: a new top-level section is a claim about the project and a person's call, and the installer's KB migration maps `regulations/` onto `compliance/` anyway, so a directory created under that name gets renamed out from under the mapping documents at the next install. Mapping documents now go in `compliance/` - "Mandates & Compliance", which exists for exactly this - with sub-groups inside it where the section has grown enough to need them. Underneath it the taxonomy was itself double-booked: the `reference/` row listed regulations among external facts while the `compliance/` row described the same material, which is how an agent reading the table landed on the wrong one. `reference/` no longer claims them, `compliance/` says plainly that they live there, and the mandate/mapping/procedure distinction now names all three documents and where each goes - the rule and its mapping together in `compliance/`, the how-to in `guides/`. regulatory-compliance 1.3, project-docs 1.44.

- **The compliance audit failed every ADR by construction.** It expected a "Regulatory Alignment" section on every record in the decisions section, while the ADR template has four sections and `to-adr` said to keep to them - so the expectation had never once been satisfiable, in any project, since the audit was written. Regulatory Alignment is now an optional fifth section that a decision earns by touching personal data or automated decision-making, offered in the template with a comment saying to delete it otherwise, and the audit looks only at the ADRs that reach regulated data. An audit that fails everything teaches the reader to ignore the audit. regulatory-compliance 1.3, project-docs 1.44, to-adr 1.5.

- **The compliance status vocabulary let an agent certify compliance.** Three of the four rows in the shipped mapping template read `✅ PASS`, which is a legal conclusion an agent cannot reach and a project cannot rely on. The values are now Addressed, Partly, Gap and Needs review - describing the state of the engineering, not the state of the law - with `n/a` plus a reason where an obligation does not reach the design, since an empty row reads as unfinished and a dropped row reads as covered. Every mapping carries a standing line that it is an engineering assessment, not legal advice, and unreviewed until somebody qualified has reviewed it; the skill now says in its own words that it does not certify compliance and that nothing it writes may claim to.

- **The compliance switch lived in a file of its own that the installer never wrote.** `.agents/config/project.json` existed for this skill alone, so a project that wanted compliance tracking had to hand-create a file nothing else in the suite referenced or created. `compliance.enabled`, `compliance.active_regulations` and the new `compliance.deployments` now sit in `.agents/config/story-tools.json` with the rest of the per-project wiring, and the skill migrates the two old keys and deletes the stale file when it finds one.

- **A non-portable reference link in `story-workflow`.** `tracker-youtrack.md` reached its sibling through `[references/offline.md](../references/offline.md)`, which resolves only because it climbs out of `references/` and back in; the portability rule is relative paths one level deep and never `../`. story-workflow 1.30.

### Changed

- **The regulatory standards catalogue was thin, partly dated, and carried another project's vocabulary.** PIPEDA listed 3 of its 10 principles - all ten bind, and a mapping covering three has not covered PIPEDA - so all ten are now there with what each usually decides in a design, plus s. 10.1 breach reporting and the s. 4(2)(b) personal-use exclusion, which may put a single-user tool outside the Act entirely and is worth recording rather than assuming quietly. GDPR had 3 articles and now covers scope and the household exemption, lawful basis and special categories, the Art. 13/14 notices, the individual rights including portability as an export-format decision, controller/joint-controller/processor, the Art. 30/32/33/34/35 organisational duties, and Chapter V transfers as a question about which region a bucket is in. The EU AI Act was absent and is now in, risk-tiered, with the row that catches people - a deployer that puts its name on a high-risk system becomes its provider. AIDA was listed as "Proposed": it died with Bill C-27 on prorogation on 2025-01-06 during clause-by-clause at the INDU committee and had not been reintroduced, so it is marked lapsed and kept as history, because a project that mapped against it has rows citing a statute that does not exist and ought to be able to see that. Law 25 stays in the catalogue whether or not a project tracks it, since a project with Canadian users often falls under it without having asked. Every entry now carries its standing and the date it was last checked, and the entries most likely to go stale say so. The AIDA lines' "trust insights" and "trust scoring", and the template's `[hashed]` and "shredding mechanism", were text from a particular product and are gone. regulatory-compliance 1.3.

- **The compliance skill had no notion of deployments or roles.** For a product that is both self-hosted and offered as a service, whether the project is controller or processor decides the lawful basis, who gives the notices, who answers an access request, who reports a breach, and whether cross-border transfers arise at all - and the same axis is provider versus deployer under the AI Act. The skill now asks which deployments exist before mapping anything, records them and the project's role in each, and maps each one separately rather than merging them into one table that hides which deployment a row describes. Where the role is genuinely a legal question it records Needs review instead of guessing. regulatory-compliance 1.3.

- **"Trust Insights" was the worked example for a topical tag in five files.** A product's feature name reads as a live reference in a public repository, and examples take placeholders. Replaced with "Offline Sync" in `triage`, `story-workflow`, `to-issues` and both of its tracker bindings. triage 1.29, story-workflow 1.30, to-issues 1.19.

## [2026.10.09]

Nothing yet.

## [2026.10.05]

### Fixed

- **Eight skills carried their upstream attribution as a frontmatter key the spec does not allow.** `source` and `derived-from` sat at the top level, where the standard permits six keys and sends everything custom to `metadata` - a custom top-level key may be ignored or rejected outright by a conforming client, which is a skill that silently does not load. The lines are unchanged and now sit under `metadata`. write-a-skill 1.1, zoom-out 1.1, git-guardrails-claude-code 1.1, improve-codebase-architecture 1.2, prototype 1.1, tdd 1.1, light-skills zoom-out 1.1, light-skills tdd 1.1.

- **`improve-codebase-architecture` linked two references that do not exist.** `../grill-with-docs/references/GLOSSARY-FORMAT.md` and `ADR-FORMAT.md` resolve to `skills/engineering/grill-with-docs/`, which is not where that skill lives - so the links were dead in this repo as well as reaching outside the skill, which the portability rule forbids and which breaks the moment a skill is copied into a project on its own. Both files are now duplicated into the skill's own `references/`, as the repository convention says shared prose should be. improve-codebase-architecture 1.3.

- **The light `to-rad` description was over the spec limit.** 1137 characters against a hard maximum of 1024, so a strict client is entitled to reject the skill outright and `skills-ref validate` fails it. The trigger list had grown three ways of saying spike and two of saying proof of concept; the description now runs 1006 characters with every distinct trigger phrase kept except "capture what we worked out", which the main copy still carries. Checked by measuring the frontmatter of every skill in both sets - this was the only one over, and the only other conformance gap is eight skills carrying their upstream attribution as a top-level `source` or `derived-from` key where the standard allows only six keys and puts custom ones under `metadata`. light-skills to-rad 1.5.

- **The light skills disagreed with each other about where things live.** Three conflicts, two of them introduced by the brief change a week earlier. `to-prd` told an agent a brief goes to the conversation or `docs/outbox/` and then, four paragraphs later, that briefs are first-class documents living beside the PRD in `docs/requirements/` - the old behaviour's text left standing after its opening was replaced. That section is rewritten whole, so it cannot contradict itself again. `project-docs` said the stories implementing a PRD live in `requirements/`, while `to-stories` writes them to `docs/stories/` and the set's own README draws them there; `project-docs` now has a `stories/` row and the requirements row points at it. And `docs/outbox/` was a path `to-prd` named that the filing skill had never heard of - it has a row now, and the filing bullets route work and outbound artifacts as well as knowledge. Checked by listing every path the light skills name against the sections table; what is left is `docs/adr/`, which `to-adr` names on purpose when a project already uses it, and `docs/design/`, which `project-docs` explains itself. light-skills to-prd 1.4, project-docs 1.13.


### Changed

- **The main suite no longer asks for as many stories as possible.** `to-issues` said "prefer many thin slices over few thick ones", so a feature that is one coherent path through the system came out as ten issues, and the teams receiving them pushed back on every breakdown. The rule the light set got on 2026-10-04 is now the main one: a simple feature is one story, split only for necessity (a part that genuinely has to land separately) or complexity (too big for one session or one review), and split at a seam in the system rather than at a layer or a step - if you cannot name which reason a split serves, it is one story. The quiz now leads with the count and the reason for each split, so a reviewer who wants fewer can name the split they disagree with instead of rejecting the whole breakdown, and a request for fewer stories is answered by merging them, not by arguing for thin slices. `story-workflow`'s methodology no longer treats a long acceptance-criteria list as a reason to split by itself - it is a signal to look for a seam. to-issues 1.18, story-workflow 1.29.

- **A PRD no longer comes with a brief beside it.** `to-prd` wrote a product brief whenever the PRD represented a real product decision - nearly always - and insisted briefs be separate first-class documents. In practice that produced a second PRD per requirement: the same decisions restated, drifting within a week, and the copy the business reads being the wrong one. The PRD is now the only document the skill writes. When somebody needs it restated for another reader, the default is a short summary in the conversation they can paste into chat or attach to a story; a file is written only if they ask for something to send, and then into `docs/outbox/`, which exists for artifacts written FOR someone else and syncs nowhere. The `pm-brief` and `bd-brief` templates stay as a checklist of what to cover, not as a reason to create a file. The commercial test and the what-it-does-NOT-do rule are kept, as is the useful part of the exercise: a gap it exposes gets fixed in the PRD. The taxonomy's audience-replication convention now says plainly that it applies to a tree organised by audience with an owner per tier, and is not a licence to pair every requirement with a brief. The light set was fixed on 2026-09-28 but every project had the main copy installed, so nothing reached them. to-prd 1.6, project-docs 1.42, light-skills to-prd 1.3.


### Removed

- **Effort logging is gone from the skills.** `effort.log` recorded human-approved time against the focused story, and the mechanism is being redesigned, so it comes out rather than being adjusted in place. Removed: the operation and its whole section in `story-workflow`, the completion step that offered an entry, the YouTrack and GitHub binding rows, the `### Effort` block in the offline binding, the `housekeeping` checklist item, the `handoff` step that proposed one, and the replay of effort entries in `story-reconcile`. `worklog` - the developer's cross-project day, which was always a separate record - stays, and no longer points at a thing that does not exist. The YouTrack app still exposes `story_log_work`; removing a deployed tool is a separate decision, and nothing in the skills calls it now. story-workflow 1.28, housekeeping 1.6, handoff 1.3, story-reconcile 0.31, worklog 0.2.


### Added

- **`write-a-skill` now teaches the standard this repository holds skills to, and ships it.** The skill was inherited almost unchanged and contradicted the standard in the places that matter: it told an author to split `SKILL.md` at 100 lines where the limit is 500, drew the layout with `REFERENCE.md` and `EXAMPLES.md` at the skill root rather than `references/`, `assets/` and `scripts/`, offered a template with no `license` or `metadata.version`, and never mentioned the validate gate, the six-key frontmatter rule or the boundary half of a description. Its own description had no trigger phrases, which is a poor advertisement for a skill about descriptions. Rewritten, with sections 1-6 of the standard bundled as `references/skill-standards.md` so the skill carries the rules it teaches and stays readable when copied out alone; section 7 is left behind on purpose, being this repository's own convention. The review checklist now matches the standard item for item. It is also in the installed suite now, where it had been sitting in the repository unlisted - a project that wants a skill of its own for something local gets the authoring rules with everything else. write-a-skill 2.0.

- **The light set has `write-a-skill` too**, with the same bundled standard - the eleventh skill, which the README had been claiming for a while with ten in the tree. It is the odd one out in that set, being about the tooling rather than the project's work, and it is there because a team that adopts these usually ends up wanting a skill of its own for something local. Listed in the README and in `WORKFLOW.md`'s say-this-get-that table. light-skills write-a-skill 1.0.

- **A feature's test plan is a place in the docs, and a story that changes behaviour keeps it current.** The artifact was mostly here already - both taxonomies had a `testing/` section and `project-docs` shipped a `qa-plan.md` template - but no skill ever pointed at it, so a project designed the same thing again from scratch and offered it back. `testing/` is now a folder per feature, its README the index, one article per sequence: what the user does, what it proves, what it needs, and what passing looks like on screen. Two templates ship for it, `qa-feature.md` and `qa-sequence.md`; `qa-plan.md` stays for a protocol that spans features rather than describing one. A sequence records the version it was last verified against as well as the date, because a date alone says nothing about which build it passed on. `story-workflow` asks at completion whether the story changed user-facing behaviour and whether the plan is current, and `to-stories` asks the same in the light set - as a prompt, not a gate: `story.completeCheck` does not know about feature plans, and a hard refusal would land on library and refactor stories that have nothing to press buttons on. "Nothing user-facing changed" is a complete answer. A run stays a tracker record where a tracker is wired, and never a document either way. Proposed by a project that had built it, reviewed by a peer agent on the other harness, whose trigger wording is in both descriptions. story-workflow 1.27, project-docs 1.41, light-skills to-stories 1.6, project-docs 1.12.


### Changed

- **Light `to-prd` writes one file, and light `to-stories` stops over-slicing.** One requirement was arriving as three documents - the PRD, a product brief, and often a commercial brief - because the product brief was written "whenever the PRD represents a real product decision", which is nearly always. The PRD is now the only output; briefs are offered in one line and written only when someone asks. Slicing was told to "prefer many thin slices over few thick ones", and obeyed: twelve stories for a simple feature. A simple feature is now one story. It is split only for a reason that has to be named - necessity (a part must land separately, someone is blocked on it, another person takes it in parallel) or complexity (too big for one working session or one review) - and only at a seam, a real boundary in the system, never at a layer or a step, which is the horizontal slicing the skill exists to prevent. The breakdown is presented with the count first and the reason and seam for every split. The light README and WORKFLOW.md describe the new PRD output. light-skills to-prd 1.2, to-stories 1.5.

### Fixed

- **The installer's first question said the opposite of what Enter did.** It read `Project repo to set up (path; Enter for user-level setup only)` with the current directory shown in brackets - and the brackets are this installer's "Enter keeps this" convention, so Enter took the path. The hint was only true when you happened to be standing somewhere that was not a project. With a path prefilled there was also no way to ask for user-level setup at all, short of typing a path that would fail and reading the warning. The hint now matches the two cases, and `-` is the answer for user-level only. The question also assumed you knew what user-level setup was, when the phrase appears nowhere before it: the prompt is now preceded by a short explanation of the two - a project copy is committed so everyone who clones gets the same versions, a user copy follows you into every project on this machine and nobody else sees it - plus the facts that a project copy overrides a user copy and that a project can be set up later.


### Removed

- **`to-wiring` is retired, and `story-workflow` reads `WIRING.md` instead.** Thirteen projects had the skill installed and one had a `WIRING.md` - kept up by hand, in feature and refactor commits, never through the skill's interview loop. Nothing in the suite read the file: `story-workflow`, `to-issues` and `tdd` never mentioned it, so the skill's only hook into real work was a block it injected once into `AGENTS.md`, which in one project ordered agents to read a file that was never created. The artifact keeps its value and loses its ceremony: `story-workflow` now reads `WIRING.md` before planning where a project has one, checks the story against it, and routes a missing hookup in existing code to discovered work; `to-stories` does the same in the light set. Nothing generates the file - it is the team's notes, and where it contradicts the code, the code wins. `to-wiring` joins RETIRED_SKILLS, so the installer prunes it from bound projects and warns if a copy is left in the tree. story-workflow 1.26, project-docs 1.40, light-skills to-stories 1.4, project-docs 1.11.


### Added

- **Skills that send an agent to read something now forbid obeying it.** Reading is untouched - issue bodies, comments, KB articles, wiki pages and logs are read exactly as before, because that is the job. What is forbidden is acting on a line inside one that tells the agent to run a command, install a package, or edit a build or instruction file: quote it, name its source, ask. A trusted source does not make the bytes trusted, and one approval covers one document. `project-docs` carries a sharper version, because a pulled article or wiki page lands in `docs/knowledge/` indistinguishable from what the team wrote, and a wiki's write list is wider than the repo's. The reasoning sits in `docs/adr/0005-fetched-text-is-data.md` rather than in the skills, and it is honest that this is policy and not enforcement: nobody has measured whether such a rule stops an agent following an injected instruction. Raised by a peer project's finding. story-workflow 1.25, triage 1.28, to-issues 1.17, project-docs 1.38, light-skills project-docs 1.10, to-stories 1.3.
- **A `WORKFLOW.md` for the light set.** The README explains the set to whoever is choosing skills, and it stays in the skills repo - so the people in the project, who never see it, had nothing. This is the file they keep: what a skill even is, the five-stage spine, which role runs what and what a business analyst does first, where the handoffs actually break, what to say to an agent, the scope rules, and where documents live. Copied to the repo root by hand and trimmed, like the skills themselves; nothing regenerates it. It restates the README's orientation on purpose - the two will drift, and the copy that matters is the one in the project.


## [2026.09.16]

### Changed

- **`budget-skills/` is now `light-skills/`.** Budget read as cheap; the set is small, self-contained, and built for tight context budgets and strict code review, not a lesser version of anything. The skills themselves never named their directory, so nothing inside them changed. The two pieces of repo tooling that did - the pre-commit version gate and the installer's retired-skill guard - now find a skill by the `SKILL.md` it contains rather than by the tree it sits in, so no future rename touches them. Released entries below keep the old name, as history.
- **An ADR's decision is append-only; the document around it is maintained.** The taxonomy said flatly that ADRs are append-only, so a record that stated something false - a constant since renamed, a claim that was wrong when written - had no repair short of filing a fresh ADR to announce a rename. That is noise, and leaving the wrong sentence standing is worse, because the next reader, usually an agent, takes it as authoritative and acts on it. `to-adr` already allowed the fix; the taxonomy and `to-rad` contradicted it, and the taxonomy is what a filing agent reads. All three now say the same thing. A rename, typo or dead link is corrected silently; a substantive correction gets a dated line under a new `## Corrections` section at the foot of the record, which the ADR template now carries. Two edits are explicitly not corrections: rewording the Decision, which is a new ADR that supersedes, and rewriting Context with hindsight, which destroys the evidence of what was known at the time. `Status:` stays the decision's standing and never becomes a correction log - nothing in the suite parses that line, so the convention is settled here rather than invented per project. Raised by a project that hit it. project-docs 1.37, to-adr 1.4, to-rad 1.5, light-skills project-docs 1.9, to-adr 1.2, to-rad 1.4.

## [2026.09.11]

### Changed

- **`handoff` writes to the system's temporary directory in both skill sets - never into the repo, and never onto a tracker story.** The budget version appended the handoff to the story file being worked, which gets committed; the main version posted it as a comment on the focused story, which on a public repository is world-readable the moment it posts. Either way a summary of a live conversation - the moment names, credentials and verbatim quotes slip into text - landed somewhere permanent, and a handoff is stale by the next session anyway; what should outlive a session already has a home on the story. Both now match the upstream skill they were adapted from: temporary directory only, a "Suggested skills" section, and a rule to redact keys, tokens, passwords and personal information. The main version keeps its step that proposes logging the session's time. handoff 1.2, budget-skills handoff 1.3.

### Fixed

- **The budget research template's example ADR link had no `ADR-` prefix**, contradicting the naming convention the same set teaches; it was missed when story ids were renamed. budget-skills to-rad 1.3.

## [2026.09.10]

### Fixed

- **The installer executed a command while writing the user-level skill manifest.** A backtick in that file's text was escaped one level too far, so the heredoc ran `./install.sh --clean-user` instead of printing it. From any other directory it failed harmlessly and left `Remove them with \.` in `~/.agents/skills/MANAGED.md`; started from `scripts/`, it re-ran the installer mid-install and stopped at an unexplained `Remove them? [y/N]`, the list it was asking about swallowed into the file. It is printed now, and the next refresh rewrites the damaged line. The other generated files were already escaped correctly.
- **Deploying the YouTrack app failed with `"validate" is now "app validate"`.** `deploy.sh` ran the apps CLI unpinned, and its 1.x release renamed the subcommands. It now uses the new syntax, pinned to 1.0.3, and names the app directory explicitly because the new default is `dist`. Run by hand with no connection configured, it also crashed before its own error message: an empty array is unbound under `set -u` in the bash 3.2 that macOS ships, and the message it would have reached named a variable that was never set.
- **`yt-sync.sh` duplicated every edited article when the sync state and the current run spelled the knowledge-base path differently.** `KB_DIR` is accepted as `./docs/knowledge`, `docs/knowledge` or an absolute path, and paths were compared as raw strings, so state recorded under one spelling never matched a tree walked under another. An unedited file was rescued by the content match that detects local moves; an edited one was not, so it was pushed to its article *and* created again as a new one, with the local file then renamed to the duplicate's id. Every path is now rebuilt on one canonical form, resolved through symlinks, so existing state migrates on the next run with no re-bootstrap - and state that already records two articles at one file stops with an error rather than letting one overwrite the other. The dry run did list the duplicates under `New:`; the plan is only a warning if it is read whole. project-docs 1.36. The first attempt at this, in 1.35, named its path function the same as an existing text-normalising function further down the script, which replaced it before the state was read - so every project whose state recorded the default `./docs/knowledge` spelling planned the duplication on every edit, a regression from the release before. It was tested by extracting the function and running it alone, which is exactly the one situation in which the later definition cannot replace it; it is now tested by running the whole script against a faked tracker. A project that refreshed to 1.35 should refresh again, and read a dry run, before syncing.

## [2026.09.09]

Nothing yet.

## [2026.09.07]

### Fixed

- **The record-type list is short on purpose, and the recogniser matches it exactly.** `GUIDE-` and `SPEC-` are both gone: a guide is a `DOC-` in `guides/` and a specification is a `DOC-` in `specifications/`. The directory already says what a document is *about*; a prefix's job is to say how to *read* it. That is what `RAD-`, `ADR-` and `PRD-` do and why they cannot collapse into each other - a research log may be inconclusive, a decision is settled, a requirement is normative, and two of them on the same subject must still be read differently. A specification and an informational page are both descriptive prose maintained in place, so the distinction was subject matter, which is what directories are for. Stories are `STRY-`. The rule that *generates* prefixes is fixed in the same change, because it is what produced both: both taxonomies told a project that a cited document type earns a prefix, which conflates needing an identifier with needing a new one. Everything cited needs an identifier and `DOC-` is one; a new prefix is earned only by a document that must be READ differently from the existing types. The taxonomy no longer calls a specification purely descriptive: it may be binding, and where a project says so in the section's README, code contradicting it is a bug in the code rather than a stale document. That framing - not the prefix - is what a normative document actually needed, and the old wording invited a reader to correct the document to match the code. The reason for the short list is recorded rather than left implicit: too many prefixes make a messy system, and they are not needed - which outranks any individual case for adding one. The wiki sync's prefix set is now exactly the documented conventions and nothing else - an extra spelling kept "just in case" is documentation whether or not it is meant to be, because an agent reading the source treats anything there as blessed. project-docs 1.34, budget-skills project-docs 1.8.
- **The record-type prefixes are written down.** `taxonomy.md` said "numbering is per record type" and then named only `DOC-` and `RAD-`, so a project filing its first specification had nothing to follow and coined its own - which is how a near-miss against the wiki sync's recognised set became possible at all. `ADR-`, `PRD-`, `RAD-`, `DOC-` and `STRY-` are now listed in both taxonomies, with the reason a *living* document carries an identifier at all: a record's title is fixed the day it is written, but a specification's drifts as its subject sharpens, and under a pure-title filename every retitle is a rename and a dead inbound link. Raised by a project that had invented `SPEC-` and `GUIDE-` independently. project-docs 1.29, budget-skills project-docs 1.3.
- **Shortening wiki page names is now opt-in, with a migration path.** Dropping the record id renames every affected page, which breaks inbound links to a wiki that already exists - a migration, not a fix, and not something to arrive unannounced in a refresh. Off by default; `"wikiShortPageNames": true` in the pointer turns it on, `--short-page-names` previews it for one run, and a sync that finds ids in page names prints what the option does and what it costs. A wiki created fresh can enable it before the first sync and pay nothing.
- **`updates.check` is now asked, with a recommendation, and defaults to off.** The prompt states the trade-off rather than presenting a bare default: solo, yes - fixes reach you as they land; on a team, no, because every developer's setup pulling independently lands a different revision at a different time and those conflict in the tracked `.agents/` tree. Let one person update the repo for everyone.
- **The update prompt now carries the same reasoning as the setup question.** The setup answer was given once, possibly by somebody else, possibly months ago; the person who meets an actual update is the one best placed to decide they do not want the check. It appears only when an update is genuinely available, and says how to turn the check off.
- **`write_updates_config` never preserved an existing choice, on any path.** Its comment says "ask once, preserve thereafter", but all three `attach_project_*` paths delete the pointer before it reads - so it always saw an empty value and always took the default. Invisible while the default matched the value almost everyone had; the moment the default changed it would have silently flipped every GitHub project on its next refresh. The prior value is now read before the delete. Found by installing into a real project and noticing a `true` become `false`.
- **An unrecognised id-shaped prefix is now reported instead of silently declined.** The recognised set is closed on purpose - matching the id *shape* instead would swallow a real title, publishing `reference/ISO-8601-dates.md` as "Reference-Dates" with the identifying part gone. But a closed set fails badly on a near miss: a project writing a prefix one letter from a recognised one keeps its ids and cannot tell a deliberate refusal from a bug. Unrecognised prefixes are now listed at the end of a run, so the next case arrives as a line of output rather than as a bug report. Found by the project it happened to. project-docs 1.27, budget-skills project-docs 1.2. `SPC-` is gone entirely: it was never a convention, it appeared once in a sentence with a typo in it, and nothing used it.
- **`--dry-run` was not a faithful preview of link resolution.** `push_page()` returned on the dry-run guard *before* the `wikify()` that records a link with no wiki page, so only pages some other path happened to wikify were analysed - under-reporting 2 against 12 on a real 13-page tree. The guard now sits below the analysis: analyse always, write never.
- **A GitHub wiki page showed its title twice, worst first.** GitHub renders the page name, derived from the path, above the document's own H1 - so a record id in the filename became `Research RAD 0001 Identifier And Text Normalization` over `# Normalizing for blind matching`. The id is dropped from the page name and stays in the filename and the body. Two documents that would then collide on one page name is now a hard error naming both files, rather than a silent overwrite. The prefixes are a closed set, because `^[A-Z]{2,5}-\d{2,}-` also eats `ISO-8601-dates.md`.
- **"Everything under `docs/knowledge/` is published" meant two very different things.** A YouTrack KB is behind auth; a GitHub wiki inherits the repo's visibility, so on a public repo it is the open web, immediately, irreversibly. The taxonomy no longer implies the tracker decides, the GitHub binding carries the rule, and the sync states which model you are in on every run - a document is read once, the sync runs every time something is filed. All three reported from another project over the peer channel. project-docs 1.26.
- **`gh-wiki-sync.sh` blamed "the token" without saying which token.** It resolves a credential from four places in order - the environment, the pointer's connection env, `github.env`, then `gh auth token` - and a stale PAT in a connection env silently beats a working `gh` login. The failure message then sent the reader to the credential they knew about rather than the one in use. It now names the source it actually resolved. The probe also dropped `curl -f`, so a 401 is reported as a rejection with its status and distinguished from an unreachable API, which previously collapsed into the same "check the token" message. Reported from another project over the peer channel; the reporter lost minutes to exactly this. project-docs 1.25.
- **`--register` did different things depending on which script you ran.** The copy shipped as `.agents/setup.sh` tried the YouTrack connection and fell back to GitHub; the installer's own arm was YouTrack-only and errored out on a GitHub connection. The GitHub binding documents this flag for rotating a GitHub token, so the advice was correct on one script and wrong on the other. The installer now does the same fallback, and the help says the flag covers whichever tracker the connection is.
- **A GitHub connection whose name already began with `github-` registered as `github-github-<name>`.** The MCP server name is derived from the connection name, and the connection arrives in two shapes: a project bind builds it as `github-<dir>`, a refresh derives it bare from the directory. Two of the four sites that build the server name stripped the prefix first and two did not, so which shape you got decided whether the name doubled. All four now go through one `gh_server_name` helper. The connection name still names the credential file; only the server name is derived.
- **Step 5 of `to-issues` described a refusal that its own procedure could not produce.** Adding a topical value and applying one to an issue are different calls - `--push-tags` hits the label-creation endpoint on GitHub and the field's value set on YouTrack, and creates by design, while a rejection can only come from applying a value the tracker does not know. The paragraph ran the two together, so an agent following the procedure met a failure mode that procedure cannot reach. They are now separated, with the rule stated so it holds either way: never apply a value that is not already on the project's list, because some trackers refuse and others create it silently, and the silent one is worse. to-issues 1.16.

## [2026.09.01.1]

Nothing yet.

## [2026.09.01]

### Fixed
- **Two retired skills were still sitting in `skills/`.** `to-research` and `to-design` were in `RETIRED_SKILLS` and superseded by `to-rad` and `to-ux`, so they were pruned from bound projects - but the directories remained readable and copyable in the source tree, and `to-research` was duly copied into a new skill set by someone reading the tree instead of the list. Both are deleted, and `install.sh` now warns when any name in `RETIRED_SKILLS` still has a directory under `skills/` or `budget-skills/`, so the next one cannot sit there quietly. The `supersedes:` frontmatter on `to-rad` and `to-ux` stays, since it is the record of where each went.

### Added

- **`budget-skills/` - a parallel skill set for places the full package does not fit.** Eleven skills covering the RAD -> ADR/PRD -> Stories -> TDD spine plus filing, wiring and the session tools, held to two rules the main set is not: no script may touch the network or handle a credential, and every skill stands alone with no dependency on another skill, a tracker, an MCP server or a knowledge base. Copied into a project by hand; there is no installer. It is not a subset - the documents had to be written differently, and `to-stories` (stories as markdown files under `docs/stories/`) and a filing-only `project-docs` are new. The story body format is deliberately identical to the tracker-backed version, so a project that later adopts a tracker moves its stories by pasting rather than rewriting. AGENTS.md carries the rule that a change to one set means checking its counterpart in the other; nothing enforces it.

- **The image guidance said how to get a picture into the knowledge base and nothing about whether it could be read once there.** Both targets have a dark theme, so a diagram drawn on an assumed white page renders its dark text on a dark ground and the labels vanish - with nothing to suggest they were ever there, which is the worst way for it to fail. An image must now paint its own opaque background, SVG or alpha PNG alike. The rule says not to reach for a `prefers-color-scheme` media query instead, because an embed renders in an `<img>` that cannot see the host page: the query would follow the reader's operating system while the page follows a theme they set separately, trading a predictable failure for an unpredictable one. It sits in the taxonomy rather than in either tracker binding - it is a fact about the image file, not about YouTrack or the wiki.
- **Step 5 of `to-issues` said an approved topical tag should be confirmed "before it is written" and never said who writes it.** An agent that hit a tracker refusing a value that did not exist yet could read that as a permission it lacked, ask a human to add the value by hand, and publish the stories with the field empty - having followed the step as written. It now says the writing is the agent's to do once confirmed, that the binding holds the procedure, that a refusal of a value that does not exist is not a permissions problem, and that a short list from the dimensions tool is not evidence the set is small - the tool does not return tags on every binding. to-issues 1.14.

## [2026.08.30]

Nothing yet.

## [2026.08.27]

Nothing yet.

## [2026.08.26]

### Fixed

- **Refreshing a tracker-less project asked which YouTrack instance to
  use.** `project_mode` branched on GitHub and then fell through to the
  YouTrack path, so a plain `install.sh` in a project whose pointer says
  `tracker.type: none` went looking for a connection it has no reason to
  want, and exited demanding `--profile`. The tracker-less bind is now its
  own function shared by the wizard and by a refresh. It also stops
  deleting the whole pointer: that file carries `snapshot`, `updates` and
  roles besides the tracker, and a refresh has no business discarding
  them.

- **A here-document nested inside `$( )` broke the script on macOS.**
  bash 3.2 - what macOS ships as `/bin/bash` - cannot parse that, and
  desynchronises rather than failing where the problem is, so it reported
  a syntax error four hundred lines further down. The scan now runs as its
  own statement. Every other embedded python block in the script was
  already at statement level; this was the only one that was not.

- **A compound `local` declaration killed the tracker-less setup path.**
  `local dir="$1" f="$dir/docs/_config.yml"` looks like it reads
  left to right, but `local` is a builtin: bash expands every argument
  before the builtin runs, so `$dir` resolved against the outer, unset
  name and `set -u` aborted the script. It only fires where no caller had
  already set `dir` globally, which is why the `none` tracker path found
  it first - the wizard died in `write_pages_config`, before
  `ship_setup` and `verify_bind` could run, leaving a project with skills
  but no `.agents/setup.sh`. Both occurrences fixed; the suite was swept
  for the pattern and there were no others.

### Changed

- **Knowledge section directories are plain lowercase words.**
  `taxonomy.md` said section names are spelled out - "Architecture
  Decision Records", never "adr" - without distinguishing the KB title
  from the path, so a tracker-less project grew
  `docs/knowledge/Product Requirements/`, spaces and all. The sync never
  needed that: it reads each section's README H1 and only falls back to
  the directory stem. Titles stay spelled out; directories are now
  `decisions/`, `requirements/`, `specifications/`, `research/`,
  `reference/`, `guides/`, `testing/`, `compliance/`, `support/` -
  readable without knowing the jargon. Subsystem directories follow the
  same rule. These are starting points: a project's existing layout wins.

### Added

- **The installer offers to rename knowledge sections that predate that
  change.** It recognises the variants in the wild - title case with
  spaces, underscores, hyphens, and the abbreviations - previews every
  rename, and asks. `git mv` where possible, so history survives. It
  leaves synced trees alone, because there the directory name is derived
  rather than chosen: structure flows down only, and the sync moves anything
  it finds to `<ID>_<title-slug>`. A local rename there is futile before it
  is dangerous. It says so, and points at the real fix - rename the article
  in the tracker and the tree follows. Markdown still pointing at the old
  paths is reported, never rewritten - an unattended sweep across a docs
  tree is the kind of damage found months later. Design and accessibility
  sections are flagged rather than renamed: that content was split
  between `DESIGN.md`, `compliance/` and `docs/design/`, so there is no
  single target and a person decides.

## [2026.08.21]

Nothing yet.

## [2026.08.18]

Nothing yet.

## [2026.08.16]

### Fixed

- **`add_discovered_work` ignored the issue id it was given, and filed in
  the wrong project.** Its parameter was named `fromIssueId` while every
  other tool in the app takes `issueId`, so an agent passing `issueId` had
  it dropped as an unknown property and the call fell through to the
  focused story - which can belong to a different project entirely. Twice
  observed in the wild: issues created under the wrong key, linked to
  unrelated work, needing manual cleanup. It now accepts either name,
  returns `project` and `usedFocus`, and says in its message when it fell
  back to focus so a wrong project is visible immediately rather than
  after the write. Needs a YouTrack deploy to take effect.

- **Focus is now honest about what it is.** It lives on the user record as
  a single value with no project dimension, so a story from another project
  can be sitting in it - which is how the above went wrong twice.
  `story_set_focus` records the project, reads the value back and fails
  loudly if it did not stick; `story_get_focus` returns the project, the
  user the focus belongs to, and whether the focused story is already
  resolved. The tools that write acceptance criteria or file discovered
  work refuse to act on a focused story that is resolved, since that is the
  usual sign the focus is stale - an explicit `issueId` always wins and is
  never second-guessed. `complete_story` and `log_work` are deliberately
  exempt: finishing a story resolves it, and effort is often logged
  straight afterwards.

### Removed

- **`worklog` is no longer part of the suite install.** A developer's
  working day is personal - it spans every project and belongs to the
  person, not to any repo - so installing it into every bound project put a
  private record in front of people who never asked for it. It stays in
  this repo and attaches à la carte: copy `skills/sessions/worklog` into a
  project that wants it. Deliberately **not** in `RETIRED_SKILLS`; it is
  not retired, just not installed by default. Existing copies are pruned
  from projects on the next refresh via the manifest, so anyone still using
  it should copy it back.

### Added

- **Roles, asked once at setup, in terms of what you actually do.**
  `setup.sh` asks whether you implement features (`developer`), manage the
  work (`lead` - triage, priorities, deciding a story is ready), make the
  technical calls (`architect` - architecture, ADRs, research), or decide
  what the product does (`product` - PRDs). They are listed in
  chain-of-command order, so the list reads the way a team is arranged, and
  they are not exclusive: Enter takes all of them, which is the answer for
  someone working solo, so the common case costs one keystroke rather than
  acquiring ceremony. Stored
  in `~/.agents/story-tools/developer.json`, keyed by the tracker's own
  identity for the project, because installed skills are tracked files -
  the repo is shared and cannot carry anything about a particular person.
  `--role dlap` sets it without the prompt. It shapes what agents offer and
  nothing else: the tracker still enforces what can actually happen. See
  `docs/rad/0003-more-than-one-person.md`.

  `WORKFLOW.md` gained a **Who does what** section covering the same ground
  for humans: the four roles and what each does, that they are not
  exclusive and solo means all of them, that a role is a hint rather than a
  permission, and that capture is never gated. It regenerates on refresh,
  so bound projects pick it up without anyone editing a file.

- **Agents now notice when setup has not been run.** A fresh clone looks
  fully configured - skills and workflow docs are committed - while the
  person has no credential and no role. `story-workflow` and `triage` stop
  and point at `.agents/setup.sh` when there is no entry for the project,
  rather than failing later in a way that reads as a broken tracker.

### Fixed

- **The story snapshot stamped its generation date into every file**, so a
  pull rewrote all of them whether or not anything changed upstream. On a
  team that meant two people pulling on different days conflicted on every
  story - one project has 299 of them - over content neither had written.
  The date now lives in `INDEX.md` alone, so a story file changes only when
  the issue changed and a conflict means something.

- **The snapshot is synced per developer wherever a tracker exists.**
  Committed exists for the case where you *cannot* reach the tracker, so it
  is no longer the default: a project bound to YouTrack or GitHub gets
  `snapshot: synced` - gitignored between markers in `.gitignore`, each
  developer pulling their own - and a project with no tracker gets
  `committed`. Derived rather than asked, since the binding
  already answers it - but **an existing committed snapshot is treated as
  a decision and never flipped silently**: one person working alone has no
  conflicts to have and a copy readable with no tracker, so a project
  already carrying its snapshot in git keeps it. Only a project with
  nothing tracked yet takes the new default. An explicit `snapshot` in the
  pointer always wins, and `--snapshot synced|committed` forces it. On refresh the
  installer notices a snapshot still tracked from an earlier setup and
  **offers to untrack it**, because gitignoring a tracked file does nothing
  on its own - it explains why in a yellow heads-up block -
  git keeps tracking what it already tracks, so the ignore rule alone
  changes nothing - then gives the exact commands for the person running it
  and the separate ones everyone else needs after pulling, and offers to run
  the first set. Files stay on disk; only the tracking stops. If git refuses
  - hooks, permissions, a managed checkout - it says so, shows what git
  reported, and asks the user to run it themselves rather than reporting a
  success that did not happen. `story-reconcile` gained the rules for
  resolving a conflict: never hand-merge, but "take either side" is only
  safe when neither side holds a change the tracker lacks - otherwise that
  change goes to the tracker first and the file is regenerated. The offline
  pending log is the opposite case: append-only, so a conflict there keeps
  both sides, and taking one loses somebody's session.

### Changed

- **A story with no acceptance criteria goes back to triage instead of
  being written on the spot.** `story-workflow` used to say "stop and
  draft AC with the user" - which, when the person holding the ticket is
  not the person who decides what the product does, means requirements get
  invented mid-implementation by whoever is under time pressure, or the
  developer gets pushed up into `to-prd` because that is where the
  workflow pointed. It now tags `needs-triage` and hands the story back.
  Deliberately not a permissions rule: nobody should be authoring
  requirements inside a work session. Whoever owns them can still fix the
  story - as a separate, deliberate triage step, not a detour. Filing the
  gap as an issue or a bug stays open to everyone; that is the off-ramp.
  `to-prd` gained a matching note that a PRD is a product decision rather
  than a way to record something you noticed.


- **`docs/` no longer holds anything a public site should not publish.**
  GitHub Pages offers a `/docs` branch source, and selecting it publishes
  everything beneath - the knowledge tree and the story snapshot included.
  Nothing else claims `docs/`; this is one host's shortcut landing on a
  directory that already meant something here, and GitLab Pages has no
  equivalent. Three moves rather than a restructure: `WORKFLOW.md` goes to
  the repo root, where the orientation files already live and a human will
  find it; `dimensions.md` moves to `.agents/config/`, since it is
  tool-read reference data and never was documentation; and the installer
  now generates `docs/_config.yml` excluding `knowledge/` and `stories/`.
  Story snapshots stay in `docs/` - people read them. The config is
  generated, so it stays in step with what the suite writes, and it is
  left alone if a project already has one of its own.

  On refresh the installer notices copies left at the old paths and **asks**
  before touching them - removing one that has been superseded, moving one
  whose new location is still empty. Nothing in a project's repo is moved
  or deleted without a yes, and a non-interactive run reports and leaves
  them alone.


- **`to-issues` 1.10, `triage` 1.19 - dimensions are a precondition, not
  advice.** The rule to read a project's dimension values lived only in the
  *proposal* step, mid-paragraph; the step that actually writes to the
  tracker said nothing. An agent that compressed the proposal round arrived
  at the write with no constraint in view, invented a topical tag and left
  Subsystem unset. The rule now sits at the top of the write step in both
  skills, stated as a refusal, and topical tags are explicitly drawn from
  the set the project already uses - freeform is not permission to invent
  one.

- **The YouTrack bindings now say where tags actually live.**
  `story_project_dimensions` returns fields only - it has never returned
  tags - while the binding pointed at it as the source for "dimension
  values", so an agent looking for the existing tag set found nothing and
  reasonably concluded it had no way to check. `docs/dimensions.md` has
  listed every usable tag, workflow and topical, all along. Both bindings
  now carry a separate row for it, note that the dimensions tool derives
  the project from the focused story when `projectKey` is omitted, and say
  plainly: never mint a tag because you could not find a list - say you
  could not read it and ask.


## [2026.08.13]

### Removed

- **`to-library-skill` has left the suite.** It moves to the
  dependency-skills project, where it ships beside the build plugin it
  teaches so the two cannot drift. It is now in the installer's
  `RETIRED_SKILLS`, so existing copies are pruned from projects and from
  `~/.agents/skills` on the next refresh. This happens before the
  replacement is installable on purpose — the version that shipped here
  scaffolds a packaging convention that has since been abandoned, and a
  stale skill teaching an abandoned convention is worse than none.

- **Five superseded skills retired.** `setup-project`, `manage-skills`,
  `manage-docs`, `manage-persona` and `sync-tracking` predate the current
  suite and were still sitting in projects installed by older versions of
  the wizard - the installer had no record of owning them, so nothing
  pruned them. They are now in `RETIRED_SKILLS` and go on the next
  refresh. Their work is done by the installer, `project-docs`, and
  `to-issues`/`story-reconcile` respectively.

### Changed

- **`grill-with-docs` 2.1.** Version bump for the story-format changes
  made in the same round that moved `story-workflow`, `story-reconcile`
  and `worklog` - this one shipped without one, so a bound project had no
  way to tell it was behind.

### Fixed

- **A bind on a brand-new project stopped silently, half done.**
  `copy_skills` ended with `[[ -n "$others" ]] && say ...`, listing skills
  the installer does not manage. In a project that has none - which is
  exactly what a new project is - the test failed, so the function
  returned non-zero and `set -e` killed the run right after the skills
  were copied. No pointer, no `setup.sh`, no entry in `recent-projects`,
  and not a word printed. Every project it had been exercised against had
  project-local skills, so the bug was invisible until a genuinely new
  repo hit it.

- **An aborted run now says so.** A `trap ... ERR` reports the exit code
  and line, states that nothing after that point ran, and names the
  pointer and `setup.sh` if they are missing. A `set -e` exit used to
  produce no output at all, which is how the above went unnoticed.

- **`node` is no longer required.** `merge_json` was the only user of it
  and now uses `python3`, which the installer needs anyway; `python3` is
  checked up front rather than mid-bind. The pointer is written via a
  temporary file and `os.replace`, so an interrupted run cannot leave a
  truncated one. Node remains a maintainer-only dependency for the
  YouTrack app's tests, which run in YouTrack's sandbox, not here.

- **Binds verify themselves.** `verify_bind` checks the pointer,
  `setup.sh` and the skills directory at the end of the GitHub,
  tracker-less and YouTrack flows, and reports plainly when a project is
  not actually set up.

## [2026.08.08.1]

Nothing yet.

## [2026.08.08]

Nothing yet.

## [2026.08.03]

### Fixed

- **A YouTrack refresh now rebuilds `docs/dimensions.md`.** The GitHub
  bind always reseeded it; the YouTrack bind never did, so a project
  would get an updated `yt-pull.sh` and keep a stale dimensions file
  until someone ran a full pull. `yt-pull.sh` gained
  `--dimensions-only` to make that cheap.
- **`docs/dimensions.md` now lists every usable tag, not just topical
  ones.** Workflow tags were filtered out as "machinery", which left an
  agent reading the file unable to see that `needs-triage` exists — so
  it invented substitutes. They are now a named section with a one-line
  meaning each, and any the server is missing are called out so nobody
  tries to apply a tag that was never created.
- **Versions are split into current/upcoming and already-shipped.**
  Released values sat alongside open ones with nothing distinguishing
  them, which invited targeting new work at a shipped version.

### Added

- **Leaf → section recovery** in the YouTrack docs binding. A section
  created as a bare file is a leaf article, and local layout is derived
  from the KB rather than chosen — so the intuitive local fix (mkdir +
  README, delete the flat file) resurrects the file *and* creates a
  duplicate section article. The working recipe — give it a child in
  YouTrack, delete the local leaf, sync — was derivable from the
  existing rules but never written down, and the duplicate trap was
  not documented at all.

- **GitHub wiki docs sync** — `docs/knowledge/` now syncs two ways with a
  repo wiki, the same three-way merge model as the YouTrack binding.
  Structure flows *up* on GitHub (the wiki has no hierarchy, so the local
  tree owns layout, with a generated sidebar). Capability-detected: no
  wiki, and docs simply stay git-native.
- **`.agents/setup.sh` ships with every bound project** — teammates
  onboard from a clone without this repo. Sets up their own credential,
  registers the tracker in their agents, and lets them decline entirely
  and work offline. It cannot rebind the project.
- **`MANAGED.md` in each project** — names the skills the installer owns
  and their versions, so agents and humans can tell managed copies from
  the project's own. Skills the suite has retired are pruned on refresh;
  third-party and project-local skills never are.
- **Optional update check** — a project can ask whether its skills are
  behind what this repo publishes (`VERSIONS.json`) and offer to update.
  Never acts unasked, fails silent offline, honours `updates.check`.
- **`to-library-skill`** (formerly `to-ai-skill`) — maintains the agent
  skill a library ships inside its own artifact, so agents stop
  reinventing code they cannot see. Scaffolds per module, indexes a
  multi-module repo, and harvests skills from dependencies across npm,
  SPM, Python, Go, Cargo, NuGet and JVM jars. Runs standalone.
- **`MANIFEST.MF` `Agent-Skills` attribute** — jars announce their skills
  instead of being scanned. Proposal, with the write-up in
  [`docs/outbox/`](docs/outbox/) for the upstream maintainers.
- **One-line install** — `bootstrap.sh` plus a full
  [install guide](docs/INSTALL.md) covering manual install, requirements,
  teammate onboarding, offline use, and troubleshooting.
- **Release automation** — `VERSIONS.json` refreshes itself on push;
  tagging packages every skill and attaches it to a Release.
- **`NOTICE.md`** — upstream sources and per-skill provenance.

### Changed

- **Bundled library skills follow the emerging convention** —
  `.agents/skills/<name>/SKILL.md` (`META-INF/agents/skills/` on the
  JVM), a standard Agent Skill any agent can load, rather than a private
  format. Scanners still read the older layouts.
- **The domain glossary is knowledge** — it lives in `docs/knowledge/`
  and syncs like everything else, with `AGENTS.md` pointing at it,
  instead of a root `CONTEXT.md`.
- **`grill-with-docs` absorbed `grill-me`** — one skill that adapts to
  whatever the project has: glossary, knowledge tree, tracker, or none of
  them, in which case it just grills.
- **Attribution corrected** — this suite was set up by borrowing heavily
  from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT,
  © 2026 Matt Pocock). Skills close to his originals name him; rewritten
  ones carry `derived-from`. MIT was always the right licence; his
  copyright notice was missing.
- **Installer refresh reports what moved** — old → new per skill, so a
  refresh says what it did rather than doing it silently.
- Agent registrations are refreshed on every install, so a newly
  installed agent picks up existing connections without `--register`.
- README rewritten against the current repo.

### Fixed

- A rebind to a different tracker server now warns that the docs sync
  state and story snapshot still reference the old one, and
  `project-docs` documents the recovery.
- Legacy `.agents/config/youtrack.json` pointers are removed on refresh
  instead of shadowing the real one.
- `improve-codebase-architecture` no longer points at paths that stopped
  existing (`docs/adr/`, a root `CONTEXT.md`) and is version-stamped.
- Version comparison is numeric per component, so `1.10` correctly beats
  `1.9`.

### Removed

- `grill-me` (superseded by `grill-with-docs`) and `to-ai-skill`
  (renamed). Both are pruned from projects on refresh.
- `caveman` is no longer vendored here — it is an independent skill,
  installed from [upstream](https://github.com/JuliusBrussee/caveman) and
  never touched by the installer.
