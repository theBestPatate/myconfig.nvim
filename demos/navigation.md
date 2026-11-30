# Navigation

> Open this file in Neovim and set the filetype so code blocks highlight correctly:
> `:set ft=markdown`
>
> **Sample buffer**: `demos/examples/navigation_demo.py` is the module the demos
> below use (the fzf pickers search this repo, so `nav` matches these pages).

> Press `<Space>` and wait — mini.clue shows all available groups.
> `<Leader>f` = Find, `<Leader>s` = Flash/Search.

---

## 1. Flash — Jump Anywhere on Screen

Flash shows two-character labels on every visible word. Type the label to jump there.
Faster than `/` and `?` for visible targets.

### `<Leader>s` — Flash Jump

```python
def initialize_database(connection_string, pool_size=10, timeout=30):
    """Create connection pool and run migrations."""
    if not connection_string.startswith("postgresql://"):
        raise ValueError("Only PostgreSQL is supported")

    engine = create_engine(connection_string, pool_size=pool_size)
    Session = sessionmaker(bind=engine)

    logger.info("Connected to %s", connection_string)
    return engine, Session


class DataProcessor:
    def __init__(self, batch_size=100):
        self.batch_size = batch_size
        self.processed = 0

    def transform(self, items):
        results = []
        for item in items:
            if item.is_valid():
                results.append(item.normalize())
        self.processed += len(results)
        return results
```

**Try it**: Put your cursor at the top and press `<Leader>s`. Labels appear on every word.
Type the two characters next to `DataProcessor` — you jump there instantly.

<!--DEMO
{
  "name": "nav/flash",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"desc": "flash on, waiting for a pattern", "keys": "<Leader>s", "pause": 1.5},
    {"desc": "every word with an e now carries a label", "keys": "e", "pause": 2.8},
    {"desc": "take one", "keys": "a", "pause": 2.6},
    {"desc": "again: filter to provider words", "keys": "<Leader>s", "pause": 1.5},
    {"desc": "pr", "keys": "pr", "pause": 2.6},
    {"desc": "jump", "keys": "a", "pause": 2.6}
  ]
}
-->
![nav/flash](media/nav-flash.gif)

### `<Leader>S` — Treesitter Search

Like Flash Jump, but labels appear on **treesitter nodes** (functions, classes,
loops, conditionals) instead of individual words. Type to filter nodes by name,
then type the label to jump.

**Try it**: Press `<Leader>S` — labels appear on every function and class.
Type `process` to narrow to matching nodes, then type the label next to your target.

<!--DEMO
{
  "name": "nav/treesitter",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"desc": "treesitter search", "keys": "<Leader>S", "pause": 1.5},
    {"desc": "filter nodes by name", "keys": "pro", "pause": 2.6},
    {"desc": "jump to the labelled node", "keys": "a", "pause": 2.6}
  ]
}
-->
![nav/treesitter](media/nav-treesitter.gif)

### `r` — Remote Flash (Operator-Pending)

In **operator-pending mode** (after `d`, `c`, `y`), `r` triggers flash so you can
operate on a remote location without moving your cursor first.

**Try it**: Open `demos/examples/navigation_demo.py`, put the cursor on
`class DataProcessor:`, then type `dr` - operator pending plus remote flash - and
`ValueError`. That pattern is unambiguous, so flash jumps on its own (see
`jump.autojump`) and everything between the two lines is deleted — the buffer is
left broken on purpose, `u` puts it back.

<!--DEMO
{
  "name": "nav/remote",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "/class DataProcessor<CR>", "pause": 1.5},
    {"keys": "d", "pause": 0.5, "desc": "delete, waiting for a motion"},
    {"keys": "r", "pause": 1.0, "desc": "remote flash takes over"},
    {"keys": "Val", "pause": 1.6, "desc": "two letters, then it is unambiguous"},
    {"keys": "ue", "pause": 2.8, "desc": "autojump: the operator runs"},
    {"keys": "u", "pause": 2.5, "desc": "undo puts the block back"}
  ]
}
-->
![nav/remote](media/nav-remote.gif)

---

## 2. fzf-lua — Project-Wide Search

Press `<Leader>f` and mini.clue shows all available find commands.

### fzf-lua Window Layout

```
┌────────────────────────────────────┐  ┌────────────────────┐
│ Search query...                    │  │                    │
├────────────────────────────────────┤  │ File Preview       │
│ header: <A-h> <A-i> <A-f>          │  │ (auto-scrolls)     │
│ plugin/35_fzf.lua        [24]      │  │                    │
│ plugin/20_editor.lua     [226]     │  │ 1  local ...       │
│ plugin/10_ui.lua         [77]      │  │ 2  local ...       │
│ ...                                │  │ 3  ...             │
└────────────────────────────────────┘  └────────────────────┘
        search + results (fzf)           preview follows   
```

| Action | Key |
|--------|-----|
| Start typing | Filters results as you type |
| Navigate results | `<C-n>` next, `<C-p>` previous |
| Scroll preview | `<C-d>` / `<C-u>` half-page |
| Open selected | `<CR>` |
| Close | `<Esc>` |

**Header buttons** (shown in the header bar):
- `<A-h>` — toggle hidden files  
- `<A-i>` — toggle `.gitignore` filtering  
- `<A-f>` — toggle follow symlinks

### `<Leader>ff` — Find Files

Fuzzy-find any file in your project. Matches on path segments, not just filename.

**Try it**: Press `<Leader>ff`, type `nav` — files with "nav" in their path appear.
Use `<C-n>` / `<C-p>` or arrow keys to move, `<CR>` to open, `<Esc>` to cancel.

<!--DEMO
{
  "name": "nav/ff",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>ff", "pause": 2.2},
    {"keys": "nav", "pause": 2.2},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/ff](media/nav-ff.gif)

### `<Leader>fg` — Live Grep

Search every line of every file in the project. Results update as you type.

**In normal mode**: press `<Leader>fg`, type a pattern, `<CR>` to jump to match.

**In visual mode**: start a selection, press `<Leader>fg`, find a match.
When you press `<CR>`, the selection automatically extends from the original
anchor to the match — just like `/` in visual mode, but with fzf.

**Try it**: Press `<Leader>fg`, type `def process` — you'll see all function
definitions matching that pattern, with file path and line number.

<!--DEMO
{
  "name": "nav/fg",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>fg", "pause": 2.2},
    {"keys": "def process", "pause": 2.8},
    {"keys": "<Esc><Esc>", "pause": 1.0}
  ]
}
-->
![nav/fg](media/nav-fg.gif)

### `<Leader>fw` — Grep Word Under Cursor

Search the project for the word under cursor (normal) or selected text (visual).
In visual mode, the selection extends to the match — same as `<Leader>fg`.

**Try it**: Place your cursor on `DataProcessor` somewhere on this page, press `<Leader>fw`.

<!--DEMO
{
  "name": "nav/fw",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "/DataProcessor<CR>", "pause": 1.2},
    {"keys": "<Leader>fw", "pause": 2.8},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fw](media/nav-fw.gif)

### `<Leader>fb` — Buffers

Switch between open buffers with a preview pane.

**Try it**: Open a few files first, then `<Leader>fb`. You'll see a list of all
buffers with a preview of the highlighted one. `<CR>` to open.

<!--DEMO
{
  "name": "nav/fb",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": ":e demos/examples/tobjects.py<CR>", "pause": 1.8},
    {"keys": "<Leader>fb", "pause": 2.5},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fb](media/nav-fb.gif)

### `<Leader>fr` — Resume Last Search

Reopens the last fzf-lua window with your previous query still filled in.
Handy when you close the wrong file and want to pick again.

<!--DEMO
{
  "name": "nav/fr",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>fg", "pause": 2.2},
    {"keys": "process", "pause": 2.0},
    {"keys": "<Esc>", "pause": 1.0},
    {"keys": "<Leader>fr", "pause": 2.5},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fr](media/nav-fr.gif)

### `<Leader>fh` — Help Tags

Search through Neovim's `:help` documentation. Faster than `:help <topic>` when
you don't know the exact tag name.

**Try it**: Press `<Leader>fh`, type `pack` to browse everything about vim.pack.

<!--DEMO
{
  "name": "nav/fh",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>fh", "pause": 2.2},
    {"keys": "pack", "pause": 2.2},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fh](media/nav-fh.gif)

### `<Leader>fc` — Command Palette

Fuzzy-search and run any Neovim command. Great for commands you can't remember
the exact spelling of.

**Try it**: Press `<Leader>fc`, type `colo` — all colorscheme-related commands appear.

<!--DEMO
{
  "name": "nav/fc",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>fc", "pause": 2.2},
    {"keys": "colo", "pause": 2.2},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fc](media/nav-fc.gif)

### `<Leader>fo` — Recent Files

Shows files you've opened recently (from Neovim's oldfiles list).
Quick way to return to a file without navigating your project tree.

<!--DEMO
{
  "name": "nav/fo",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>fo", "pause": 2.5},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fo](media/nav-fo.gif)

### `<Leader>fG` — Git Files

Lists all files tracked by Git in the current repository.
Excludes `.gitignore`-d files automatically via fzf-lua's internal filtering.

<!--DEMO
{
  "name": "nav/fG",
  "file": "demos/examples/navigation_demo.py",
  "steps": [
    {"keys": "<Leader>fG", "pause": 2.5},
    {"keys": "plugin", "pause": 2.2},
    {"keys": "<Esc>", "pause": 1.0}
  ]
}
-->
![nav/fG](media/nav-fG.gif)

---

## Quick Reference

### Flash

| Key | Context | Action |
|-----|---------|--------|
| `<Leader>s` | n, x, o | Jump anywhere with labels |
| `<Leader>S` | n, x, o | Treesitter search (label + filter by node type) |
| `r` | o | Remote flash (after `d`/`c`/`y`) |

### fzf-lua (`<Leader>f`)

| Key | Action |
|-----|--------|
| `ff` | Find files |
| `fg` | Live grep (visual: extends selection to match) |
| `fw` | Grep word (visual: extends selection to match) |
| `fb` | Buffer switcher |
| `fr` | Resume last search |
| `fh` | Help tags |
| `fc` | Command palette |
| `fo` | Recent files |
| `fG` | Git files |


