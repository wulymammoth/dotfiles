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
rex.bind("ctrl+b>n", "client.tab.next") -- next window
rex.bind("ctrl+b>p", "client.tab.previous") -- previous window
rex.bind("ctrl+b>z", "pane.zoom") -- zoom pane
rex.bind("ctrl+b>x", "pane.close") -- kill pane

-- Pickers
rex.bind("ctrl+b>s", "session.switch") -- search sessions (also cmd+k)
-- Go to Anything needs Settings > Developer > Developer Mode and
-- Experimental Features > New quick switcher on Rex 1.0.0; without them
-- this key (and cmd+p) does nothing.
rex.bind("ctrl+b>w", "pane.go_to") -- search tabs, panes and sessions (also cmd+p)

-- Press ctrl+b twice to send one ctrl+b through (tmux inside Rex, Neovim page up)
rex.bind("ctrl+b>ctrl+b", "pane.send_key", { key = "ctrl+b" })
