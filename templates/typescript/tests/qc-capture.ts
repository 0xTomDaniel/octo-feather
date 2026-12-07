// The qc capture's side of the Vitest gate (what it must capture: the octo-feather kit's quality spec #qc-capture), the
// TypeScript counterpart of the kit's pytest hook (its tests/gate/conftest.py; the capture dir both hand to
// `octo-feather-qc --capture-store`, the kit's runner-neutral form: `octo-feather-qc --help`). Copyable unchanged into any repo whose Vitest config lists it as a reporter: it
// names no repo path. A test proving a criterion carries Vitest's own tag naming it, `{ tags: ["<spec>#<anchor>"] }`,
// and runs its command through qcCommand. Inert unless OCTO_FEATHER_QC_CLAIMS (space-separated <spec>#<anchor>) is
// set: then, before any test runs, a narrowed run (runTier, tests/trend-reporter.ts) is refused and each claim checked
// against its spec, and the plan (the claimed tagged cases, from tests/qc-tags.ts: a worker's collection reaches the
// reporter only after its tests may start) written into a capture dir; a claimed tagged case's command runs through
// `octo-feather-qc --capture-case-in DIR CASE`; after the run the reporter writes one results line per case that ran
// and the run's facts there and hands the dir to `octo-feather-qc --capture-store`. A store that fails fails the run. The tagged cases without running any: tests/qc-tags.ts.
// Under the kit's `octo-feather-gate full` (which leaves the claims out of the run and does the rest) only the two hooks
// qc.toml [capture] names: GATE_CASE_PREFIX, set and not empty, goes before every command qcCommand gives (its words,
// then the case id), and GATE_RESULTS names the file the reporter appends one results line per case that ran to.
import { execFileSync, spawnSync } from "node:child_process";
import { appendFileSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import type { UserConsoleLog } from "vitest";
import type { Reporter, SerializedError, TestCase, TestModule, TestRunEndReason, TestSpecification, Vitest } from "vitest/node";
import { runTier } from "./trend-reporter.ts";

const CLAIMS = "OCTO_FEATHER_QC_CLAIMS";
const CAPTURE_DIR = "OCTO_FEATHER_QC_CAPTURE_DIR";   // set by the reporter before any test runs; the workers inherit it
const CLAIM = /^([a-z0-9][a-z0-9._-]*)#([A-Za-z0-9][A-Za-z0-9._-]*)$/u;
const PREFIX = "GATE_CASE_PREFIX";
const RESULTS = "GATE_RESULTS";

const claims = (): string[] => (process.env[CLAIMS] ?? "").split(/\s+/u).filter(Boolean);

/** The criterion ids among a test's tags: each tag of the form <spec>#<anchor>. */
export const criteria = (tags: readonly string[]): string[] => tags.filter((t) => CLAIM.test(t));

/** A case's id, as the trend line names its step: its file from ROOT (Vitest's root, the repo's), then its full name. */
export const caseId = (root: string, t: TestCase): string => `${relative(root, t.module.moduleId)} > ${t.fullName}`;

/** The command a test runs: through `octo-feather-qc --capture-case-in DIR CASE` when the test carries a claimed
 * criterion and the run captures, else CMD itself. TASK: the test context's task (`({ task }) => ...`); its fullName,
 * the file from the root then the test's full name, is its case id (caseId). */
export function qcCommand(task: { readonly fullName: string; readonly tags?: readonly string[] }, cmd: readonly string[]): string[] {
  const prefix = (process.env[PREFIX] ?? "").split(/\s+/u).filter(Boolean);
  if (prefix.length > 0) return [...prefix, task.fullName, ...cmd];
  const dir = process.env[CAPTURE_DIR];
  if (dir === undefined || dir === "" || !criteria(task.tags ?? []).some((c) => claims().includes(c))) return [...cmd];
  return ["octo-feather-qc", "--capture-case-in", dir, task.fullName, ...cmd];
}

/** The claimed tagged cases, {case: {criteria, source}}, from tests/qc-tags.ts (Vitest's collection, no test run). */
function plan(root: string): Record<string, { criteria: string[]; source: string }> {
  const d = mkdtempSync(join(tmpdir(), "qc-tags-"));
  try {
    const out = join(d, "tags.json");
    const p = spawnSync(process.execPath, [fileURLToPath(new URL("qc-tags.ts", import.meta.url))],
      { cwd: root, encoding: "utf8", env: { ...process.env, OCTO_FEATHER_QC_TAGS: out } });
    if (p.status !== 0 || !existsSync(out)) {
      throw new Error(`${CLAIMS}: collecting the tagged tests failed (tests/qc-tags.ts, exit ${String(p.status)}): `
        + `${(p.stdout + p.stderr).slice(-1500)}; nothing ran`);
    }
    const tags = JSON.parse(readFileSync(out, "utf8")) as Record<string, string[]>;
    const got: Record<string, { criteria: string[]; source: string }> = {};
    for (const [id, ids] of Object.entries(tags)) {
      const claimed = ids.filter((c) => claims().includes(c));
      if (claimed.length > 0) got[id] = { criteria: claimed, source: id.split(" > ")[0] ?? id };
    }
    return got;
  } finally {
    rmSync(d, { recursive: true, force: true });
  }
}

function git(args: string[]): string | null {
  try {
    return execFileSync("git", args, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
  } catch {
    return null;
  }
}

function namesCriterion(root: string, claim: string): boolean {
  const m = CLAIM.exec(claim);
  const spec = m === null ? "" : join(root, "docs", "specs", `${m[1] ?? ""}.spec.html`);
  return m !== null && existsSync(spec) && readFileSync(spec, "utf8").includes(`data-anchor="${m[2] ?? ""}"`);
}

export default class QcCapture implements Reporter {
  private vitest: Vitest | undefined;
  private dir: string | undefined;
  private head: string | null = null;
  private clean = false;
  private readonly logs = new Map<string, string>();

  onInit(vitest: Vitest): void {
    this.vitest = vitest;
  }

  /** Arranged before execution: a narrowed run, or a claim naming no criterion, throws, so nothing runs. */
  async onTestRunStart(specifications: readonly TestSpecification[]): Promise<void> {
    if (claims().length === 0 || this.vitest === undefined) return;
    if (await runTier(this.vitest, specifications) !== "full") {
      throw new Error(`${CLAIMS} needs the full gate: this run narrows it (--project, --changed, related, -t, --shard, `
        + "--exclude, --tags-filter, a file filter, or not the justfile's GATE_RECIPES); run the full gate with the claims, or unset them; nothing ran");
    }
    const root = this.vitest.config.root;
    const bad = claims().filter((c) => !namesCriterion(root, c));
    if (bad.length > 0) {
      throw new Error(`${CLAIMS}: ${bad.join(" ")} names no criterion: want <spec>#<anchor> with that anchor in `
        + "docs/specs/<spec>.spec.html; nothing ran");
    }
    this.head = git(["rev-parse", "HEAD"]);
    this.clean = git(["status", "--porcelain"]) === "";
    this.dir = mkdtempSync(join(tmpdir(), "qc-capture-"));
    writeFileSync(join(this.dir, "plan.json"), JSON.stringify(plan(root)));
    process.env[CAPTURE_DIR] = this.dir;
  }

  onUserConsoleLog(log: UserConsoleLog): void {
    if ((this.dir === undefined && (process.env[RESULTS] ?? "") === "") || log.taskId === undefined) return;
    this.logs.set(log.taskId, `${this.logs.get(log.taskId) ?? ""}--- ${log.type} ---\n${log.content}`);
  }

  /** One results line per test that ran, appended to OUT. */
  private results(testModules: readonly TestModule[], out: string): void {
    if (this.vitest === undefined) return;
    const root = this.vitest.config.root;
    for (const m of testModules) {
      for (const t of m.children.allTests()) {
        const r = t.result();
        if (r.state === "pending") continue;   // collected, never run: no results line
        const why = r.state === "failed" ? r.errors.map((e) => e.stack ?? e.message).join("\n")
          : r.state === "skipped" ? r.note ?? "skipped" : "";
        appendFileSync(out, `${JSON.stringify({ case: caseId(root, t), outcome: r.state, why: why.slice(-2000),
          seconds: Math.round(t.diagnostic()?.duration ?? 0) / 1000, output: this.logs.get(t.id) ?? "",
          test: relative(root, t.module.moduleId) })}\n`);
      }
    }
  }

  onTestRunEnd(testModules: readonly TestModule[], unhandledErrors: readonly SerializedError[], reason: TestRunEndReason): void {
    const dir = this.dir;
    const out = process.env[RESULTS];
    if (dir === undefined && out !== undefined && out !== "") this.results(testModules, out);
    if (dir === undefined || this.vitest === undefined) return;
    try {
      this.results(testModules, join(dir, "results.jsonl"));
      writeFileSync(join(dir, "run.json"), JSON.stringify({
        claims: claims(), head_at_start: this.head, clean_at_start: this.clean, tier: "full",
        command: ["vitest", ...process.argv.slice(2)].join(" "), exit: reason === "passed" && unhandledErrors.length === 0 ? 0 : 1,
      }));
      const p = spawnSync("octo-feather-qc", ["--capture-store", dir], { encoding: "utf8" });
      process.stdout.write(`\n${p.stdout}`);
      process.stderr.write(p.stderr);
      if (p.status !== 0) {
        process.stderr.write(`qc capture: octo-feather-qc --capture-store exited ${String(p.status ?? p.error?.message)}: the claimed `
          + "criteria have no record from this run; the gate fails\n");
        process.exitCode = 1;
      }
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  }
}
