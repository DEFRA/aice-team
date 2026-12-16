# AICE Copilot CLI Plugins

Copilot CLI plugins for the Defra AI Capabilities and Enablement (AICE) team. Plugins are grouped by language and provide skills (coding conventions) and agents (specialised assistants).

## Marketplace

This repository is a Copilot CLI plugin marketplace. Register it once:

```sh
copilot plugin marketplace add DEFRA/aice-team
```

Then install individual plugins as needed:

```sh
# Python: style guide skill + python-writer and python-reviewer agents
copilot plugin install aice-python@defra-aice

# JavaScript: style guide, testing standards, and design language skills
copilot plugin install aice-javascript@defra-aice

# GitHub Actions: style guide skill
copilot plugin install aice-github-actions@defra-aice

# Docker: style guide skill
copilot plugin install aice-docker@defra-aice
```

## Plugins

| Plugin | Skills | Agents |
|--------|--------|--------|
| [`python/`](python/) | `python-style-guide` | `python-writer`, `python-reviewer` |
| [`javascript/`](javascript/) | `javascript-design-language`, `javascript-style-guide`, `javascript-testing-standards`, `javascript-review-standards` | — |
| [`github-actions/`](github-actions/) | `github-actions-style-guide` | — |
| [`docker/`](docker/) | `docker-style-guide` | — |

## Structure

Each plugin follows the standard Copilot CLI plugin layout:

```
plugins/<language>/
├── plugin.json                    # Plugin manifest
├── agents/                        # Agent definitions (*.agent.md)
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md               # Skill instructions
│       └── references/            # Supporting files referenced by the skill
```

## Keeping style guides in sync

The style guide source of truth lives in [`style-guides/`](../style-guides/). Each plugin's style-guide skill carries a **copy** under `plugins/<language>/skills/<language>-style-guide/references/` so that the plugin works correctly when installed remotely (where the rest of the repo is unavailable).

To update a style guide, edit the file in `style-guides/` and then run:

```sh
scripts/sync_style_guides.py          # write the changes into the plugins
scripts/sync_style_guides.py --check  # report drift only (exits 1 if out of sync)
```

The script holds the source-to-plugin mapping, rewrites links between guides in the same plugin so they resolve when installed remotely, and fails if a file in `style-guides/` has no mapping. Add a line to `MAPPINGS` when adding a new guide or skill. `scripts/check-style-guide-sync.sh` runs the `--check` mode for CI. Do **not** edit the copies in `plugins/*/skills/*/references/` directly.

> **Why not symlinks?** Symlinks work locally but break when a plugin is installed from a remote repository (`copilot plugin install OWNER/REPO:path`), because the symlink target does not exist in the installed copy.

To add a new plugin or update an existing one:

1. Create or update the plugin directory under `plugins/`
2. Update `.github/plugin/marketplace.json` to include/update the plugin entry
3. Follow the [Copilot CLI plugin reference](https://docs.github.com/en/copilot/reference/cli-plugin-reference) for manifest fields

To update a skill after a style guide change, edit the corresponding `SKILL.md` to reflect the new rules, keeping it consistent with the source style guide in `style-guides/`.
