# General: every language

## Build and review
- **Check the result of an operation that hides or removes something, on the output itself.** A blur returned an empty picture for 6% of sizes and secrets stayed readable, with no error. (recorder-ai B-053)
- **Resolve the parent folder when a path doesn't exist yet, before you decide it is inside an allowed folder.** Resolving links leaves a missing file's path unchanged, so a link leads out unnoticed. (recorder-ai B-063)
- **When you search upwards for a project root, continue sensibly if the match is one you refuse.** A repo in the home folder hid every folder below it. (recorder-ai B-060)
- **Compare measured lengths, times and sizes with a tolerance the format explains.** Audio and video of one file end at different moments, and an exact check refused good results at random. (recorder-ai B-054)
- **Tie data drawn over something to that thing, not to a position.** Marks stayed in place after switching, scrolling and dragging: four bugs with one cause. (recorder-ai B-028, B-049, B-066, B-068)
- **Show the user every option that changes what they approve.** An approval card left out that the command ran without protection. (recorder-ai B-062)
- **Treat output from a library's default handlers as reachable by untrusted text.** A terminal component answered clipboard requests by default. (recorder-ai B-061)
- **When you fix a bug in one path, look for the same code in the sibling paths.** Transcripts were fixed for one kind of file and stayed wrong for the other. (recorder-ai B-034)
- **One name for one setting across components.** Two parts read the same folder from differently named variables. (recorder-ai B-010)
- **After changing what data looks like, change every text that describes it,** tool descriptions and help included. (recorder-ai B-046)

## Test
- **Test calculations with many random sizes, not only the ones in the design.** (recorder-ai B-053)
- **Try odd real cases:** nothing found, one item, many alike, a filter with no match. Messages were wrong in exactly these. (recorder-ai B-055, B-056, B-059)
- **Do the action, then change the surroundings:** switch, scroll, resize, go full screen, come back. (recorder-ai B-049, B-064, B-066)
- **Leave nothing behind.** Tests that create settings under new names each run fill the user's folders. (recorder-ai B-057)
- **Expected errors in a green test run need silencing or a note,** or the run looks failed. (recorder-ai B-012)
- **CI has to build with the same major toolchain as development.** It was red for weeks and hid real failures. (recorder-ai B-023, B-067)
