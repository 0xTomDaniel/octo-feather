// spend-ledger: the kit's Pi extension that records the agent's model spend in the spend ledger
// (docs/specs/spend.spec.html, writer-agent). Each assistant message is one model call; a tool
// result that carries usage is the model work that tool did (nested, e.g. codemode's
// models.classify). Each goes to the ledger's one writer, `scripts/octo-feather-lane spend record`
// of this kit, with purpose = the --octo-feather-role flag pi-role passes (the running role, even
// under a parent's inherited OCTO_FEATHER_ROLE), else OCTO_FEATHER_ROLE, else "agent" (a Pi run
// outside pi-role).
// The lane is the writer's (`octo-feather-lane --help`, spend record). In a qc or qa sandbox run the
// writer is OCTO_FEATHER_SPEND_WRITER (why: scripts/octo-feather-qc-sandbox --help, step 2).
//
// Model: an assistant message's provider/model. A tool result's usage names no model, so its
// model is "tool/<tool name>". Tokens: input = input + cache read + cache write, output = output.
// Cost: Pi's usage.cost.total, null when Pi gives none (spec spend#rule-cost). Also null for an
// assistant message whose model's price in Pi's model registry (ctx.modelRegistry) has all four
// rates (input, output, cacheRead, cacheWrite) 0 and no tiers: Pi 1.3.0 stores a model with no
// configured price as all-zero rates, so no price and a price of 0 (free models) look the same, and
// a $0 there is not a reported cost; free models count apart as unknown too (director ruling,
// 2026-10-26). A model the registry does not find keeps Pi's cost. A tool result has no model to
// look up, so its reported cost is kept as is.
//
// Never fails the agent (spec spend#rule-write-fails): every error here is swallowed. The writer's
// stderr line on unrecorded spend passes through; in the terminal UI it becomes a warning notice
// instead, so the screen stays whole. Never slows a turn: each writer runs in its own process group,
// not awaited by its message. A run writes nothing after it has ended (#1429): its end waits for
// the writers still running, at agent_settled (Pi awaits it before it reports the run settled and
// before a -p run returns) and at session_shutdown (a run cut short: Pi awaits it before exit, in
// every mode). A writer still running after WAIT_MS is killed with its group and its spend named
// unrecorded on stderr (a notice in the terminal UI), so a hung writer never holds Pi for longer.

import { type ChildProcess, spawn } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const WRITER = join(dirname(fileURLToPath(import.meta.url)), "..", "scripts", "octo-feather-lane");
const WAIT_MS = 10_000;

// Each writer still running: its process and the line it writes.
const running = new Map<ChildProcess, Line>();

type Line = {
  model: string;
  purpose: string;
  input_tokens: number;
  output_tokens: number;
  cost_usd: number | null;
  at: string;
};

function count(v: unknown): number {
  return typeof v === "number" && Number.isFinite(v) && v >= 0 ? Math.round(v) : 0;
}

// The header's zero-price rule (Cost).
function zeroPriced(price: any): boolean {
  return !!price && ["input", "output", "cacheRead", "cacheWrite"].every((k) => price[k] === 0) &&
    !(Array.isArray(price.tiers) && price.tiers.length > 0);
}

const ROLE_FLAG = "octo-feather-role";
let flagRole = "";

function line(model: string, usage: any, timestamp: unknown, unpriced = false): Line {
  const cost = unpriced ? null : usage?.cost?.total;
  const t = typeof timestamp === "number" ? new Date(timestamp) : new Date();
  return {
    model,
    purpose: flagRole || process.env["OCTO_FEATHER_ROLE"] || "agent",
    input_tokens: count(usage?.input) + count(usage?.cacheRead) + count(usage?.cacheWrite),
    output_tokens: count(usage?.output),
    cost_usd: typeof cost === "number" && Number.isFinite(cost) && cost >= 0 ? cost : null,
    at: (Number.isNaN(t.getTime()) ? new Date() : t).toISOString(),
  };
}

// The ledger line for one finished message, or null when it is no model call.
function ledgerLine(m: any, ctx: any): Line | null {
  if (m?.role === "assistant" && m.usage) {
    let price: any;
    try { price = ctx?.modelRegistry?.find(m.provider, m.model)?.cost; } catch { /* no registry: keep Pi's cost */ }
    return line(`${m.provider}/${m.model}`, m.usage, m.timestamp, zeroPriced(price));
  }
  if (m?.role === "toolResult" && m.usage) return line(`tool/${m.toolName || "unknown"}`, m.usage, m.timestamp);
  return null;
}

function record(l: Line, ctx: any): void {
  try {
    // The line goes in argv, so it is handed over when the process starts, even if Pi exits next.
    const tui = ctx?.mode === "tui";
    const child = spawn("sh", ["-c", 'printf "%s\\n" "$1" | exec "$2" spend record', "sh", JSON.stringify(l), process.env["OCTO_FEATHER_SPEND_WRITER"] ?? WRITER],
      { detached: true, stdio: ["ignore", "ignore", tui ? "pipe" : "inherit"] });
    child.on("error", () => {});
    running.set(child, l);
    child.on("close", () => running.delete(child));
    if (tui && child.stderr) {
      let err = "";
      child.stderr.on("data", (d: Buffer) => { err += d.toString(); });
      child.stderr.on("error", () => {});
      child.on("close", () => {
        try { if (err.trim()) ctx.ui.notify(err.trim(), "warning"); } catch { /* the UI is gone */ }
      });
    }
  } catch {
    // No shell or no process slot: the spend goes unrecorded; the reconcile shows the gap.
  }
}

// What settle reads of Pi's handler context.
type Ctx = { mode?: string; ui?: { notify(message: string, kind: "warning"): void } } | undefined;

// Waits for every writer still running, up to WAIT_MS; then kills each left with its process group.
async function settle(ctx: Ctx): Promise<void> {
  const live = (c: ChildProcess) => c.pid !== undefined && c.exitCode === null && c.signalCode === null;
  const left = [...running.keys()].filter(live);
  let timer: ReturnType<typeof setTimeout> | undefined;
  if (left.length > 0) {
    await Promise.race([
      Promise.all(left.map((c) => new Promise((done) => c.once("close", done)))),
      new Promise((done) => { timer = setTimeout(done, WAIT_MS); }),
    ]);
  }
  clearTimeout(timer);
  for (const [c, l] of running) {
    if (!live(c) || c.pid === undefined) continue;
    try { process.kill(-c.pid, "SIGKILL"); } catch { /* gone meanwhile */ }
    const msg = `spend-ledger: spend unrecorded (1 call(s), ${l.cost_usd === null ? "unknown cost" : `$${l.cost_usd.toFixed(6)}`}): ` +
      `${l.model}, its writer did not finish in ${String(WAIT_MS / 1000)} s and was stopped`;
    try { if (ctx?.mode === "tui") ctx.ui?.notify(msg, "warning"); else process.stderr.write(msg + "\n"); } catch { /* no output left */ }
  }
  running.clear();
}

export default function (pi: any) {
  pi.registerFlag(ROLE_FLAG, { description: "the role pi-role started, the spend's purpose", type: "string" });
  pi.on("message_end", async (event: any, ctx: any) => {
    try {
      const f = pi.getFlag(ROLE_FLAG);
      flagRole = typeof f === "string" ? f : "";
      const l = ledgerLine(event?.message, ctx);
      if (l) record(l, ctx);
    } catch {
      // A message of a shape this file does not know: never the agent's problem.
    }
  });
  const host = pi as { on(event: string, handler: (event: unknown, ctx: Ctx) => Promise<void>): void };
  const end = async (_event: unknown, ctx: Ctx) => {
    try { await settle(ctx); } catch { /* never the agent's problem */ }
  };
  host.on("agent_settled", end);
  host.on("session_shutdown", end);
}
