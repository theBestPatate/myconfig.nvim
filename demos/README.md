# Demos

Every page in this folder is executable documentation: the prose explains a
feature, a `<!--DEMO -->` block next to it records that feature in a sandbox,
and the GIF under the block is the result. Nothing here is hand-animated, and
nothing here can drift from the config without `--check` failing.

## Where to look

| File | What it covers |
|------|----------------|
| `coding.md` | LSP on real files: hover, definition, references, rename, code actions, diagnostics, implementation, completion, formatting, pairs |
| `navigation.md` | flash jump and search, treesitter node search, every fzf picker bound here |
| `text_objects.md` | mini.ai and treesitter objects, operators, Lua objects, words, sentences, paragraphs, quotes, brackets, tags |
| `git.md` | mini.diff hunks, the diff overlay, `git status`, `git log` |
| `examples/` | the throwaway fixtures the demos open; edit these, not the recordings |
| `media/` | one `.cast` (asciinema v2) and one `.gif` per demo, named `<page>-<demo>.cast` / `.gif` |
| `record.py` | the recorder: parses the blocks, runs them in bwrap + tmux + asciinema |

If you only want to see the features, read the pages and look at the GIFs. If
you want to run one yourself, open the fixture named in the block (`"file"`) and
press the keys in the `"steps"` list.

## The block format

```json
<!--DEMO
{
  "name": "nav/flash",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>s", "pause": 1.5},
    {"keys": "e", "pause": 2.4, "desc": "labels on every e"}
  ],
  "expect": ["Flash"]
}
-->
```

* `keys` is typed with Vim notation: `<Leader>`, `<CR>`, `<Tab>`, `<Esc>`.
* `pause` is the wait, in seconds, after that step has been typed.
* `desc`, optional, is what the step is for.
* `expect` is a list of strings that must appear in the recorded cast. `--check`
  re-asserts them against the committed `.cast`, so a demo cannot rot silently.

## Recording

```sh
./demos/record.py                    # every block (~12 min, rewrites casts and gifs)
./demos/record.py --only nav/flash   # one block
./demos/record.py --check            # verify the committed casts, record nothing
./demos/record.py --check --embed    # verify, and rewrite the ![](media/...gif) links
```

Each demo runs inside `bwrap` with a throwaway `$HOME`, a throwaway config copy
and a throwaway `/tmp`, so no real path, username or hostname can reach a cast.
Every cast is checked for leaks as part of review.

## Adding a demo

1. Put the fixture in `examples/` (real open-source code where possible, so the
   feature has something to act on).
2. Add a `<!--DEMO -->` block to the section of the page it belongs to.
3. `./demos/record.py --only <name>` then `./demos/record.py --check --embed`.

The GIF link that `--embed` writes is line-anchored to the block, so keep the
block above the image.
