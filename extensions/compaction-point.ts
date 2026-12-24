// compaction-point: the session compacts at its model's compaction point (roles spec #launch-compaction).
// scripts/pi-role loads it into every role with --octo-feather-compaction-points, a JSON object of points in
// tokens keyed by a vendor or by a model as role files name it, vendor/id (on the kit's boxes a Pi provider's
// name is the model's vendor, whatever proxy its base URL is): the kit's list with the box's settings file over
// it. The session model's point: its vendor/id entry, else its vendor's.
// Pi's own trigger is the window less one global reserve, so a model whose point sits under its window gets
// this: once a turn ends with the context past the point, the session compacts at that turn's end.
//
// How: turn_end is an actionable boundary (Pi docs extensions.md, Events), where a handler may append a
// compaction entry and the run goes on; ctx.compact() there, as Pi's example trigger-compact.ts does, aborts
// the running turn first, which would stop a worker mid-ticket. The summary is Pi's own (its exported
// generateSummaryWithUsage: Pi's summarisation prompt, on the session's model and auth); the turn that ended
// is kept whole, everything before it summarised. A model with no point: nothing, Pi compacts at its window.
// After each compaction it emits COMPACTED on Pi's extension event bus, as Pi's session_compact would
// (results-on-wake.ts listens to both). A summary that fails is said on stderr; Pi still compacts at the window.

// Pi's extension API and its exported summariser, only the parts this file uses: local types, as
// resume-on-error.ts (#245). The summariser comes from Pi's own package at run time, as skills-loaded.ts's loader.
interface Model { provider: string; id: string }
interface Usage { tokens: number | null }
interface Entry { sourceEntry: { id: string; type: string }; messages: unknown[] }
interface TurnEnd {
  outcome: string;
  messageEntryId: string;
  entries: unknown[];
  context: { contextEntries: Entry[] };
}
interface Ctx {
  model: Model | undefined;
  signal: AbortSignal | undefined;
  getContextUsage(): Usage | undefined;
  modelRegistry: {
    getApiKeyAndHeaders(model: Model): Promise<
      { ok: true; apiKey?: string; headers?: Record<string, string>; env?: Record<string, string> } | { ok: false; error: string }
    >;
  };
}
interface Pi {
  registerFlag(name: string, options: { description: string; type: "string" }): void;
  getFlag(name: string): unknown;
  getSettings(): { compaction?: { reserveTokens?: number } };
  on(event: "turn_end", handler: (event: TurnEnd, ctx: Ctx) => Promise<{ entries: unknown[] } | undefined>): void;
  events: { emit(channel: string, data: unknown): void };
}
interface PiSummary {
  generateSummaryWithUsage: (
    messages: unknown[], model: Model, reserveTokens: number, apiKey: string | undefined,
    headers?: Record<string, string>, signal?: AbortSignal, customInstructions?: string, previousSummary?: string,
    thinkingLevel?: string, streamFn?: unknown, env?: Record<string, string>,
  ) => Promise<{ text: string; usage: unknown }>;
}

const FLAG = "octo-feather-compaction-points";
const PI_PACKAGE = "@earendil-works/pi-coding-agent";
const RESERVE = 16_384; // Pi's default compaction.reserveTokens (Pi docs compaction.md, Settings)
export const COMPACTED = "octo-feather:compacted";

// The flag's JSON, read once at its edge: each key a vendor or a model, each value a whole number of tokens above 0; anything
// else is said on stderr and dropped. Checked by hand, not by a schema library: the kit's extensions load no
// package of their own (package.json has none at run time), and pi-role, which writes it, is the kit's own.
function points(raw: unknown): Map<string, number> {
  const out = new Map<string, number>();
  let got: unknown = {};
  try {
    got = typeof raw === "string" ? JSON.parse(raw) : {};
  } catch (e) {
    process.stderr.write(`compaction-point: --${FLAG} is no JSON (${e instanceof Error ? e.message : String(e)}): no point\n`);
  }
  if (typeof got !== "object" || got === null || Array.isArray(got)) return out;
  for (const [model, tokens] of Object.entries(got)) {
    if (Number.isSafeInteger(tokens) && typeof tokens === "number" && tokens > 0) out.set(model, tokens);
    else process.stderr.write(`compaction-point: --${FLAG} ${model}: ${JSON.stringify(tokens)} is no token count: dropped\n`);
  }
  return out;
}

export default function (pi: Pi): void {
  pi.registerFlag(FLAG, { description: "compaction points, JSON {vendor or vendor/id: tokens} (scripts/pi-role)", type: "string" });
  let table: Map<string, number> | undefined; // the flag's, read at the first turn's end (flags: after the factory)
  pi.on("turn_end", async (event, ctx) => {
    const model = ctx.model;
    table ??= points(pi.getFlag(FLAG));
    const point = model ? table.get(`${model.provider}/${model.id}`) ?? table.get(model.provider) : undefined;
    const tokens = ctx.getContextUsage()?.tokens ?? null;
    if (!model || typeof point !== "number" || tokens === null || tokens <= point || event.outcome !== "completed") {
      return undefined;
    }
    const all = event.context.contextEntries;
    const kept = all.findIndex((e) => e.sourceEntry.id === event.messageEntryId);
    const before = kept < 0 ? [] : all.slice(0, kept);
    if (!before.some((e) => e.sourceEntry.type !== "compaction" && e.messages.length > 0)) return undefined;
    try {
      const auth = await ctx.modelRegistry.getApiKeyAndHeaders(model);
      if (!auth.ok) throw new Error(auth.error);
      const { generateSummaryWithUsage } = await import(PI_PACKAGE) as PiSummary;
      const reserve = pi.getSettings().compaction?.reserveTokens ?? RESERVE;
      const summary = await generateSummaryWithUsage(before.flatMap((e) => e.messages), model, reserve, auth.apiKey,
        auth.headers, ctx.signal, undefined, undefined, undefined, undefined, auth.env);
      pi.events.emit(COMPACTED, { point, tokens });
      const draft = { type: "compaction", summary: summary.text, firstKeptEntryId: event.messageEntryId, usage: summary.usage };
      return { entries: [...event.entries, draft] };
    } catch (e) {
      process.stderr.write(`compaction-point: ${model.provider}/${model.id} past its point ${String(point)} `
        + `(${String(tokens)} tokens), not compacted: ${e instanceof Error ? e.message : String(e)}\n`);
      return undefined;
    }
  });
}
