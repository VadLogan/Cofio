# Swift and SwiftUI

- **Treat concurrency warnings as errors:** main-actor members used from nonisolated code, also in `setUp` and `tearDown` of tests. (bug)
- **Don't put closures into the SwiftUI environment.** They never compare as equal, so every view that reads them may redraw on each update. (bug)
- **Keep work out of drag and event handlers:** update only what changed. Remapping a whole drawing on every event made it lag. (bug)
- **Check whether a library method is `open` or only `public` before you plan to override it.** `public` can't be overridden outside its module. (bug)
- **`resolvingSymlinksInPath` leaves a path that doesn't exist unchanged.** Resolve its nearest existing parent. (bug)
- **Give Core Image and other image filters' output a check for empty pixels.** A blur can return a transparent picture without an error. (bug)
- **Give `UserDefaults(suiteName:)` in tests a path in the temporary folder and delete it in `tearDown`.** New names each run stay in Preferences for good. (bug)
- **Render each window and view in a test at least once.** A system component crashed on opening in a new OS version. (bug)
