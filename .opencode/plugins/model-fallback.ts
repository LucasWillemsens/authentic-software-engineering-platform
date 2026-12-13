import { readFileSync } from "node:fs"
import { join } from "node:path"
import { Plugin } from "@opencode/plugin"

// Used when the agent file declares no `fallbacks` (built-in agents such as build, general, title).
const DEFAULT_FALLBACKS = ["opencode-go/muse-ember-1.1-free#max", "opencode-go/subq-savant-1.4-free#max"]
// Failures the provider will not recover from by retrying the same model.
const UNFUNDED = /credit balance|insufficient credit|insufficient_quota|billing/i

type Model = { providerID: string; id: string; variant?: string }

export default Plugin.define({
  id: "mmm.model-fallback",
  async setup(ctx) {
    const chain = (agent: string) => {
      try {
        const frontmatter = readFileSync(join(ctx.location.directory, ".opencode", "agents", `${agent}.md`), "utf8").split("---")[1]
        const list = frontmatter?.match(/^fallbacks:\s*\n((?:[ \t]+-[ \t]*\S+[ \t]*\n?)+)/m)?.[1]
        const entries = list?.split("\n").flatMap((line) => line.match(/^\s+-\s*(\S+)/)?.slice(1) ?? [])
        if (entries?.length) return entries
      } catch {}
      return DEFAULT_FALLBACKS
    }
    const parse = (ref: string): Model => {
      const [providerID, rest = ""] = ref.split("/")
      const [id, variant] = rest.split("#")
      return variant ? { providerID, id, variant } : { providerID, id }
    }

    await ctx.session.hook("retry", async (event) => {
      const err = event.error
      if (err.status !== 402 && !UNFUNDED.test(`${err.type} ${err.message}`)) return
      const fallbacks = chain(event.agent)
      const failed = fallbacks.findIndex((ref) => parse(ref).id === event.model.id)
      let index = failed < 0 ? 0 : failed + 1
      for (; index < fallbacks.length; index++) {
        const model = parse(fallbacks[index])
        const known = (await ctx.model.list()).data.some((entry) => entry.providerID === model.providerID && entry.id === model.id)
        if (!known) continue
        await ctx.session.switchModel({ sessionID: event.sessionID, model })
        event.decision = { retry: true, delay: 0 }
        return
      }
      event.decision = { retry: false }
    })
  },
})
