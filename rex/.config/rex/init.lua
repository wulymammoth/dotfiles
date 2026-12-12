-- Rex configuration: https://www.superlogical.com/rex/docs/customize/config
--
-- tmux-style bindings on the ctrl+b prefix, ported from tmux/.tmux.conf plus
-- the tmux defaults in daily use. These apply only inside Rex windows; tmux
-- running in Ghostty keeps its own ctrl+b prefix untouched.

-- Splits and tabs (from tmux/.tmux.conf)
rex.bind("ctrl+b>shift+5", "pane.split", { direction = "right" }) -- %
rex.bind("ctrl+b>shift+\\", "pane.split", { direction = "right" }) -- |
rex.bind("ctrl+b>shift+'", "pane.split", { direction = "down" }) -- "
rex.bind("ctrl+b>-", "pane.split", { direction = "down" }) -- -
rex.bind("ctrl+b>c", "client.tab.new") -- c

-- tmux defaults
rex.bind("ctrl+b>left", "pane.focus", { direction = "left" }) -- select-pane -L
rex.bind("ctrl+b>right", "pane.focus", { direction = "right" }) -- select-pane -R
rex.bind("ctrl+b>up", "pane.focus", { direction = "up" }) -- select-pane -U
rex.bind("ctrl+b>down", "pane.focus", { direction = "down" }) -- select-pane -D
rex.bind("ctrl+b>n", "client.tab.next") -- next window
rex.bind("ctrl+b>p", "client.tab.previous") -- previous window
rex.bind("ctrl+b>z", "pane.zoom") -- zoom pane
rex.bind("ctrl+b>x", "pane.close") -- kill pane

-- Last pane / last tab (tmux's ; and l), built on the server's focus history.
-- focus_history.reverse jumps back to the previously focused block; calling it
-- again returns to where you were, so each key toggles between two places.
local function active_window()
  local view, err = rex.session.view{}
  if err ~= nil then error(err, 0) end
  return view.active_window_id
end

rex.action{
  name = "last_pane",
  title = "Focus Last Pane",
  category = "Pane",
  description = "Go back to the previously focused pane in this tab, like tmux's last-pane.",
  keywords = "last pane previous recent toggle tmux",
  run = function(ctx)
    local _, err = rex.call("focus_history.reverse", { window_id = active_window() })
    if err ~= nil then error(err, 0) end
  end,
}

rex.action{
  name = "last_tab",
  title = "Show Last Tab",
  category = "Tab",
  description = "Go back to the previously focused tab in this session, like tmux's last-window.",
  keywords = "last tab window previous recent toggle tmux",
  run = function(ctx)
    local r, err = rex.call("focus_history.reverse", {
      session_id = ctx.session_id,
      not_window_id = active_window(),
    })
    if err ~= nil then error(err, 0) end
    -- Rex for Mac 1.0.0 doesn't follow server-side active-window changes, so
    -- also ask the app itself to show the tab the history pointed at.
    if r and r.reversed then
      rex.client.queue("session.select", { session_id = r.session_id, window_id = r.window_id })
    end
  end,
}

rex.action{
  name = "last_session",
  title = "Switch to Last Session",
  category = "Session",
  description = "Go back to the previously focused session, like tmux's switch-client -l.",
  keywords = "last session previous recent toggle tmux switch-client",
  run = function(ctx)
    local r, err = rex.call("focus_history.reverse", { not_session_id = ctx.session_id })
    if err ~= nil then error(err, 0) end
    -- As with last_tab, ask the app to show the session the history pointed at.
    if r and r.reversed then
      rex.client.queue("session.select", { session_id = r.session_id, window_id = r.window_id })
    end
  end,
}

rex.bind("ctrl+b>;", "last_pane") -- last pane
rex.bind("ctrl+b>l", "last_tab") -- last window
rex.bind("ctrl+b>shift+l", "last_session") -- last session (tmux's L)

-- Pickers
rex.bind("ctrl+b>s", "session.switch") -- search sessions (also cmd+k)
-- Go to Anything needs Settings > Developer > Developer Mode and
-- Experimental Features > New quick switcher on Rex 1.0.0; without them
-- this key (and cmd+p) does nothing.
rex.bind("ctrl+b>w", "pane.go_to") -- search tabs, panes and sessions (also cmd+p)
rex.bind("ctrl+b>t", "client.sidebar.filter.focus") -- type to filter the sidebar's tabs

-- Shell-style next/previous row in an open picker (cmd+k, shift+cmd+p, cmd+p).
-- client.list.next/previous are Bleeding Edge: they need the snapshot update
-- channel (Rex 1.0.1-snapshot.2375+). Rex 1.0.0 warns "unknown action" here.
-- Rex runs the first available binding on a key, and a later bind sits above
-- an earlier one, so the send_key fallbacks below keep ctrl+n/ctrl+p reaching
-- the shell (history next/previous) when no picker is open.
rex.bind("ctrl+n", "pane.send_key", { key = "ctrl+n" })
rex.bind("ctrl+p", "pane.send_key", { key = "ctrl+p" })
rex.bind("ctrl+n", "client.list.next")
rex.bind("ctrl+p", "client.list.previous")

-- Press ctrl+b twice to send one ctrl+b through (tmux inside Rex, Neovim page up)
rex.bind("ctrl+b>ctrl+b", "pane.send_key", { key = "ctrl+b" })
