# Everyday problems and edge cases

## Problems as users say them

| Problem | Cause | Fix |
|---|---|---|
| "Works on my PC, the server job says `Data Exchange license is needed`" | Import or editing command on a Data Export Agent License | Use a Data Exchange licence; with a Volume License beside the Data Export one, `--use-license force-data-exchange` |
| "`candelastudio-se` is not on my machine" | Separate product and licence | Try the flow with the desktop line ([commands.md](commands.md)), then validate on the server |
| "The nightly job sometimes fails with `No valid CANdelaStudio Server Edition license found. Stop running.`" | More parallel jobs than Agent Licenses; no retry by default | `--total-retry-timeout 10 --retry-time 30`, or cap parallel jobs |
| "Our operation package drains too fast" | Every command is an operation; a busy Agent License falls through to the Volume License | Count operations (SKILL.md R5); dry-run instead of test runs; give retry options |
| "Exit code 1 and nothing else" | Only 0 and 1 exist; the console shows errors and warnings only | `--log-file <job>.log --verbose`, archive the log |
| "The dry run was green, the real run failed" | `--dry-run` only checks the command line (below) | Follow with one confirmed real run on the server |
| "Works on the Windows agent, not in the Linux container" | Command missing on Linux | Keep those steps on a Windows agent ([commands.md](commands.md), column "Linux" and section "Linux agents and containers") |
| "My old script's options are rejected" | New syntax: commands and `--long-options`, case sensitive | Rewrite with [commands.md](commands.md), or prefix the old options with `v23compat` ([migration.md](migration.md)) |
| "The import ran but nothing was saved" | Modifying options need their own output option | Give `-o`; for DEXT path storing and solving actions also `--modified-file out.cdd` |
| "ODX import gives a different CDD on the server than on my PC" | Desktop `/e import` is the Legacy ODX Import; the Server Edition runs with default options unless given an INI file | Do not trial `import-odx` on the desktop; pass `--ini-file CANdelaStudio.ini` on the server |
| "The DTC import overwrote DTCs" | `import-dtcs` always overwrites; column names must equal the DTC property Qualifiers exactly | Use `/h 1` in the desktop trial to see the server behaviour |
| "Export refused, a plug-in prevents it" | A checker plug-in or the consistency check vetoes ODX and DEXT export | `run-check -i in.cdd -o check.txt`; hand the fix to candela-author or review the plug-in |

## What `--dry-run` proves

Command and option spelling, mandatory options, enumerated values (`--format zip` fails), existence of `-i`, `--import-file` and `-t` files, the `.yaml`/`.json` rule, Variant-or-Library rules, option dependencies, that a plug-in name is installed and the plug-ins load. A dry run counts no operation.

## What it does not prove

A licence present or sufficient; that the document loads; that Qualifiers exist (`--variant-qualifier NoSuchVariant` passes); a valid language (`-L xx-XX` passes); that the output folder exists; the format of the import file (a `.csv` passes as PVCDI); Linux support of the command; consistency check and plug-in vetoes.

- Put `--dry-run` before the command. Behind `v23compat` it is ignored and the operation runs and is charged ([migration.md](migration.md)).
- A dry run prints nothing unless `--verbose` is given; exit code 0 is the only signal.
- Command-line errors go to stderr only and leave no `E:` line in the log.

## Logs

- The log holds all levels (`E W I D`) and is appended to; UTF-8 with BOM.
- Default: `%TEMP%\candelastudio-se.log` on Windows, `/var/log/vector/candelastudio-se/` on Linux with a fallback to `$HOME/candelastudio-se/`. Parallel jobs interleave in the default file, so give each job its own `--log-file`.
- Each block starts with the licence the Server Edition sees.
