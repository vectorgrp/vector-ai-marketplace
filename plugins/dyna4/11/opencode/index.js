// @ts-check
// Plain JavaScript without dependencies, so the plugin folder runs as-is (no install, no build step).
// Types come from @opencode/plugin through JSDoc only, so it does not need to be installed.
import { createHash } from "node:crypto"
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs"
import { homedir } from "node:os"
import { fileURLToPath } from "node:url"
import { basename, dirname, join } from "node:path"

// This file sits in opencode/ of the plugin folder that OpenCode shares with Claude Code and Copilot: skills/,
// agents/ and .mcp.json are in the plugin folder above, the OpenCode-specific skills.json and agents.json here.
const root = dirname(fileURLToPath(import.meta.url))
const pluginDir = dirname(root)
// The plugin id is the name in package.json without its "opencode-" prefix (opencode-canoe-21-core -> canoe-21-core).
// Not the folder name: a marketplace may keep a plugin in a folder per product version (plugins/<plugin>/21/).
// Without such a name in package.json, the folder name is the id.
const id = packageId(pluginDir) ?? basename(pluginDir)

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
  const dir = join(pluginDir, "skills")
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
//  - an unmodified copy that an older version of this plugin recorded (e.g. canoe-20.2-core's agent of the
//    same name, when this is canoe-21-core) is taken over: overwritten, and moved from its manifest to ours
//  - an agent file the user created or edited, or that another plugin installed, is never overwritten or deleted
const MANIFEST = `.${id}-agents.json`
const MANIFEST_PATTERN = /^\.(.+)-agents\.json$/

/**
 * The plugin and product version in a plugin id, as the marketplace names a plugin per product version:
 * the version is the first part of the id that is a number (canoe-20.2-core -> canoe-core 20.2,
 * canoe-21-adas -> canoe-adas 21, canoe-se-21-core-linux -> canoe-se-core-linux 21,
 * vteststudio-12 -> vteststudio 12). A plain id (canoe-core) has no version.
 * @param {string} pluginId
 * @returns {{ plugin: string, version: number[] | null }}
 */
function parseId(pluginId) {
  const match = pluginId.match(/^(.+?)-(\d+(?:\.\d+)*)(-.+)?$/)
  if (!match) return { plugin: pluginId, version: null }
  return { plugin: match[1] + (match[3] ?? ""), version: match[2].split(".").map(Number) }
}

const ours = parseId(id)

/**
 * How another plugin id relates to this plugin: "older" for the same plugin with a lower version, or without a
 * version while this one has one (the 20.2 zip's canoe-core for canoe-21-core); "newer" for the same plugin with
 * a higher version; null otherwise. Older versions are taken over whether or not they are still installed, so
 * with two versions side by side (canoe-21-core and canoe-22-core) the newer one's agents are used, and the
 * older one leaves them alone, with a note once per agent on how to get its own back once the newer one is gone.
 * Only the staging marketplace gives ids a version. build_package.py names the package opencode-<plugin>, so a
 * build of this repo has a plain id (canoe-core) and takes over nothing: it updates the agents of an earlier
 * plain build through the manifest they share, but keeps those of a versioned one (canoe-20.2-core).
 * @param {string} otherId
 * @returns {"older" | "newer" | null}
 */
function compareVersion(otherId) {
  const other = parseId(otherId)
  if (other.plugin !== ours.plugin || !ours.version) return null
  if (!other.version) return "older"
  for (let i = 0; i < Math.max(ours.version.length, other.version.length); i++) {
    const diff = (other.version[i] ?? 0) - (ours.version[i] ?? 0)
    if (diff) return diff < 0 ? "older" : "newer"
  }
  return null
}

/** @param {string | Buffer} data */
const sha256 = (data) => createHash("sha256").update(data).digest("hex")

/**
 * The permission block as YAML lines: quoted keys, one rule per line, nested rules indented. Quoted keys and values are JSON strings, which YAML reads as well.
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
 * They are the agents of the other tools in ../agents, and agents.json next to this file holds their
 * OpenCode permissions: { "<agent>": { "permission": { ... } } }; `{}` for an agent that may use all
 * tools. Agents without an entry are not installed.
 * @returns {Record<string, string> | null}
 */
function loadAgents() {
  const index = join(root, "agents.json")
  const dir = join(pluginDir, "agents")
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

/**
 * The manifests of all plugins in dest, ours included, plugin id -> parsed content. Unreadable ones are left out.
 * @param {string} dest
 * @returns {Record<string, { files: Record<string, string>, deferred?: Record<string, string> }>}
 */
function readManifests(dest) {
  /** @type {Record<string, { files: Record<string, string>, deferred?: Record<string, string> }>} */
  const manifests = {}
  for (const name of readdirSync(dest)) {
    const pluginId = name.match(MANIFEST_PATTERN)?.[1]
    if (!pluginId) continue
    try {
      const manifest = JSON.parse(readFileSync(join(dest, name), "utf8"))
      if (manifest?.files && typeof manifest.files === "object") manifests[pluginId] = manifest
    } catch {}
  }
  return manifests
}

function syncAgents() {
  const agents = loadAgents()
  if (!agents) return
  const configHome = process.env.XDG_CONFIG_HOME || join(homedir(), ".config")
  const dest = join(configHome, "opencode", "agents")
  mkdirSync(dest, { recursive: true })

  const manifestPath = join(dest, MANIFEST)
  const { [id]: own, ...others } = readManifests(dest)
  const installed = own?.files ?? {}
  // Agents a newer version owns, name -> that version's id, so the note about them is shown only once.
  /** @type {Record<string, string>} */
  const deferred = own?.deferred && typeof own.deferred === "object" ? own.deferred : {}
  /** @type {Record<string, string>} */
  const nextDeferred = {}
  const olderIds = Object.keys(others).filter((other) => compareVersion(other) === "older")
  /** @type {Set<string>} */
  const changedOthers = new Set()

  /** @type {Record<string, string>} */
  const next = {}
  const bundled = Object.keys(agents)
  for (const [name, content] of Object.entries(agents)) {
    const hash = sha256(content)
    const target = join(dest, name)
    const current = existsSync(target) ? sha256(readFileSync(target)) : undefined
    // The plugins whose manifest records the file as it is now.
    const owners =
      current === undefined ? [] : Object.keys(others).filter((other) => others[other].files[name] === current)
    // A newer version of this plugin owns it: that one's agents are used, as intended. It is neither replaced nor
    // recorded, also if it has our content or an older version records it too, so the newer one alone owns it.
    // Its manifest stays when it is uninstalled, so say once how to get this version's agent back.
    const newer = owners.find((other) => compareVersion(other) === "newer")
    if (newer) {
      nextDeferred[name] = newer
      if (deferred[name] !== newer) {
        console.warn(
          `${id}: kept agent ${name} of ${newer}, a newer version of this plugin. If ${newer} is no longer ` +
            `installed, delete ${target} and .${newer}-agents.json in the same folder to get this plugin's version.`,
        )
      }
      continue
    }
    // An existing file that differs from the bundled one is only replaced if it is an unmodified copy, ours or
    // one an older version recorded. Other plugins may record the same content too, so any older version's
    // record is enough.
    if (
      current !== undefined &&
      current !== hash &&
      installed[name] !== current &&
      !owners.some((other) => olderIds.includes(other))
    ) {
      const owner = owners[0]
      console.warn(
        `${id}: did not install agent ${name}: ${target} ` +
          (owner
            ? `belongs to the plugin ${owner}. If ${owner} is no longer installed, delete the file and ` +
              `.${owner}-agents.json in the same folder to get this plugin's version.`
            : `exists and was changed or created outside this plugin. Delete it to get the plugin's version.`),
      )
      continue
    }
    if (current !== hash) writeFileSync(target, content)
    next[name] = hash
    // The file is ours now, also if it already had our content: older versions no longer own it.
    for (const other of olderIds) {
      if (name in others[other].files) {
        delete others[other].files[name]
        changedOthers.add(other)
      }
    }
  }

  // Agents dropped from the plugin: remove our unmodified copy, keep anything the user edited.
  for (const [name, hash] of Object.entries(installed)) {
    if (bundled.includes(name)) continue
    const target = join(dest, name)
    if (!existsSync(target)) continue
    if (sha256(readFileSync(target)) === hash) rmSync(target)
    else next[name] = hash
  }

  // No manifest without files or deferred agents.
  if (Object.keys(next).length || Object.keys(nextDeferred).length) {
    const manifest = Object.keys(nextDeferred).length ? { files: next, deferred: nextDeferred } : { files: next }
    writeFileSync(manifestPath, JSON.stringify(manifest, null, 2))
  } else if (existsSync(manifestPath)) rmSync(manifestPath)

  // Manifests we took files from: rewrite them without those files, or delete them once empty.
  for (const other of changedOthers) {
    const manifest = others[other]
    const path = join(dest, `.${other}-agents.json`)
    if (Object.keys(manifest.files).length) writeFileSync(path, JSON.stringify(manifest, null, 2))
    else rmSync(path)
  }
}

// MCP servers come from .mcp.json, in the standard format
// ({ "mcpServers": { name: { type: "stdio" | "http", ... } } }). OpenCode has its own schema
// ({ type: "local", command: [...] } and { type: "remote", url }), so entries are converted here.
// Windows product servers use powershell.exe: register them on Windows when their installation
// environment variables are set, or in WSL where PowerShell reads the Windows environment.
// The Server Edition Linux twins instead use absolute Linux executable paths. Register those on
// Linux (including WSL), independently of the Windows installation environment.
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
  const file = join(pluginDir, ".mcp.json")
  if (!existsSync(file)) return {}
  /** @type {Record<string, any>} */
  const mcp = JSON.parse(readFileSync(file, "utf8")).mcpServers ?? {}
  /** @param {any} server */
  const canRunLocal = (server) => {
    if (String(server.command).startsWith("/")) return process.platform === "linux"
    return process.platform === "win32"
      ? [...JSON.stringify(server.args ?? []).matchAll(/\$env:(\w+)/g)].every(([, name]) => !!process.env[name])
      : process.platform === "linux" && !!process.env.WSL_DISTRO_NAME
  }
  return Object.fromEntries(
    Object.entries(mcp)
      .filter(([, server]) => server.type !== "stdio" || canRunLocal(server))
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
