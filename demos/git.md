# Git

> Open this file in Neovim, set filetype, and follow along:
> `:set ft=markdown`
>
> **Sample repo**: the demos edit a throwaway clone of `folke/flash.nvim`, so the
> hunks below are real changes to real code.

> Press `<Space>` and wait — mini.clue shows `<Leader>g` = `+Git`.

---

## 1. mini.diff — Gutter Signs & Hunk Navigation

`mini.diff` shows signs in the sign column for added, changed, and deleted lines.

### What Are Hunks?

A **hunk** is a contiguous block of changed lines in a file — the same thing you
see in `git diff` output. If you edited 3 separate functions in a file, you have
3 hunks. mini.diff lets you jump between them instantly.

```
  10  def unchanged_function():         ← unchanged code
  11      pass
+ 12  def newly_added():                ┐
+ 13      return "hello"                │ hunk #1 (addition)
  14                                    ┘
~ 15  def modified_function():          ┐
~ 16      old_name = "x"                 │ hunk #2 (modification)
+ 17      new_name = "y"                 │
  18                                    ┘
_ 19  def old_function():               ┐
_ 20      pass                           │ hunk #3 (deletion)
  21                                    ┘
  22  def other_unchanged():            ← unchanged code
```

### `]` / `[` — Jump To Any Target

| Key | Action |
|-----|--------|
| `]` | Label every jump target and jump to the one you type, walking forward |
| `[` | Same, walking backward |
| `<CR>` | Nearest target in the walk direction |
| `<Esc>` | Cancel |

The overlay labels `mini.diff` hunks, diagnostics, quickfix entries and
location-list items — each on a virtual line above the target. The nearest
target of each kind takes that kind's letter (`h` hunk, `d` diagnostic, `q`
quickfix, `l` location list), so `]h` walks the hunks one press at a time and
`[h` walks them back, wrapping at the ends of the file. Every other target takes
a letter from the pool. Nothing is searched: the targets come from state Neovim
already holds.

The `]x` and `[x` motions it replaces (`]h` `]H` `[h` `[H`, `]d` `]D`, ...) are
gone on purpose — while any `]`- or `[`-prefixed mapping exists, Vim waits
`timeoutlen` on the bare key before the overlay opens.

**Why this is useful**: Instead of scrolling through a long file hunting for
your edits, `]` then `h` takes you straight to each change in order. Before
committing, quickly review every hunk with `]h` `]h` `]h` — you'll never miss a
stray edit or debug print again.

<!--DEMO
{
  "name": "git/hunks",
  "file": "lua/flash/init.lua",
  "cwd": "work/gitdemo",
  "prep": [
    "test -d work/gitdemo || git clone -q --depth 1 https://github.com/folke/flash.nvim work/gitdemo",
    "sed -i '1i -- edited by the demo' work/gitdemo/lua/flash/init.lua",
    "sed -i '$a function M.demo_extra() return 1 end' work/gitdemo/lua/flash/init.lua"
  ],
  "steps": [
    {"keys": "]", "pause": 2.0},
    {"keys": "h", "pause": 2.0},
    {"keys": "]", "pause": 2.0},
    {"keys": "h", "pause": 2.0},
    {"keys": "]", "pause": 2.0},
    {"keys": "h", "pause": 2.0}
  ],
  "expect": ["flash"]
}
-->
![git/hunks](media/git-hunks.gif)

### mini.diff Hunk Actions

| Key | Action |
|-----|--------|
| `<Leader>tg` | Toggle inline diff overlay (`mini.diff`) |

<!--DEMO
{
  "name": "git/overlay",
  "file": "lua/flash/init.lua",
  "cwd": "work/gitdemo",
  "prep": [
    "test -d work/gitdemo || git clone -q --depth 1 https://github.com/folke/flash.nvim work/gitdemo",
    "sed -i '1i -- edited by the demo' work/gitdemo/lua/flash/init.lua",
    "sed -i '$a function M.demo_extra() return 1 end' work/gitdemo/lua/flash/init.lua"
  ],
  "steps": [
    {"keys": "<Leader>tg", "pause": 2.5},
    {"keys": "<Leader>tg", "pause": 1.8}
  ],
  "expect": ["flash"]
}
-->
![git/overlay](media/git-overlay.gif)

---

## 2. fzf-lua Git Status — `<Leader>fs`

Interactive git status with preview. Shows staged, unstaged, and untracked files.

Press `<Leader>fs` to open.

| Action | Key |
|--------|-----|
| Stage / unstage toggle | `<Tab>` |
| Open file | `<CR>` |
| Close | `<Esc>` |

<!--DEMO
{
  "name": "git/fs",
  "file": "lua/flash/init.lua",
  "cwd": "work/gitdemo",
  "prep": [
    "test -d work/gitdemo || git clone -q --depth 1 https://github.com/folke/flash.nvim work/gitdemo",
    "sed -i '1i -- edited by the demo' work/gitdemo/lua/flash/init.lua",
    "sed -i '$a function M.demo_extra() return 1 end' work/gitdemo/lua/flash/init.lua"
  ],
  "steps": [
    {"keys": "<Leader>fs", "pause": 3.0},
    {"keys": "<C-n>", "pause": 1.2},
    {"keys": "<Esc>", "pause": 1.0}
  ],
  "expect": ["Git"]
}
-->
![git/fs](media/git-fs.gif)

---

## 3. fzf-lua Git Files — `<Leader>fG`

List all files tracked by Git in the current repository. Useful for jumping to
any file in the project without navigating the directory tree.

Press `<Leader>fG`, type to filter, `<CR>` to open.

<!--DEMO
{
  "name": "git/fG",
  "file": "lua/flash/init.lua",
  "cwd": "work/gitdemo",
  "prep": [
    "test -d work/gitdemo || git clone -q --depth 1 https://github.com/folke/flash.nvim work/gitdemo",
    "sed -i '1i -- edited by the demo' work/gitdemo/lua/flash/init.lua",
    "sed -i '$a function M.demo_extra() return 1 end' work/gitdemo/lua/flash/init.lua"
  ],
  "steps": [
    {"keys": "<Leader>fG", "pause": 2.5},
    {"keys": "plugin", "pause": 2.2},
    {"keys": "<Esc>", "pause": 1.0}
  ],
  "expect": ["Git Files"]
}
-->
![git/fG](media/git-fG.gif)

---

## Quick Reference

| Key | Action |
|-----|--------|
| `]` / `[` | Label every jump target (hunks, diagnostics, quickfix) and jump to one; `]` forward, `[` back |
| `<Leader>tg` | Toggle diff overlay |
| `<Leader>fs` | Git status (fzf-lua, `<Tab>` to stage) |
| `<Leader>fG` | Git-tracked files (fzf-lua) |
