# Coding — LSP, Completion, Formatting

> **Important**: LSP features need a proper `.lua` file. Open the companion
> sample files in `demos/examples/` to follow along:
> - `demos/examples/lsp_demo.lua` — LSP hover, definition, references, rename
>
> This document explains the features; the `.lua` files let you try them live.
> **More samples**: `demos/examples/impl.h` + `impl.c` (implementation jumps, code
> actions) and `demos/examples/diagnostics-demo.lua` (`:DiagDemo`).

> Press `<Space>` — mini.clue shows `<Leader>l` = `+Language` and `<Leader>t` = `+Toggle`.

---

## 1. LSP — Language Server Protocol

Your config comes with `lua_ls` (Lua), `tinymist` (Typst), `marksman` (Markdown),
`vtsls` (TypeScript), `ruff` (Python), `rust_analyzer` (Rust), `bashls` (Bash),
`clangd` (C/C++), `ty` (Ty), `superhtml` (HTML), `oxlint` (JS/TS linting), and more.
Mason installs everything except `clangd`, `rust_analyzer` and `ty`, which come from the
system toolchain (clangd lives in `/usr/lib/llvm/<ver>/bin`).

### `<Leader>lh` — Hover

Shows type information, documentation, and function signatures for whatever
is under the cursor.

**Try it**: Open `demos/examples/lsp_demo.lua`, place cursor on `setup`,
press `<Leader>lh`. You'll see: `function M.setup(opts: table|nil)`.

<!--DEMO
{
  "name": "coding/lh-hover",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "/^function M.setup<CR>", "pause": 1.5},
    {"keys": "w", "pause": 0.8},
    {"keys": "<Leader>lh", "pause": 3.5},
    {"keys": "<Esc>", "pause": 1.0}
  ],
  "expect": ["M.setup"]
}
-->
![coding/lh-hover](media/coding-lh-hover.gif)

### `<Leader>ls` — Go to Definition

Jump to where the symbol under cursor is defined. Works across files.

**Try it**: In `lsp_demo.lua`, place cursor on `deepcopy`, press `<Leader>ls`.
You'll jump to the Lua standard library definition.

<!--DEMO
{
  "name": "coding/ls-definition",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "/deepcopy<CR>", "pause": 1.2},
    {"keys": "<Leader>ls", "pause": 3.5}
  ],
  "expect": ["deepcopy"]
}
-->
![coding/ls-definition](media/coding-ls-definition.gif)

### `<Leader>lR` — Find References

Find every location that references the symbol under cursor.

**Try it**: In `lsp_demo.lua`, place cursor on `M.options`, press `<Leader>lR`.
A quickfix list shows every read/write of that field.

<!--DEMO
{
  "name": "coding/lR-references",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "/M.options<CR>", "pause": 1.2},
    {"keys": "<Leader>lR", "pause": 3.5},
    {"keys": "<Esc>", "pause": 1.0}
  ],
  "expect": ["options"]
}
-->
![coding/lR-references](media/coding-lR-references.gif)

### `<Leader>lr` — Rename

Rename a symbol across the entire project. All references update automatically.

**Try it**: In `lsp_demo.lua`, place cursor on `defaults`, press `<Leader>lr`,
type `cfg`. Every reference to `defaults` updates in every file.

<!--DEMO
{
  "name": "coding/lr-rename",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "/M.options<CR>", "pause": 4.5},
    {"keys": "<Leader>lr", "pause": 2.0},
    {"keys": "cfg", "pause": 1.2},
    {"keys": "<CR>", "pause": 3.0, "desc": "every reference updates"}
  ],
  "expect": ["cfg"]
}
-->
![coding/lr-rename](media/coding-lr-rename.gif)

### `<Leader>la` — Code Actions

Context-aware actions offered by whatever server is attached: extract a
function or variable (clangd), organise imports and apply ruff's fixes (Python),
add a missing import, silence one diagnostic.

**Try it**: Open `demos/examples/actions_demo.py` — its imports are unsorted and
one is unused — put the cursor on `import os` and press `<Leader>la`. Ruff offers
*Organize imports*, *Disable for this line* and *Fix all auto-fixable problems*;
picking one rewrites the file in place.

<!--DEMO
{
  "name": "coding/la-actions",
  "file": "demos/examples/actions_demo.py",
  "steps": [
    {"keys": "/^import os<CR>", "pause": 4.0},
    {"keys": "<Leader>la", "pause": 2.5, "desc": "ruff offers four actions"},
    {"keys": "4", "pause": 0.5, "desc": "choose 'Organize imports'"},
    {"keys": "<CR>", "pause": 3.0, "desc": "the imports get rewritten"}
  ],
  "expect": ["Organize imports", "Fix all auto-fixable"]
}
-->
![coding/la-actions](media/coding-la-actions.gif)

### `<Leader>ld` — Diagnostic Popup

Shows the full diagnostic message for the error/warning under cursor.

<!--DEMO
{
  "name": "coding/ld-diagnostic",
  "file": "demos/examples/diagnostics-demo.lua",
  "steps": [
    {"keys": ":DiagDemo<CR>", "pause": 2.5},
    {"keys": "/x.field<CR>", "pause": 1.5},
    {"keys": "<Leader>ld", "pause": 3.0},
    {"keys": "<Esc>", "pause": 1.0}
  ],
  "expect": ["x.field"]
}
-->
![coding/ld-diagnostic](media/coding-ld-diagnostic.gif)

### `<Leader>li` — Go to Implementation

Jump from an interface or abstract method to the code that implements it.
Lua has no interfaces, so this matters in TypeScript, Java, C++ and friends.

**Try it**: Open `demos/examples/impl_demo.ts`, put the cursor on the `Greeter`
type in `welcome(g: Greeter)` and press `<Leader>li` — you land on the
`class EnglishGreeter implements Greeter`.

<!--DEMO
{
  "name": "coding/li-impl",
  "file": "demos/examples/impl_demo.ts",
  "steps": [
    {"keys": "/welcome(g: Greeter<CR>", "pause": 4.5},
    {"keys": "fG", "pause": 0.8, "desc": "cursor on the interface type"},
    {"keys": "<Leader>li", "pause": 3.0, "desc": "jump to an implementing class"}
  ],
  "expect": ["class EnglishGreeter"]
}
-->
![coding/li-impl](media/coding-li-impl.gif)

---

## 2. Completion — `<Tab>` / `<S-Tab>` / `<CR>`

Completion triggers automatically as you type. Uses `mini.completion`
with LSP as the source.

| Key | Context | Action |
|-----|---------|--------|
| `<Tab>` | Completion menu open | Select next item |
| `<S-Tab>` | Completion menu open | Select previous item |
| `<CR>` | Completion menu open | Accept selected item |

**Try it**: In `lsp_demo.lua`, go to the end of the file and type `M.` —
the completion menu appears with all fields of `M`. Use `<Tab>` / `<S-Tab>`
to browse, `<CR>` to select.

<!--DEMO
{
  "name": "coding/completion",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "G", "pause": 0.8},
    {"keys": "oM.", "pause": 2.8, "desc": "the completion menu opens on M."},
    {"keys": "<C-n>", "pause": 1.2},
    {"keys": "<CR>", "pause": 2.0}
  ],
  "expect": ["M.options"]
}
-->
![coding/completion](media/coding-completion.gif)

---

## 3. Autoformatting — conform.nvim

Formatting runs automatically on save. Conform uses the configured formatters
per filetype: `lua_ls` (Lua, via LSP fallback), `ruff_format` + `ruff_organize_imports`
(Python), `prettierd` (web), `rustfmt` (Rust). C/C++ are deliberately absent because I work on old repos that don't enforce them.

### `<Leader>tf` / `<Leader>tF` — Toggle Formatting

| Key | Scope |
|-----|-------|
| `<Leader>tf` | Toggle autoformat for **current buffer** |
| `<Leader>tF` | Toggle autoformat **globally** |

**Try it**: Press `<Leader>tf` to disable formatting in this buffer.
Make some messy indentation, save — it stays. Press `<Leader>tf` again
to re-enable, save — it snaps back.

<!--DEMO
{
  "name": "coding/tf-format",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "<Leader>tf", "pause": 2.0},
    {"keys": "<Leader>tf", "pause": 2.0}
  ]
}
-->
![coding/tf-format](media/coding-tf-format.gif)

---

## 4. Auto-pairs — `mini.pairs`

Brackets, quotes, and parentheses auto-close. Press `<BS>` inside an
empty pair to delete both characters.

**Try it**: In any Lua buffer, type `local x = {` — the `}` auto-closes.
Press `<BS>` inside the empty braces to delete both at once.

<!--DEMO
{
  "name": "coding/pairs",
  "file": "demos/examples/lsp_demo.lua",
  "steps": [
    {"keys": "Go", "pause": 1.0},
    {"keys": "func(", "pause": 1.5},
    {"keys": "<BS>", "pause": 1.2},
    {"keys": "<BS>", "pause": 1.2}
  ],
  "expect": ["func()"]
}
-->
![coding/pairs](media/coding-pairs.gif)

---

## Quick Reference

### LSP (`<Leader>l`)

| Key | Action |
|-----|--------|
| `lh` | Hover (type info) |
| `ls` | Go to definition |
| `lR` | Find references |
| `lr` | Rename |
| `la` | Code actions |
| `ld` | Diagnostic popup |
| `li` | Go to implementation |

### Completion

| Key | Action |
|-----|--------|
| `<Tab>` | Next completion item |
| `<S-Tab>` | Previous completion item |
| `<CR>` | Accept completion |

### Formatting (`<Leader>t`)

| Key | Action |
|-----|--------|
| `tf` | Toggle autoformat (buffer) |
| `tF` | Toggle autoformat (global) |
