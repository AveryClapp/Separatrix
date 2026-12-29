# D9 · forward-only Lua history

Freeze before timing. The initial D8 totals suggested that returns to old
states account for most of the gain. Use the six consecutive first-parent
revisions ending at 7eb1ed21b7057ab5f1b921f8271eddcf13659737, oldest first.
This convenience interval contains a documentation-only edit and changes
to actual interpreter code. Do not add reversions, synthetic edits or repeats.
Compile the same Lua components as D8, in their upstream versions. Run each
revision's unmodified vararg.lua, utf8.lua and pm.lua scripts, each in a
separate process, in parallel after the build. Require success, identical
binary bytes and matching stdout and stderr across methods per revision.

Use five randomized blocks (seed 2032) with Ninja, Ninja + ccache and a
resident exact-content shortcut over Ninja + ccache. Four build workers.
Run the executable in place, without D8 delivery copies. Cache only the
last valid artifact, verify its on-disk contents on any prospective hit,
and always execute the tests. Input changes force the usual incremental
build. Include lookup, build, artifact reads, parallel test startup,
execution, joining and admission. Exclude source preparation and independent
validation. Capture per-script time, build wall, action logs, process CPU
and input-scan time. Preserve action overlap. Report the median of five
paired total ratios and all block totals with and without cold and docs.
The modified endpoint rules out a direct numerical comparison to D8.
