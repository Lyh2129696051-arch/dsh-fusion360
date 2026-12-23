# Publishing dsh-fusion360

This file is a checklist for the maintainer, not part of the runtime plugin.

**Repository:** https://github.com/Lyh2129696051-arch/dsh-fusion360 (created 2026-12-23)

## What is already done

- `package.json` is a valid DSH bundle manifest: `dsh.bundle.patch`, `engines.dsh`,
  supported platforms, `files`, `exports`, locale resources, icon.
- The bundle patch resolves its MCP server from the installed package at mount
  time and picks `python3` / `python` by platform. No machine-specific paths.
- `locale/en.json` and `locale/zh.json` carry the plugin-market title and
  description; `icon.svg` is the DSH plugin icon and `icon-180.png` is a
  GitHub-hostable raster icon for the marketplace card.
- Verified on macOS 27.3 arm64, Fusion 2707.1.23, DSH 0.3.0-rc.4
  (13 tools, example volumes 48000 → 47752.78 → 47243.84 mm³, STEP export,
  self-reload, add-in auto-start after Fusion restart).

## Before you publish: things only you can provide

The package's `repository`, `homepage` and `bugs` fields point to the GitHub
repository (added 2026-12-23). If the repository is renamed or moved, update
those fields, for example:

```json
{
  "repository": {
    "type": "git",
    "url": "git+https://github.com/Lyh2129696051-arch/dsh-fusion360.git"
  },
  "homepage": "https://github.com/Lyh2129696051-arch/dsh-fusion360#readme",
  "bugs": {
    "url": "https://github.com/Lyh2129696051-arch/dsh-fusion360/issues"
  }
}
```

Also update the links inside `README.md` / `docs/` only if they still point
to the upstream project in a way that would mislead readers. The upstream
attribution (`Leaveing00001/dsh-fusion360`) is intentional and should stay.

## 1. GitHub

1. Create a repository and put the contents of this directory (the package
   root, where `package.json` lives) in it. Do not publish the parent
   `fusion360-mac-port/` working directory.
2. Add the `dsh-plugin` GitHub topic.
3. Make sure the repository is at least **one day old** before submitting to the
   community catalog — it is an automatic check.
4. Fill in `repository` / `homepage` / `bugs` as above.
5. Check the repo description: it should say what the plugin does; avoid
   superlatives.

## 2. npm (recommended for one-click installs)

The npm name `dsh-fusion360` was unclaimed when checked on 2026-12-23
(`https://registry.npmjs.org/dsh-fusion360` → 404). Check this again before
relying on it.

This Mac's shell has no `node`/`npm` on PATH. Install Node.js LTS (nodejs.org
or Homebrew) if you want the standard `npm` commands, **or** use the Node and
pnpm already bundled with DSH:

```sh
NODE="$HOME/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node"
PNPM="$HOME/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/pnpm/bin/pnpm.cjs"
"$NODE" "$PNPM" login
"$NODE" "$PNPM" publish --access public
```

If you add or change any `package.json` field after generating the tarball
(for example `repository`), re-run `pnpm pack` (or `npm pack`) before publishing
so the tarball is fresh. Do not publish the stale `dist/*.tgz`.

```sh
npm pack --dry-run        # inspect the tarball file list first
npm publish --access public
npm view dsh-fusion360 version
```

Then check from DSH: **Plugins → Add plugin → `dsh-fusion360`**. For a CLI
profile, `dsh plugin --profile <profile> add dsh-fusion360` (pnpm may skip a
version published within the last 24 hours; pin `@1.1.0` to test immediately).

If npm is not an option, attach a prebuilt `.tgz` to a GitHub Release and add
the optional `tarball:` field in the market entry below. The package has no
build step.

## 3. Plugin-market listing (dsh-market / awesome-dsh-plugin)

The dsh-market plugin list is fed by
[awesome-dsh-plugin](https://github.com/awesome-dsh-plugin/awesome-dsh-plugin)
(the market app itself does not accept entries). Open a PR there adding **one**
file `data/plugins/Lyh2129696051-arch__dsh-fusion360.yml`. Template, filled after your GitHub
repo exists:

```yaml
url: https://github.com/Lyh2129696051-arch/dsh-fusion360
name: Lyh2129696051-arch/dsh-fusion360
category: tools
description:
  en: 'Drives Autodesk Fusion 360 from DeepSeek Harness through 13 MCP tools: inspect a live design, edit parameters, export CAD files and run Fusion API Python.'
  zh: '通过 13 个 MCP 工具从 DeepSeek Harness 驱动 Autodesk Fusion 360：查看实时设计、修改参数、导出 CAD 文件并执行 Fusion API Python。'
icon: https://raw.githubusercontent.com/Lyh2129696051-arch/dsh-fusion360/main/icon-180.png
```

Rules worth checking before the PR
(https://github.com/awesome-dsh-plugin/awesome-dsh-plugin/blob/main/contributing.md):

- The entry file name must be `Lyh2129696051-arch__dsh-fusion360.yml` (or the monorepo form).
- `url` must be the GitHub URL; `category` is `tools`.
- The repo must declare a `dsh.bundle` manifest — ours does.
- Icon must be a GitHub-hosted raster (we added `icon-180.png`); direct raw URL.
- Description must stay factual (the numbers above are the verified ones).
- The repo must be at least one day old, have the `dsh-plugin` topic, and be
  actively maintained.

The market list is a separate step from npm publishing: publishing to npm alone
does **not** make an entry appear in dsh-market.

## 4. Final smoke checks

```sh
python3 mcp_server/fusion_mcp_server.py --selftest
python3 tools/smoke_test.py          # 16 protocol checks (no Fusion needed)
python3 tools/addin_stub_test.py     # 22 add-in checks (stub adsk)
python3 -m py_compile mcp_server/fusion_mcp_server.py fusion_addin/FusionDSHBridge.py
python3 -m json.tool package.json >/dev/null
python3 -m json.tool locale/en.json >/dev/null
python3 -m json.tool locale/zh.json >/dev/null
```

After installing the published version in a clean DSH profile, call
`mcp__fusion360__fusion_status` and run `examples/build_a_part.py` once. Do not
submit until those pass against the **installed package**, not just this
working copy.
