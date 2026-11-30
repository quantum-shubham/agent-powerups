// agent-powerups guard for OpenCode v2 (experimental).
// Runs the shared guard.py before every tool call and blocks the call when it exits with code 2.
// shortcut: built against OpenCode v2 plugin docs (Plugin.define / ctx.tool.hook) without a live run;
// if your OpenCode version rejects it, delete ~/.config/opencode/plugins/agent-powerups and open an issue.
import { Plugin } from "@opencode/plugin"
import { spawnSync } from "node:child_process"
import { homedir } from "node:os"
import { join } from "node:path"

const GUARD = join(homedir(), ".agent-powerups", "guard.py")

export default Plugin.define({
  id: "agent-powerups-guard",
  async setup(ctx: any) {
    await ctx.tool.hook("execute.before", (event: any) => {
      const payload = JSON.stringify({ tool: event.tool, args: event.input ?? event.args ?? {}, cwd: process.cwd() })
      let run = spawnSync("python3", [GUARD, "pre"], { input: payload, encoding: "utf8", timeout: 20000 })
      if (run.error) run = spawnSync("python", [GUARD, "pre"], { input: payload, encoding: "utf8", timeout: 20000 })
      if (run.error) {
        console.warn(`[agent-powerups] guard not run (${run.error.message}); install Python 3.9+ to enable it`)
        return
      }
      if (run.status === 2) throw new Error(run.stderr.trim() || "Blocked by agent-powerups guard")
    })
  },
})
