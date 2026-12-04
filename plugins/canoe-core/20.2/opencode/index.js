// @ts-check
// Plain JavaScript without dependencies, so the plugin folder runs as-is (no install, no build step).
// Types come from @opencode/plugin through JSDoc only, so it does not need to be installed.
import { createHash } from "node:crypto"
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs"
import { homedir } from "node:os"
import { fileURLToPath } from "node:url"
import { dirname, join } from "node:path"

// skills.json and agents/ (or agents.json) sit next to this file; skills/ and the MCP servers in the folder of
// package.json.
const root = dirname(fileURLToPath(import.meta.url))
const shared = existsSync(join(root, "package.json")) ? root : dirname(root)
// The plugin id is the name in package.json without its "opencode-" prefix (opencode-canoe-20.2-core -> canoe-20.2-core),
// as on release/21. Without such a name in package.json, the id is canoe-20.2-core.
const id = packageId(shared) ?? "canoe-20.2-core"

/**
 * The name in dir/package.json without its "opencode-" prefix, or undefined if there is none.
 * @param {string} dir
 * @returns {string | undefined}
 */
function packageId(dir) {
  const prefix = "opencode-"
  try {
    const name = JSON.parse(readFileSync(join(dir, "package.json"), "utf8")).name
    if (typeof name === "string" && name.startsWith(prefix) && name.length > prefix.length) {
      return name.slice(prefix.length)
    }
  } catch {}
  return undefined
}

// The build parses the SKILL.md frontmatter (YAML) and writes name and description per skill folder into
// skills.json, so no YAML parser is needed here: { "<folder>": { "name": ..., "description": ... } }.
function loadSkills() {
  const dir = join(shared, "skills")
  if (!existsSync(dir)) return []
  /** @type {Record<string, { name?: string, description?: string }>} */
  let index = {}
  try {
    index = JSON.parse(readFileSync(join(root, "skills.json"), "utf8"))
  } catch {}
  return readdirSync(dir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .flatMap((entry) => {
      const path = join(dir, entry.name, "SKILL.md")
      if (!existsSync(path)) return []
      const raw = readFileSync(path, "utf8")
      const match = raw.match(/^---\r?\n[\s\S]*?\r?\n---\r?\n?([\s\S]*)$/)
      const meta = index[entry.name] ?? {}
      return [
        {
          id: String(meta.name ?? entry.name),
          name: String(meta.name ?? entry.name),
          description: String(meta.description ?? ""),
          path,
          content: match ? match[1] : raw,
        },
      ]
    })
}

// OpenCode plugins cannot register agents, so they are copied into the global agents folder.
// A manifest records what was installed (name -> sha256) so updates are safe:
//  - files the plugin installed and the user did not touch are updated or removed with the plugin
//  - an agent file the user created or edited is never overwritten or deleted
const MANIFEST = `.${id}-agents.json`

/** @param {string | Buffer} data */
const sha256 = (data) => createHash("sha256").update(data).digest("hex")

/**
 * The permission block as YAML lines, the way the OpenCode build writes it: quoted keys, one rule per
 * line, nested rules indented. Quoted keys and values are JSON strings, which YAML reads as well.
 * @param {Record<string, any>} rules
 * @param {string} indent
 * @returns {string[]}
 */
function yamlLines(rules, indent) {
  return Object.entries(rules).flatMap(([key, value]) => {
    const head = `${indent}${JSON.stringify(key)}:`
    if (value === null || typeof value !== "object") {
      return [`${head} ${/^[a-z_]+$/.test(String(value)) ? value : JSON.stringify(value)}`]
    }
    return Object.keys(value).length ? [head, ...yamlLines(value, `${indent}  `)] : [`${head} {}`]
  })
}

/**
 * Replaces the `tools:` block of the frontmatter (the key and its indented or list lines) with the
 * `permission:` block, or drops it for an agent without permissions.
 * @param {string} text
 * @param {Record<string, any> | undefined} permission
 */
function withPermission(text, permission) {
  const eol = text.includes("\r\n") ? "\r\n" : "\n"
  const lines = text.split(/\r?\n/)
  const end = lines.indexOf("---", 1)
  if (lines[0] !== "---" || end < 0) throw new Error("no frontmatter")
  const replacement = !permission
    ? []
    : Object.keys(permission).length
      ? ["permission:", ...yamlLines(permission, "  ")]
      : ["permission: {}"]
  const frontmatter = []
  let dropping = false
  let replaced = false
  for (const line of lines.slice(1, end)) {
    if (dropping && /^([ \t#-]|$)/.test(line)) continue
    dropping = /^tools:/.test(line)
    if (!dropping) frontmatter.push(line)
    else if (!replaced) frontmatter.push(...replacement)
    replaced ||= dropping
  }
  if (!replaced) frontmatter.push(...replacement)
  return ["---", ...frontmatter, ...lines.slice(end)].join(eol)
}

/**
 * The agents to install, file name -> content, or null if the plugin has none.
 * The OpenCode package has them in agents/ next to this file, already in OpenCode's format.
 * Where the plugin folder is shared with other tools (index.js in a subfolder), the agents are those
 * of the other tools in ../agents, and agents.json next to this file holds their OpenCode permissions:
 * { "<agent>": { "permission": { ... } } }; `{}` for an agent that may use all tools. Agents without an
 * entry are not installed.
 * @returns {Record<string, string | Buffer> | null}
 */
function loadAgents() {
  const own = join(root, "agents")
  if (existsSync(own)) {
    const names = readdirSync(own).filter((name) => name.endsWith(".md"))
    return Object.fromEntries(names.map((name) => [name, readFileSync(join(own, name))]))
  }
  const index = join(root, "agents.json")
  const dir = join(shared, "agents")
  if (!existsSync(index) || !existsSync(dir)) return null
  /** @type {Record<string, { permission?: Record<string, any> }>} */
  const permissions = JSON.parse(readFileSync(index, "utf8"))
  /** @type {Record<string, string>} */
  const agents = {}
  for (const name of readdirSync(dir).filter((name) => name.endsWith(".md"))) {
    const entry = permissions[name.slice(0, -".md".length)]
    if (entry) agents[name] = withPermission(readFileSync(join(dir, name), "utf8"), entry.permission)
  }
  return agents
}

function syncAgents() {
  const agents = loadAgents()
  if (!agents) return
  const configHome = process.env.XDG_CONFIG_HOME || join(homedir(), ".config")
  const dest = join(configHome, "opencode", "agents")
  mkdirSync(dest, { recursive: true })

  const manifestPath = join(dest, MANIFEST)
  /** @type {Record<string, string>} */
  let installed = {}
  try {
    installed = JSON.parse(readFileSync(manifestPath, "utf8")).files ?? {}
  } catch {}

  /** @type {Record<string, string>} */
  const next = {}
  const bundled = Object.keys(agents)
  for (const [name, content] of Object.entries(agents)) {
    const hash = sha256(content)
    const target = join(dest, name)
    if (existsSync(target)) {
      const current = sha256(readFileSync(target))
      if (current === hash) {
        next[name] = hash
        continue
      }
      // Differs from the bundled file: only replace our own, unmodified copy.
      if (installed[name] !== current) continue
    }
    writeFileSync(target, content)
    next[name] = hash
  }

  // Agents dropped from the plugin: remove our unmodified copy, keep anything the user edited.
  for (const [name, hash] of Object.entries(installed)) {
    if (bundled.includes(name)) continue
    const target = join(dest, name)
    if (!existsSync(target)) continue
    if (sha256(readFileSync(target)) === hash) rmSync(target)
    else next[name] = hash
  }

  writeFileSync(manifestPath, JSON.stringify({ files: next }, null, 2))
}

// MCP servers come from mcp.json or .mcp.json, in the standard format
// ({ "mcpServers": { name: { type: "stdio" | "http", ... } } }). OpenCode has its own schema
// ({ type: "local", command: [...] } and { type: "remote", url }), so entries are converted here.
// The local CANoe server is started through powershell.exe, so it is only registered where a Windows
// executable can run: on Windows (and only if CANoe_InstallDir64 is set) or in WSL, where
// powershell.exe sees the Windows environment variable itself.
/**
 * @param {any} server
 * @returns {any}
 */
function toOpenCodeServer(server) {
  switch (server.type) {
    case "stdio": {
      /** @type {Record<string, any>} */
      const out = {
        type: "local",
        command: [String(server.command), ...(server.args ?? [])],
      }
      if (server.env) out.environment = server.env
      if (server.cwd) out.cwd = server.cwd
      return out
    }
    case "http":
    case "sse": {
      /** @type {Record<string, any>} */
      const out = { type: "remote", url: server.url }
      if (server.headers) out.headers = server.headers
      return out
    }
    default:
      throw new Error(`unsupported MCP server type: ${server.type}`)
  }
}

/** @returns {Record<string, any>} */
function loadMcpServers() {
  const file = ["mcp.json", ".mcp.json"].map((name) => join(shared, name)).find((path) => existsSync(path))
  if (!file) return {}
  /** @type {Record<string, any>} */
  const mcp = JSON.parse(readFileSync(file, "utf8")).mcpServers ?? {}
  const canRunLocal =
    process.platform === "win32" ? !!process.env.CANoe_InstallDir64 : !!process.env.WSL_DISTRO_NAME
  return Object.fromEntries(
    Object.entries(mcp)
      .filter(([, server]) => server.type !== "stdio" || canRunLocal)
      .map(([name, server]) => [name, toOpenCodeServer(server)]),
  )
}

// Plugin.define() only returns its argument, so a plain object is equivalent.
/** @type {import("@opencode/plugin").Plugin.Plugin} */
const plugin = {
  id,
  async setup(ctx) {
    try {
      syncAgents()
    } catch (error) {
      console.warn(`${id}: could not install agents:`, error)
    }

    const skills = loadSkills()
    await ctx.skill.transform((editor) => {
      for (const skill of skills) editor.add(skill)
    })

    const servers = loadMcpServers()
    await ctx.mcp.transform((editor) => {
      for (const [name, server] of Object.entries(servers)) editor.set(name, server)
    })
  },
}

export default plugin
