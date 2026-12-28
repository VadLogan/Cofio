# General: every language

## Build and review
- **Check the result of an operation that hides or removes something, on the output itself.** A blur returned an empty picture for 6% of sizes and secrets stayed readable, with no error. (bug)
- **Resolve the parent folder when a path doesn't exist yet, before you decide it is inside an allowed folder.** Resolving links leaves a missing file's path unchanged, so a link leads out unnoticed. (bug)
- **When you search upwards for a project root, continue sensibly if the match is one you refuse.** A repo in the home folder hid every folder below it. (bug)
- **Compare measured lengths, times and sizes with a tolerance the format explains.** Audio and video of one file end at different moments, and an exact check refused good results at random. (bug)
- **Tie data drawn over something to that thing, not to a position.** Marks stayed in place after switching, scrolling and dragging, all with one cause. (4 bugs)
- **Show the user every option that changes what they approve.** An approval card left out that the command ran without protection. (bug)
- **Treat output from a library's default handlers as reachable by untrusted text.** A terminal component answered clipboard requests by default. (bug)
- **When you fix a bug in one path, look for the same code in the sibling paths.** The output was fixed for one kind of file and stayed wrong for the other. (bug)
- **One name for one setting across components.** Two parts read the same folder from differently named variables. (bug)
- **After changing what data looks like, change every text that describes it,** tool descriptions and help included. (bug)

## Test
- **Test calculations with many random sizes, not only the ones in the design.** (bug)
- **Try odd real cases:** nothing found, one item, many alike, a filter with no match. Messages were wrong in exactly these. (3 bugs)
- **Do the action, then change the surroundings:** switch, scroll, resize, go full screen, come back. (3 bugs)
- **Leave nothing behind.** Tests that create settings under new names each run fill the user's folders. (bug)
- **Expected errors in a green test run need silencing or a note,** or the run looks failed. (bug)
- **CI has to build with the same major toolchain as development.** It was red for weeks and hid real failures. (2 bugs)
