# Swift and SwiftUI

- **Treat concurrency warnings as errors:** main-actor members used from nonisolated code, also in `setUp` and `tearDown` of tests. (recorder-ai B-035)
- **Don't put closures into the SwiftUI environment.** They never compare as equal, so every view that reads them may redraw on each update. (recorder-ai B-015)
- **Keep work out of drag and event handlers:** update only what changed. Remapping a whole drawing on every event made it lag. (recorder-ai B-039)
- **Check whether a library method is `open` or only `public` before you plan to override it.** `public` can't be overridden outside its module. (recorder-ai B-061)
- **`resolvingSymlinksInPath` leaves a path that doesn't exist unchanged.** Resolve its nearest existing parent. (recorder-ai B-063)
- **Give Core Image and other image filters' output a check for empty pixels.** A blur can return a transparent picture without an error. (recorder-ai B-053)
- **Give `UserDefaults(suiteName:)` in tests a path in the temporary folder and delete it in `tearDown`.** New names each run stay in Preferences for good. (recorder-ai B-057)
- **Render each window and view in a test at least once.** A system component crashed on opening in a new OS version. (recorder-ai B-007)
