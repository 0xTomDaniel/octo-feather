// The qc capture's side of the Vitest gate (what it must capture: the octo-feather kit's quality spec #qc-capture), the
// TypeScript counterpart of the kit's pytest hook (its tests/gate/conftest.py): a producer only. The kit's
// `octo-feather-gate full` arranges the rest (the claims, the plan, the store: `octo-feather-gate --help`, full) and sets
// the two hooks qc.toml [capture] names. Copyable unchanged into any repo whose Vitest config lists it as a reporter: it
// names no repo path. A test proving a criterion carries Vitest's own tag naming it, `{ tags: ["<spec>#<anchor>"] }`,
// and runs its command through qcCommand. GATE_CASE_PREFIX, set and not empty, goes before every command qcCommand gives
// (its words, then the case id); GATE_RESULTS names the file the reporter appends one results line per case that ran
// to. OCTO_FEATHER_QC_CLAIMS set with neither hook (a bare run told the claims, which would record nothing) is refused
// before any test runs, naming `octo-feather-gate full`. The tagged cases without running any: tests/qc-tags.ts.
import { appendFileSync } from "node:fs";
import { relative } from "node:path";
import type { UserConsoleLog } from "vitest";
import type { Reporter, TestCase, TestModule, Vitest } from "vitest/node";

const CLAIMS = "OCTO_FEATHER_QC_CLAIMS";
const CLAIM = /^([a-z0-9][a-z0-9._-]*)#([A-Za-z0-9][A-Za-z0-9._-]*)$/u;
const PREFIX = "GATE_CASE_PREFIX";
const RESULTS = "GATE_RESULTS";

/** The criterion ids among a test's tags: each tag of the form <spec>#<anchor>. */
export const criteria = (tags: readonly string[]): string[] => tags.filter((t) => CLAIM.test(t));

/** A case's id, as the trend line names its step: its file from ROOT (Vitest's root, the repo's), then its full name. */
export const caseId = (root: string, t: TestCase): string => `${relative(root, t.module.moduleId)} > ${t.fullName}`;

/** The command a test runs: GATE_CASE_PREFIX's words, then the case id, then CMD, when that prefix is set, else CMD
 * itself. TASK: the test context's task (`({ task }) => ...`); its fullName, the file from the root then the test's full
 * name, is its case id (caseId). */
export function qcCommand(task: { readonly fullName: string }, cmd: readonly string[]): string[] {
  const prefix = (process.env[PREFIX] ?? "").split(/\s+/u).filter(Boolean);
  return prefix.length > 0 ? [...prefix, task.fullName, ...cmd] : [...cmd];
}

export default class QcCapture implements Reporter {
  private vitest: Vitest | undefined;
  private readonly logs = new Map<string, string>();

  onInit(vitest: Vitest): void {
    this.vitest = vitest;
  }

  /** Before execution: a bare run told the claims (neither hook set) throws, so nothing runs. */
  onTestRunStart(): void {
    if (process.env[CLAIMS] === undefined || (process.env[PREFIX] ?? "") !== "" || (process.env[RESULTS] ?? "") !== "") return;
    throw new Error(`${CLAIMS} needs the full gate run through the kit's octo-feather-gate full, which arranges the claims' `
      + "capture (octo-feather-gate --help, full); told the claims, this run would record none; run octo-feather-gate full, "
      + "or unset them; nothing ran");
  }

  onUserConsoleLog(log: UserConsoleLog): void {
    if ((process.env[RESULTS] ?? "") === "" || log.taskId === undefined) return;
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

  onTestRunEnd(testModules: readonly TestModule[]): void {
    const out = process.env[RESULTS];
    if (out !== undefined && out !== "") this.results(testModules, out);
  }
}
