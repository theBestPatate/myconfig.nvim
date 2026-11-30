local M = {}

function M.setup(opts)
  opts = opts or {}
  M.config = vim.tbl_deep_extend('force', M.defaults, opts)
end

function M.defaults()
  return {
    timeout = 1000,
    retries = 3,
  }
end

local function internal_helper(a, b, c)
  if a > b then
    return a
  elseif a == b then
    return c
  else
    return b
  end
end

for i = 1, 10 do
  local v = internal_helper(i, i + 1, i * 2)
  if v > 5 then
    print(v)
  end
end

return M
