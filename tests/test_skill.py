"""The SKILL.md acceptance contract: rules, command coverage and cross-document anchors."""
import argparse
import re

from t3compose import cli
from tests.support import OfflineTestCase, ROOT

SKILL = ROOT / "skill/SKILL.md"
FENCE = re.compile(r"^```[^\n]*\n(.*?)^```[ \t]*$", re.M | re.S)
SUITE_COMMAND = ('"$PY" -I -S -c \'import fcntl,subprocess,sys; f=open("/tmp/t3c-suite.lock","a"); '
                 'fcntl.flock(f,fcntl.LOCK_EX); sys.exit(subprocess.call(sys.argv[1:],timeout=1500))\' '
                 '"$PY" -I -S -B -m unittest discover -s tests -t .')

# The lead's steps after a quota refusal, which the skill and the matrix document both state.
REFUSAL_STEPS = (
    "Record the refusal with `t3c quota record`.",
    "Clear the refused dispatch with a stopped-and-preserved `reconciliation`.",
    "Start at the round's previous start commit, or at the latest completed result's commit.",
    "The refused child's commits, if any, stay on its branch. The new brief may name that branch "
    "for read-only reference.",
)

EPOCH_RULE = "Never run `route input` and then `route classify` for the same task and policy:"

# Each rule the skill must state, as a clause of the section that owns it.
CLAUSES = {
    "Invocation": (
        "uv python pin 3.15 --global", 'PY="$(uv python find 3.15)"',
        '`t3c` below abbreviates `"$PY" -I -S <root>/bin/t3c`',
        "Never take evidence on a pre-release interpreter.",
        '`"$PY" -I -S -B -m unittest discover -s tests -t . -v`',
        "print their report with exit 1 or 3",
        "4 manager judgment needed, 5 report to Shawn, 75 busy",
        "Shared core files", "change only when a brief assigns the edit",
    ),
    "Hard rules": (
        "The manager makes no project edits.",
        "Workers commit on their branch only. Workers and Reviewers never push, open, edit or "
        "merge pull requests, never post to GitHub and never run `gh`. Tests never start an agent "
        "harness (`claude`, `codex`, `agy` or `pi`).",
        "Pi's OpenRouter key stays in Pi's own configuration (plan decision 9): the helper never "
        "reads, passes or logs it, and briefs, source, logs and argv never hold it.",
        "squash-merges it (plan decision 19). The manager does not merge, and no lead merges "
        "another Task's pull request.",
        "Never read, print or pass a secret in argv.",
        "A Keychain prompt gets Allow, never Always Allow.",
        "the coordinator's removal, after the merge, of the worktrees and branches that children "
        "made for themselves, only as Dispatch sets out",
    ),
    "Roles": (
        "A Feature lead runs one Task", "It never reports readiness or progress to the manager.",
        "or a stage-3 cell with no target that can serve",
        "It does not report ordinary usage-limit refusals, agy's included: it records them with "
        "`t3c quota record` and takes the cell's next target.",
        "With no lead in a managed repository, the manager owns the Task's coordination",
        "A thread bound to another repository may start one approved Task in its place (see "
        "Start and restart).",
    ),
    "Start and restart": (
        "Confirm which repository the thread's T3 project holds.",
        "In T3's records of 2026-12-25 (design F9), every delegated child ran in its thread's own "
        "project.",
        "A thread that Shawn directs may start a Task that he approved for a managed repository, "
        "even when its own T3 project holds another one.",
        "Shawn overrode that for this case on 2026-12-25 (plan decision 21).",
        "Hard rule 6 still holds: rapid-ship work waits for the pilot.",
        "Every child of such a Task starts in the starting thread's checkout, and its harness "
        "can load that checkout's instruction files and memory index on the child's own "
        "provider, before it reads its brief.",
        "A thread whose checkout holds private files tells Shawn that before it starts the Task.",
        'In such a Task, "the manager" of this skill is the thread that started it, and it tells '
        "Shawn what the lead reports.",
        "The thread does the manager's part for that Task only:",
        "Run steps 2 to 4 above to read, not to write: read every other work, append events only "
        "to this Task's work (the work of the Task you started: its ID is in the "
        "`lead-assignment` reason, and you keep it in your own log), and tell Shawn instead of "
        "reconciling a work that another writer owns.",
        "An open item of such a work does not stop this Task, except when that work, or the "
        "repository's manager thread, holds a file this Task needs: compare the `ownedPaths` in "
        "the `work.json` of every other open work with this Task's owned paths, and read "
        "`git status --porcelain` in the managed repository's root checkout for changes under "
        "them. On an overlap, stop and tell Shawn.",
        'Start the Feature lead with `delegate_task`, `isolation: "shared"` and its launch '
        "message.",
        "The launch message tells the lead that the checkout it starts in belongs to another "
        "repository: it changes nothing there, names the managed repository's root checkout in "
        "every Git command (`git -C`), uses absolute paths, and runs each `t3c` publication "
        "command and the SUITE in one command that starts with `cd` to the final Worker's "
        "worktree, whose HEAD is the final head (`t3c publish pr` has no repository-path "
        "option), because the shell can return to the starting folder after each command.",
        "It also tells the lead that it removes its children's worktrees and branches after its "
        "own merge, as Dispatch sets out.",
        "Without Feature leads in that repository, coordinate the Task yourself.",
        "With a lead, record the `lead-assignment` with the lead's thread, and put Shawn's "
        "approval of the Task in its reason: his words and where he gave them, and the Task's "
        "work ID.",
        "The launch message tells the lead to wait until `t3c work show` returns it, checking "
        "every 30 seconds for 5 minutes; after that the lead stops and reports.",
        "After the merge, check `main` and the machine as the manager does.",
        "The routing config and policy, the interfaces Tasks share and every other Task stay with "
        "the repository's manager thread.",
        "Start nothing new until every item is reconciled.",
        "A thread bound elsewhere reconciles only its own Task's items: see the end of this "
        "section.",
        "`/clear`, sent with `t3_thread_send`, clears a Claude session's conversation and keeps "
        "the thread",
        "A provider switch with `t3_thread_configure` does not clear anything",
        "A repeated `delegate_task` with the same `clientRequestId` returns the existing task and "
        "starts no second child.",
    ),
    "Records from the first dispatch": (
        "Every Task runs in t3c records from its first dispatch.",
        "A work's review base is immutable: a Task that moves onto a newer `main` opens a new "
        "work epoch (`<ID>-main-<short sha>`).",
        "A Task with an assigned Feature lead starts with the manager's `lead-assignment` as its "
        "first event",
        "A Task without a lead (a managed repository before Feature leads are enabled) has no "
        "`lead-assignment`: the records hold no lead until one is assigned, so its first event is "
        "the manager's own. The manager coordinates it, and an independent Reviewer reviews its "
        "final head.",
        "`dispatch-intent` before the call, `dispatch-confirmed` with the `taskId`, then the "
        "genuine `result`.",
        "Never backdate or rewrite an event.",
        "dated history stays as written: add a correction beside it",
    ),
    "Routing": (
        "A standard Task starts at stage 1 and a complex Task at stage 2",
        "Start an escalation epoch, which is one issue or round, in exactly one of two ways.",
        "`t3c route classify --repo REPO --work ID --input TASK.json` alone. It records its own "
        "input and Jev's decision, and returns the `inputRef` and `policyDigest`.",
        EPOCH_RULE + " classify then exits 2 as an unclassified input and appends no second input.",
        "Use the epoch's `inputRef` and `policyDigest` for every later `route select` and "
        "`route escalate`.",
        "capture it once, save the exact tool output to a file with its true UTC capture time, "
        "and reuse that file for the Task",
        "Capture again only after a dispatch error that suggests a provider change",
        "the catalog is at most 24 hours old",
        "Escalations recorded after that input, with the same role and lane, chained stage by "
        "stage from the starting stage, allow a higher `--stage`",
        "Always dispatch the cell's primary. Never estimate or pre-check quota.",
        "Quota failover is horizontal.",
        "gets one retry on the same target after the stated wait, or after one minute when none "
        "is stated",
        "A recorded refusal keeps its provider instance or pool account and model out of use for "
        "30 minutes.",
        "A dry cell never escalates to another stage. At stage 3 the item waits and the lead tells "
        "the manager, who reports to Shawn.",
        "Classify a failed child by its own response, and use the harness's label only when the "
        "child gave none.",
        "GLM (metered, per token) is a last-resort quota fallback only. It is never a primary, a "
        "lead, a pre-pass or a helper, and its thinking is low or high, never max.",
        "Record `billing: per-token` for each use and list every GLM use in the merge line.",
        "about $20 a month",
        "Where GLM is a cell's last fallback, a GLM refusal leaves the cell dry: exit 5, and the "
        "work waits for the earliest remembered refusal to expire.",
        "Pi may never be the manager, and a driver kind other than `claudeAgent`, `codex`, "
        "`antigravity`, `opencode` and `pi` is unavailable.",
        "`opencode` is a subscription kind like `claudeAgent`, `codex` and `antigravity`, not "
        "Pi's metered GLM: it records no `billing`, the GLM limits above do not apply to it, and "
        "it may never be the manager.",
        "skipped when unavailable (record the skip and its reason in the lead's log)",
        "advisory, no fallback, skipped when unavailable",
        "never the review of record",
        "When none is configured or eligible, the command exits 0 with `{skipped: true, reason, "
        "retryAfter, targetsTried}` and writes nothing; go on to the review of record.",
        "`route select --role verifier|text` needs a current input but no decision",
        "it reports `startingStage` for a stage below the start and `reachedStage` for a stage "
        "above the recorded escalation chain",
    ),
    "Dispatch": (
        "Record `dispatch-intent` with `--checkout PATH` (the dispatching checkout: the store "
        "checks that its HEAD equals the provisioned commit and that the start commit exists)",
        "the instance, model and options `route select` returned as its `selection`",
        'call `delegate_task` with `isolation: "worktree"`, `mode: "async"`, that same `target`',
        "`t3c-<work>-<role>-r<round>`",
        "Keep the Task current with `main`: when `main` has gained merges since the review base, "
        "start the next round from the new `main` (a new work epoch) and carry the unmerged "
        "commits over, before taking final evidence.",
        "`PROVIDER` names the harness family (agy, pi, claude, codex or opencode), never an account.",
        "for a Pi child until Pi's instruction-file handling is verified (plan decision 9)",
        "`git diff --check` prints nothing and no `__pycache__` remains",
        "Its exact `Move-rule: three-case-v1` block",
        "to move its own branch to the start commit only when HEAD equals the provisioned commit, "
        "the tree is clean, the start commit exists and the branch is its fresh own branch",
        "never fetching a missing start commit",
        "The digest they print is the intent's `briefDigest`.",
        "Cancel a child that landed wrong within seconds with `task_cancel`.",
        "In a thread bound elsewhere the child makes its own worktree",
        "As T3 ran every delegated child in its thread's own project (design F9), a child of a "
        "thread bound elsewhere makes its own worktree (plan decision 21).",
        "The steps above hold, with these differences.",
        "`R` is the managed repository's root checkout.",
        "For the records, `R` stands in for the dispatching checkout",
        "`git -C R worktree add -b BRANCH PATH START`",
        'The call and the `dispatch-intent` both use `isolation: "shared"`.',
        "`R` and `PATH` are absolute paths, and `START` is a full 40-character commit.",
        "`PATH` is `R-worktrees/<clientRequestId>`, where `R-worktrees` is the path of `R` with "
        "`-worktrees` added, a folder beside `R`.",
        "`BRANCH` is a new name that holds no private identifier.",
        "`START` is the start commit, which for a Reviewer is the review head",
        "When the command fails, the child stops and reports the exact error: it never reuses a "
        "branch or a folder.",
        "The child works only in `PATH`.",
        'The instructions also quote Shawn\'s words of 2026-12-25 ("override. go with git checkout '
        'route") and name plan decision 21',
        "They say that this command is the one exception to the brief's rule that the child never "
        "modifies the owner's checkout.",
        "The child changes nothing in the folder it starts in, and a Git command that names no "
        "folder acts there.",
        "every Git command names `PATH` (`git -C PATH ...`) or runs inside it",
        "the instruction files and memory of the starting folder are not the child's, and that the "
        "child saves no memory note",
        "this command is the only change the child makes to the Git data of `R`: it makes no "
        "other worktree, branch or clone",
        "`READ_FIRST` therefore names the managed repository's `AGENTS.md` in `PATH`",
        "`dispatch-confirmed` records `PATH` as the worktree.",
        "The child makes it only after it starts, so step 5 checks the response alone.",
        "Before each dispatch of such a child, save in a file beside the Task log the output of "
        "`git -C R worktree list --porcelain`, `git -C R for-each-ref --format='%(refname) "
        "%(objectname)' refs/heads` and `git -C R status --porcelain`, and the HEAD and the "
        "status of the thread's own checkout (`git rev-parse HEAD` and `git status --porcelain` "
        "there).",
        "With the result (step 7), check the worktree, its branch and start commit, and take "
        "them all again.",
        "The only difference allowed in `R` is this child's own worktree and branch. Name any "
        "other difference in `R` in the `reconciliation` and go on",
        "T3 and other Tasks also add worktrees and move `main`, and `R` may hold untracked "
        "files.",
        "The thread's own checkout must not differ.",
        "No removal of these worktrees by T3 has been seen: check `git -C R worktree list` before "
        "removing.",
        "After the merge the coordinator (the lead, or the thread that started the Task when it "
        "has no lead) runs",
        "`git -C R worktree remove PATH` and `git -C R branch -D BRANCH` for each child whose "
        "branch head is the pull request's reviewed final head or an ancestor of it "
        "(`git -C R merge-base --is-ancestor BRANCH FINAL_HEAD`)",
        "A squash merge leaves those commits out of `main`, so the test is against the final head, "
        "not `main`.",
        "It never adds `--force` to `worktree remove`: when Git refuses, it keeps that worktree "
        "and names it in its report.",
        "T3 has resumed a child that stopped on a usage limit once the limit reset: it ran the "
        'same child thread again, with the prompt "Continue where you left off."',
        "A refused child that makes its own worktree would then make it, or go on writing in the "
        "one it made, beside the next child.",
        "So cancel it before the next dispatch, as step 2 of the quota-refusal steps (see "
        "Escalation) says.",
        "A quota refusal can come before the child's first command, and then the child made no "
        "worktree and no branch.",
        "After the cancel, and before the next child takes the same `BRANCH`, check that the "
        "refused child's `PATH` and `BRANCH` do not exist, and say so in the `reconciliation` "
        "that clears the refused dispatch.",
        "When the refused child did make them, keep them: the next child takes a new `BRANCH`",
        "and its brief may name the old branch for reading only.",
        "It then removes `R-worktrees` when it is empty.",
        "It keeps every other worktree and branch, for example one whose commits no later round "
        "carried forward, and names it in its report. A Task that ends without a merge keeps all "
        "its worktrees, and the coordinator names them in its report.",
    ),
    "Escalation": (
        "A Worker stops after two failed repairs",
        "returns only an `<ESCALATION_REQUEST>` block",
        "sets the start commit to the WIP commit",
        "the round's first Worker brief, never a continuation brief",
        "The step-by-step form of these rules is `<root>/skill/templates/lead-protocol.md`.",
        "`t3c brief render --template lead-protocol --values VALUES.json --out FILE`",
        "It never passes the failed Worker's transcript.",
        "checks the returned block with `t3c brief check-escalation --result FILE`",
        "(`worker-hard-stop`); a finding still open after two Corrections rounds "
        "(`finding-unresolved`, a Worker); a review deadlock (`review-deadlock`, a Reviewer; a "
        "next-stage reviewer decides); two non-quota failures of a reviewer (`reviewer-failure`, "
        "a Reviewer); a stalled lead (`lead-stalled`, a Feature lead",
        "Quota exhaustion never authorizes escalation.",
        "The manager replaces a stalled lead's thread at the next stage; the new lead resumes from "
        "the Task log and the records, so keep both current.",
        "Record a trigger before selecting the next stage: `t3c route escalate --repo REPO --work "
        "ID --input-ref SEQ --policy-digest DIGEST --role worker|reviewer|feature-lead "
        "--from-stage 1|2 --reason REASON --evidence-file FILE [--wip-commit SHA]`",
        "`--from-stage` must be the stage the epoch has reached; the command derives the next "
        "stage, and there is no stage 4.",
        *REFUSAL_STEPS,
        "Cancel the refused child with `task_cancel`: T3 has resumed children that stopped on a "
        "usage limit once the limit reset (agy and Claude children; design F10), and it has not "
        "resumed a cancelled one.",
        "When T3 refuses to cancel a child that still runs, stop and tell the manager. When its "
        "answer shows that the child no longer runs, go on.",
        "Say in it what T3 answered to the cancel.",
    ),
    "Reviews and the final head": (
        "The review of record never sees the pre-pass findings, and `t3c brief check` refuses a "
        "review-of-record brief that carries a `PP-<n>` ID.",
        "That review's brief has Round `final-review`.",
        "Before it reviews, the lead holds the requirements, design, interfaces, diff, callers, "
        "tests and evidence.",
        "never invent a decision to skip the independent review",
        "A newer task `review` needs another lead check afterward.",
        "A task `review` names the confirmed native Reviewer task; a lead `review` names the "
        "assigned lead's thread, never an invented task ID.",
        "On a core Task the review of record reviews the exact final head, and the lead then "
        "checks its result and records its own review last.",
        "On a non-critical Task the lead's own review stands.",
        "Evidence order for a core Task, at the exact final head: the required checks and a "
        "`criterion-evidence` event for each acceptance criterion; the independent `review` event "
        "(reviewer kind `task`); then the lead's `review` event (kind `lead`) at the same base "
        "and head.",
        'must print `"verified":true` with no gaps before anything is published.',
    ),
    "Required checks": (
        "Every full SUITE run goes through the machine-wide lock, with this command: `"
        + SUITE_COMMAND + "`.",
        "A Worker runs it once before reporting; the lead once on the final head; the manager "
        "once after the merge.",
        "Reviewers and docs-only Workers run no full SUITE.",
        "runs through `t3c heavy run`, one at a time on the whole machine",
        "Keep the completion summary: `label`, `commit`, `log`, `childStatus`, `headUnchanged`, "
        "`treeUnchanged`, `startedAt` and `endedAt`. A pass needs `childStatus` 0 and both "
        "freshness flags true.",
    ),
    "Publication and merge": (
        "`publish push` and `publish pr` grant no merge authority: the merge rests on plan decision "
        "19 and step 4. In another repository, use that repository's own publication commands with "
        "a recorded `op-intent` and `op-result`, then `t3c pr verify`; its own merge rules apply.",
        "a match in the coordinator's own text (the title or body) is fixed by the coordinator. "
        "Read-only `gh` reads are allowed; every write goes through t3c.",
        "A status that is unknown or true-null: keep the artifacts and reconcile before retrying. "
        "A revocation failure: keep and report the status and its warning. An unsafe Git setting: "
        "repair the named setting and never expose its value.",
        "Publication needs stable CPython 3.15 through uv, Git, `gh`, the configured App and its "
        "Keychain item, `/usr/bin/security`, `/usr/bin/openssl` and HTTPS.",
        "Link the returned URL at once with `link_pull_request`.",
        "`t3c publish run --status-file FILE -- gh pr merge N --repo OWNER/NAME --squash "
        "--match-head-commit SHA`",
        "Supply no title, body, author email or admin bypass",
        "Send the manager one line:",
        "Never force a push, weaken a lease, duplicate a pull request, or use personal GitHub "
        "credentials.",
    ),
    "Updates and installation": (
        "Installing writes outside `.local/`, so it waits for Shawn's explicit request.",
    ),
}


def invocations(text):
    """Every `t3c ...` command in fenced blocks and code spans, however a span wraps."""
    found = [" ".join(line.split()) for block in FENCE.findall(text)
             for line in block.splitlines() if line.strip().startswith("t3c ")]
    for span in re.findall(r"`([^`]+)`", FENCE.sub("", text)):
        command = " ".join(span.split())
        if command.startswith("t3c "):
            found.append(command)
    return found


def resolve(line, registered):
    """The registered command path a line names; None for a placeholder."""
    words = line.split()[1:]
    while words and words[0].startswith("-"):
        words = words[2:] if words[0] == "--local-dir" else words[1:]
    if not words or not words[0][:1].islower():
        return None
    root, rest = words[0], words[1:]
    if (root,) in registered:  # a command without a group takes options only
        return (root,) if all(word.startswith("-") for word in rest) else ("unknown", *words[:2])
    if rest and (root, rest[0]) in registered:
        return root, rest[0]
    return ("unknown", *words[:2])


def required_options(parser):
    """Every registered command path -> the options its parser requires."""
    found = {}

    def walk(node, path):
        for action in node._actions:
            if isinstance(action, argparse._SubParsersAction):
                for name, child in action.choices.items():
                    walk(child, path + (name,))
        found[path] = {a.option_strings[0] for a in node._actions if a.required and a.option_strings}
    walk(parser, ())
    return found


def sections(text):
    """The raw body of each `##` section, by heading."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


class OfflineSkillDocument(OfflineTestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")
        self.registered = set(cli.command_names())
        self.named = [resolve(line, self.registered) for line in invocations(self.text)]

    def test_front_matter_names_the_skill(self):
        match = re.match(r"---\nname: (\S+)\ndescription: (.+)\n---\n", self.text)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "t3-compose-manager")
        self.assertGreater(len(match.group(2)), 40)

    def test_the_command_scan_reads_wrapped_spans_and_checks_group_and_leaf(self):
        registered = {("version",), ("work", "list"), ("work", "show")}
        text = ("Run `t3c work\n  list --repo R` and `t3c version`.\n\n```sh\nt3c work show --id W\n```\n"
                "A wrapped `t3c work\n  bogus --repo R`, `t3c version now`, `t3c work`, `t3c <command>`"
                " and `t3c --local-dir D --text version`.\n")
        self.assertEqual([resolve(line, registered) for line in invocations(text)],
                         [("work", "show"), ("work", "list"), ("version",),
                          ("unknown", "work", "bogus"), ("unknown", "version", "now"),
                          ("unknown", "work"), None, ("version",)])

    def test_every_command_the_skill_names_exists(self):
        self.assertEqual(self.text.count("`") % 2, 0)
        self.assertEqual([path for path in self.named if path and path[0] == "unknown"], [])

    def test_an_option_template_names_every_option_its_command_requires(self):
        required = required_options(cli.build_parser())
        short = []
        for line in invocations(self.text):
            path = resolve(line, self.registered)
            given = set(re.findall(r"--[a-z][a-z-]*", line))
            if path and path[0] != "unknown" and given and "..." not in line:  # "..." marks an elided template
                missing = required[path] - given
                if missing:
                    short.append((" ".join(path), sorted(missing)))
        self.assertEqual(short, [])

    def test_every_registered_command_appears_in_the_skill(self):
        self.assertEqual(sorted(self.registered - set(self.named)), [])
        rows = re.findall(r"^\| `(t3c [^`]+)` \|", sections(self.text)["Command reference"], re.M)
        self.assertEqual(sorted(resolve(row, self.registered) for row in rows),
                         sorted(self.registered))

    def test_the_skill_states_each_rule_in_the_section_that_owns_it(self):
        body = {title: " ".join(text.split()) for title, text in sections(self.text).items()}
        missing = [(title, clause) for title, clauses in CLAUSES.items() for clause in clauses
                   if clause not in body.get(title, "")]
        self.assertEqual(missing, [])

    def test_the_specs_state_what_the_skill_states(self):
        def text(path):
            return " ".join((ROOT / path).read_text(encoding="utf-8").split())
        self.assertEqual([step for step in REFUSAL_STEPS if step not in text("docs/routing-matrix.md")], [])
        plan = text("docs/superpowers/plans/2026-10-27-t3-compose-implementation.md")
        self.assertIn("clear the refused dispatch with a stopped-and-preserved reconciliation", plan)
        self.assertNotIn("continuing at the refused child's last commit", plan)
        self.assertIn("captured once per thread and at most 24 hours old", plan)
        design = text("docs/superpowers/specs/2026-10-27-t3-compose-design.md")
        decision = 'Shawn said: "override. go with git checkout route". Such a thread may start a Task'
        for clause in (
            "A thread that Shawn directs may start a Task that he approved for a managed repository, "
            "even when its own T3 project holds another one (plan decision 21).",
            "It does the manager's part for that Task only: it reads the repository's open works "
            "first, starts the Feature lead, creates the work and records the lead assignment, "
            "under the same writer identities.",
            "it reads the repository's open works first",
            "it tells Shawn instead of reconciling a work that another writer owns.",
            "An open item of such a work does not stop the Task, unless that work or the "
            "repository's manager thread holds a file the Task needs: the thread then stops and "
            "tells Shawn. It finds such a file by comparing the `ownedPaths` of every other open "
            "work with the Task's, and by reading `git status --porcelain` of the root checkout "
            "for changes under the Task's owned paths.",
            "The lead assignment's reason names the Task's work and quotes Shawn's approval of the "
            "Task, and rapid-ship work still waits for the pilot.",
            "The lead reports to the thread that started the Task, and that thread tells Shawn.",
            "T3 has run every lead and child in the starting thread's project (F9), so they use "
            "shared isolation, and each child's harness can load the starting checkout's "
            "instruction files and memory index on its own provider.",
            "The brief quotes Shawn's decision and says that this command is the one exception to "
            "its rule that the child never modifies the owner's checkout.",
            "No removal of these worktrees by T3 has been seen. After the merge the coordinator "
            "removes the worktree and branch of each child whose branch head is the pull request's "
            "reviewed final head or an ancestor of it, and keeps and names every other.",
            "Each Worker and Reviewer makes its own worktree of the managed repository, once, with "
            "the exact command its brief gives: a new branch and a new folder at its start "
            "commit, which for a Reviewer is the review head.",
            "The child works only there, and stops when the command fails.",
            "In the records the dispatching checkout and the provisioned commit are those of the "
            "managed repository's root checkout.",
            "Shared isolation starts a child in the dispatching thread's checkout (F1). Use it "
            "only for the takeover exception under [Taking over existing Claude work]"
            "(#taking-over-existing-claude-work) and for a Task from a thread bound elsewhere.",
            "A thread bound to another repository therefore cannot provision such children (F1); a "
            "Task that it starts follows [its own rule](#a-task-from-a-thread-bound-elsewhere).",
            "Use T3-managed worktree isolation for new writers, except in [a Task from a thread "
            "bound elsewhere](#a-task-from-a-thread-bound-elsewhere).",
            "After a merge in a Task from a thread bound elsewhere, the coordinator's removal of "
            "the worktrees and branches that children made for themselves, only as [that "
            "section](#a-task-from-a-thread-bound-elsewhere) sets out.",
            "It replaces \"a thread bound to another repository cannot provision such children\" "
            "as a reason not to start, and the takeover exception as the only use of shared "
            "isolation.",
            "It keeps one manager thread for each managed repository, a new worktree and branch "
            "for every Worker and Reviewer, the three commits and the move rule, and the rules "
            "for records, routing, reviews, publication and merging, with one exception that "
            "applies to every Task: a dispatcher cancels a refused child before it dispatches the "
            "next one (F10). A thread bound to the managed repository still uses T3's worktree "
            "isolation.",
            "A thread bound elsewhere does this only for its own Task, as [a Task from a thread "
            "bound elsewhere](#a-task-from-a-thread-bound-elsewhere) sets out.",
            "T3 ran every delegated child in its thread's own project (F9), so a thread bound to "
            "another repository had no written way to start a Task here.",
            "In a Task from a thread bound elsewhere it is the HEAD of the managed repository's root "
            "checkout, which stands in for the dispatching checkout.",
            "a child that makes its own worktree starts it at the start commit.",
            "F9 does not repeat that test: it shows only that 18 Claude children changed files, "
            "with their harness's own file tools, in worktrees they made themselves.",
            decision,
            "44 delegated children with full access ran `git worktree add` themselves, 41 with one "
            "command and three with two or three different ones.",
            "42 made the worktree of a repository other than the one their thread's project holds",
            "Every one of the 1,909 delegated children in T3's records ran in the same T3 project as "
            "the thread that started it.",
            "A child that stopped on a usage limit may be resumed by T3 once the limit resets (F10), "
            "and would then go on beside the next child: the coordinator cancels a refused child "
            "before it dispatches the next one.",
            "A dispatcher cancels the refused child before it dispatches the next target: T3 has "
            "resumed children that stopped on a usage limit once the limit reset (F10), and a "
            "resumed child would go on beside its replacement.",
            "**F10, T3 resumes a child that stopped on a usage limit.**",
            "34 were resumed: 29 of 40 agy, 5 of 7 Claude, none of 4 Codex and none of 18 OpenCode "
            "children.",
            "When a child stopped with a message about a usage limit, a quota or a rate limit, T3 "
            "ran the same child thread again",
            "A child that its parent cancelled with `task_cancel` was not resumed: three that were "
            "cancelled 13 to 21 seconds after their refusal, before their reset, never ran again, "
            "and each one's record holds `autoResume: false` and names a cancel command.",
        ):
            with self.subTest(design=clause[:70]):
                self.assertIn(clause, design)
        self.assertNotIn("Any thread may start", design)
        self.assertNotIn("T3 also refuses another project", design)
        for clause in (
            decision,
            "or for a thread bound elsewhere that does the manager's part for one Task (decision 21)",
            "worktree isolation (except in a Task from a thread bound elsewhere, where the child "
            "makes its own worktree: decision 21)",
            "T3 ran every delegated child in its thread's own project (design F9), so a thread "
            "bound to another repository had no written way to start a Task here.",
            "After the merge the coordinator removes a child's worktree and branch when the branch "
            "head is the pull request's reviewed final head or an ancestor of it, and keeps and "
            "names every other.",
            "It does the manager's part for that Task only, and starts the Feature lead with shared "
            "isolation.",
            "A thread bound to the managed repository still uses T3's worktree isolation; the "
            "records, routing, review, publication and merge rules do not change, with one "
            "exception that applies to every Task: a dispatcher cancels a refused child before it "
            "dispatches the next one (design F10).",
            "record it, cancel the refused child with `task_cancel` (T3 has resumed refused "
            "children; design F10), clear the refused dispatch with a stopped-and-preserved "
            "reconciliation",
        ):
            with self.subTest(plan=clause[:70]):
                self.assertIn(clause, plan)
        notice = "a stage-3 cell with no target that can serve (never ordinary usage-limit refusals)"
        for path in ("docs/superpowers/specs/2026-10-27-t3-compose-design.md",
                     "docs/superpowers/plans/2026-10-27-t3-compose-implementation.md"):
            self.assertIn(notice, text(path))
        for clause in (EPOCH_RULE, "in exactly one of two ways"):
            self.assertIn(clause, text("docs/cli/routing.md"))
            self.assertIn(clause, text("skill/SKILL.md"))

    def test_the_paths_the_skill_names_exist(self):
        for path in re.findall(r"<root>/([\w./*-]+)", self.text):
            self.assertTrue(list(ROOT.glob(path.rstrip("."))), path)

    def test_the_skill_is_public_and_survives_the_symlink(self):
        for pattern in (r"[\w.+-]+@[\w-]+\.[\w.-]+", r"/Users/", r"/home/", r"\bmcp:", r"\bthread:",
                        r"\bnode:delegated", r"\bsk-[A-Za-z0-9]{8}"):
            self.assertIsNone(re.search(pattern, self.text), pattern)
        # A relative link would break through the user-level link.
        self.assertIsNone(re.search(r"\]\((?!https?://|#)", self.text))

    def test_readme_and_agents_point_at_the_skill(self):
        for name in ("README.md", "AGENTS.md"):
            self.assertIn("skill/SKILL.md", (ROOT / name).read_text(encoding="utf-8"))
