-- HTML only: put each table in a scrolling box so a narrow page never scrolls sideways.
-- A wrapper keeps the native table element, and with it the screen-reader semantics.
function Table(tbl)
  if FORMAT:match("html") then
    return pandoc.Div({tbl}, pandoc.Attr("", {"table-scroll"}))
  end
end
