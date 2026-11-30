-- In a "shot" div, each list item [text]{side=left x=7 y=17} becomes a callout.
-- x and y are the target point, in percent of the image. The text sits beside the image at the same y.
-- With ty, the text sits at ty, and the line turns 90 degrees at x to go to the target.
function Div(div)
  if not div.classes:includes("shot") then return nil end
  local out = {}
  for _, block in ipairs(div.content) do
    if block.t == "BulletList" or block.t == "OrderedList" then
      for _, item in ipairs(block.content) do
        pandoc.walk_block(pandoc.Div(item), { Span = function(span)
          local a = span.attributes
          local html = pandoc.write(pandoc.Pandoc({ pandoc.Plain(span.content) }), "html")
          table.insert(out, pandoc.RawBlock("html", string.format(
            '<div class="callout %s" style="--x:%s;--y:%s;--ty:%s"><span>%s</span><i class="lines"></i></div>',
            a.side or "left", a.x or "50", a.y or "50", a.ty or a.y or "50", html)))
        end })
      end
    else
      table.insert(out, block)
    end
  end
  div.content = out
  return div
end
