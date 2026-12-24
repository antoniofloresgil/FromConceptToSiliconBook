-- Permit line breaks in inline identifiers without changing their text.
function Code(el)
  if not FORMAT:match("latex") or #el.text <= 12 or el.text:find("[^\032-\126]") then return nil end
  local parts, piece = {}, ""
  for i = 1, #el.text do
    local c = el.text:sub(i, i)
    piece = piece .. c
    if #piece >= 16 or (#piece >= 4 and c:find("[/_%.%-=:,]")) then parts[#parts + 1] = piece; piece = "" end
  end
  if piece ~= "" then parts[#parts + 1] = piece end
  local result = pandoc.List()
  for n, text in ipairs(parts) do
    if n > 1 then result:insert(pandoc.RawInline("latex", "\\allowbreak{}")) end
    result:insert(pandoc.Code(text, pandoc.Attr(n == 1 and el.identifier or "", el.classes, el.attributes)))
  end
  return result
end
