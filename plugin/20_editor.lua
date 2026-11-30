---20_editor — editing helpers: text objects, code-block editing, flash
---navigation, auto-formatting, and surround.

local now, later = Config.now, Config.later

-- Brief yank highlight
Config.new_autocmd('TextYankPost', nil, function()
  vim.hl.on_yank { higroup = 'IncSearch', timeout = 150 }
end, 'Highlight yanked text')

-- Some filetype plugins enable two annoying comment behaviours that we
-- strip back on every FileType event:
--   c  When typing a comment that hits the text-width limit, Vim automatically
--      breaks it onto a new line and inserts a comment prefix — noisy when
--      you're still writing the sentence.
--   o  Pressing 'o' or <Enter> on a comment line copies the comment prefix
--      to the new line — annoying when you want a blank line after a comment.
Config.new_autocmd('FileType', nil, function()
  vim.cmd 'setlocal formatoptions-=c formatoptions-=o'
end, 'Disable comment auto-wrap')

-- C: K opens the man page for the word under the cursor. Requires man-pages.
Config.new_autocmd('FileType', { 'c', 'cpp' }, function(args)
  vim.bo[args.buf].keywordprg = ':Man'
end, 'C: man page on K')

-- 1. Mini editing tools ----------------------------------------------------
later(function()
  require('mini.pairs').setup { modes = { command = true } }
  require('mini.comment').setup()

  -- mini.keymap bindings (Tab/CR/BS in insert mode) are in 02_keymaps.lua
end)

-- Inline hex color preview
now(function()
  vim.pack.add { 'https://github.com/catgoose/nvim-colorizer.lua' }
end)

---Configure and attach colorizer to the current buffer.
---Called both on first install (via on_packchanged) and on subsequent
---startups (via Config.later).
local function setup_colorizer()
  require('colorizer').setup {
    filetypes = { '*' },
    user_default_options = { mode = 'background' },
  }
  vim.cmd 'ColorizerAttachToBuffer'
end

-- Already installed: set up now; first install: set up when PackChanged fires
Config.later(function()
  if pcall(require, 'colorizer') then
    setup_colorizer()
  end
end)
Config.on_packchanged('nvim-colorizer.lua', { 'install' }, setup_colorizer, 'Setup colorizer on first install')

-- Treesitter text objects (af, if, ac, etc.)
Config.new_autocmd('FileType', nil, function()
  local ok, ts_textobjects = pcall(require, 'nvim-treesitter-textobjects')
  if not ok then
    return
  end

  ts_textobjects.setup {
    select = { lookahead = true, selection_modes = { ['@function.outer'] = 'V', ['@class.outer'] = 'V' } },
  }

  local select = require 'nvim-treesitter-textobjects.select'

  -- Treesitter textobject keymaps:  a<key> selects the outer region,
  -- i<key> selects the inner region (excluding delimiters).
  -- Works in visual (x) and operator-pending (o) modes.
  local textobjects = {
    -- functions
    { 'af', '@function.outer' },
    { 'if', '@function.inner' },
    -- classes
    { 'ac', '@class.outer' },
    { 'ic', '@class.inner' },
    -- parameters
    { 'aa', '@parameter.outer' },
    { 'ia', '@parameter.inner' },
    -- conditionals (if/else/etc.)
    { 'ai', '@conditional.outer' },
    { 'ii', '@conditional.inner' },
    -- loops
    { 'al', '@loop.outer' },
    { 'il', '@loop.inner' },
    -- blocks (any {})
    { 'ab', '@block.outer' },
    { 'ib', '@block.inner' },
    -- call expressions
    { 'aC', '@call.outer' },
    { 'iC', '@call.inner' },
  }

  for _, entry in ipairs(textobjects) do
    vim.keymap.set({ 'x', 'o' }, entry[1], function()
      select.select_textobject(entry[2], 'textobjects')
    end, { desc = 'Select ' .. entry[2], buffer = true })
  end
end, 'Treesitter text objects')

-- 2. Flash.nvim — fast jump navigation -----------------------------------
-- Keymaps and setup are in 02_keymaps.lua
later(function()
  vim.pack.add { 'https://github.com/folke/flash.nvim' }
end)

-- 3. Conform.nvim — auto-formatting --------------------------------------
later(function()
  vim.pack.add { 'https://github.com/stevearc/conform.nvim' }

  -- Python is formatted and import-sorted by ruff only, using the same
  -- project-local binary as the LSP (see lua/local/ruff.lua). Do NOT add
  -- standalone isort/black here: their defaults (line-length, wrap style)
  -- drift from ruff's and fight the ruff LSP's I001 diagnostic.
  local ruff = require 'local.ruff'

  require('conform').setup {
    notify_on_error = false,
    default_format_opts = {
      lsp_format = 'fallback',
    },
    format_on_save = function(bufnr)
      if vim.g.disable_autoformat or vim.b[bufnr].disable_autoformat then
        return
      end
      return { timeout_ms = 500, lsp_fallback = true }
    end,
    formatters_by_ft = {
      python = { 'ruff_format', 'ruff_organize_imports' },
      html = { 'prettierd' },
      javascript = { 'prettierd' },
      typescript = { 'prettierd' },
      typescriptreact = { 'prettierd' },
      javascriptreact = { 'prettierd' },
      css = { 'prettierd' },
      rust = { 'rustfmt', 'rust_analyzer' },
    },
    formatters = {
      ruff_format = {
        command = function(_, ctx)
          return ruff.bin(ctx.dirname)
        end,
      },
      ruff_organize_imports = {
        command = function(_, ctx)
          return ruff.bin(ctx.dirname)
        end,
      },
    },
  }

  -- Conform Commands
  vim.api.nvim_create_user_command('ConformDisable', function(args)
    if args.bang then
      vim.b.disable_autoformat = true
    else
      vim.g.disable_autoformat = true
    end
  end, { desc = 'Disable autoformat-on-save', bang = true })

  vim.api.nvim_create_user_command('ConformEnable', function()
    vim.b.disable_autoformat = false
    vim.g.disable_autoformat = false
  end, { desc = 'Re-enable autoformat-on-save' })

  -- Conform toggle keymaps are in 02_keymaps.lua under <Leader>t
end)

-- Wire vim's built-in gq operator to conform.format so `gqq`, `gqip`, etc.
-- trigger the configured formatter instead of doing nothing.
vim.api.nvim_create_autocmd('FileType', {
  pattern = { 'rust', 'python', 'javascript', 'typescript', 'css', 'html' },
  callback = function(args)
    vim.bo[args.buf].formatexpr = "v:lua.require'conform'.formatexpr()"
  end,
})

-- 4. Nvim-surround — add/change/delete surrounding pairs -----------------
later(function()
  vim.pack.add { 'https://github.com/kylechui/nvim-surround' }
end)
