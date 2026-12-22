# QMD for Codex and Claude Code

- Use Node.js 22 or later.
- Run setup from a normal terminal.
- Keep the global reference index separate from private reviews and project code.
- Skip installation and collection creation when the matching setup already exists.

## Shared reference material

```sh
cd "$HOME"
npm install -g @tobilu/qmd
qmd --version
qmd collection list
```

- Add the reference collection once.

```sh
qmd collection add "$HOME/agents" --name reference --mask '**/*.md'
```

- Refresh after changing guidance.

```sh
(cd "$HOME" && qmd update -c reference && qmd embed -c reference)
```

- Keep the [QMD MCP settings](README.md#reference) for reference searches.
- Use the CLI from the indicated directory for local indexes.
- Check the index path with `qmd status` when a collection is missing.

## Private review history

- Keep the private QMD database outside `~/reviews`.
- Index all Markdown under `~/reviews`, including root-level files and nested directories.
- QMD skips blank files until they contain text.
- For a summary-only collection in the directory below, change its pattern to `**/*.md` in `.qmd/index.yml` before refreshing.

```sh
(
  set -e
  umask 077
  mkdir -p "$HOME/agents/.review-search"
  cd "$HOME/agents/.review-search"
  export QMD_CONFIG_DIR="$PWD"
  qmd init
  qmd collection add "$HOME/reviews" --name reviews --mask '**/*.md'
)
```

- Check that the collection includes both `review.md` and `<full ID>.md` files.
- Refresh before searching.

```sh
(
  cd "$HOME/agents/.review-search" &&
  QMD_CONFIG_DIR="$PWD" qmd update -c reviews &&
  qmd collection list &&
  qmd search 'duplicate retry' -c reviews -n 5 --line-numbers
)
```

- Follow [Bugs like this one](review/QMD_BUGS.md) to verify individual claims.
- Run `(cd "$HOME/agents/.review-search" && qmd embed -c reviews)` for semantic search after updates.
- Keep using keyword search if the model cannot start.
- Keep the reviewer KG for user decisions, supersession history and service contracts.

## Upgrade the Graphify setup

- Keep the existing `graphify` skill name for Codex and Claude Code.
- Review local edits before updating installed copies.
- Run from `~/agents` to update the helper, skill and local skill router.

```sh
(
  set -e
  cd "$HOME/agents"
  mkdir -p "$HOME/.local/bin"
  install -m 755 bin/index-code "$HOME/.local/bin/index-code"
  for root in "$HOME/.codex/skills" "$HOME/.claude/skills"; do
    mkdir -p "$root/graphify/references" "$root/local-agent-skills"
    install -m 644 skills/graphify/SKILL.md "$root/graphify/SKILL.md"
    install -m 644 skills/graphify/references/review.md "$root/graphify/references/review.md"
    install -m 644 skills/SKILL.md "$root/local-agent-skills/SKILL.md"
  done
)
```

- Substitute `~/.agents/skills` for `~/.codex/skills` if that is your Codex discovery directory.
- Restart the clients to reload installed skills.
- Use `$graphify` in Codex or `/graphify` in Claude Code.
- Leave existing Graphify data intact.
- The updated workflow requires no Graphify executable.

## Check a code index

- Run at the target Git root.
- Inspect the file mask in [index-code](bin/index-code) before indexing sensitive checkouts.
- Replace `ChangedSymbol` with a real symbol.

```sh
~/agents/bin/index-code
qmd collection show code
qmd search 'ChangedSymbol' -c code --line-numbers
```

- Rerun the helper after source changes.
- Inspect the returned files to confirm callers and dependencies.
- See [the QMD code workflow](skills/graphify/SKILL.md) for impact analysis.
