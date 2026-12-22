---
name: graphify
description: Use QMD for explicit code indexing, architecture mapping, cross-module impact analysis or ontology-enhanced review. Keep the graphify invocation for existing clients.
---

# Code lookup with QMD

- Run `~/agents/bin/index-code` in the requested Git checkout before searching.
- Record the root, revision, working tree state and refresh time.
- Run the following commands at the checkout root.
- Check coverage with `qmd collection show code` and `qmd ls code`.
- Find definitions, imports and consumers with `qmd search 'ChangedSymbol' -c code --line-numbers -n 15`.
- Search each relevant caller or interface separately.
- Use `qmd get '<returned URI>'` for context.
- Use `git grep -n -F -e 'ChangedSymbol'` for exact spelling and files outside the collection.
- Trace each proposed edge in the current checkout through entry points, dispatch, implementations and tests.
- Cite verified paths and lines.
- Report missing coverage or index failures before continuing with direct source inspection.
- For ontology review, follow [the review guide](references/review.md).
- Keep code indexing opt-in.
- Use the separate review history workflow in `~/agents/review/QMD_BUGS.md` for similar bugs in the source checkout.
