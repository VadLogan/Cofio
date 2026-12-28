# macOS apps

- **A window list holds more than windows the user sees.** Full-screen browsers add wide strips over the page, some over 100 pt tall, and there are helper and transparent windows. Don't take the first one under the pointer. (3 bugs)
- **An app's sound can come from a helper process without a window,** and a web app's from its browser's helper. Window-based capture filters miss it. (3 bugs)
- **Keep gaps when you write several live audio tracks.** Buffers appended back to back drop silence, and the tracks drift apart. (bug)
- **`.help` tooltips don't show in a non-activating panel of a menu bar app,** because another app stays active. (bug)
- **A normal window opens on the desktop Space, not over a full-screen app.** Set its collection behaviour. (bug)
- **An event tap also gets clicks meant for your own panels.** Let those through, and test each panel while it lies over the target. (2 bugs)
- **Sign development builds with a stable identity.** With ad hoc signing each rebuild loses the granted permissions. (bug)
- **Test light and dark over light and dark backgrounds.** A dark bar vanished over a dark Dock. (bug)
