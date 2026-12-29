# Working on MMMulti

## Test files

Test output once grew past 300 GB. These rules apply to every addition or fix:

- **Passing test:** delete its logs, pictures and save states. Keep only a
  short text result.
- **Failing test:** keep its files until the problem is fixed, then delete them.
- **Full port checks** (`tools/port_checks.py`, about 25 GB for all six games):
  run them only for games whose code changed. Once a new run has been compared
  and is good, delete the run it replaces, so there is only ever one full set.
- **Test builds:** delete temporary copies of the program when the work is done.
- **At the end:** say how much space the work left behind.

Delete only files your own work made. Ask before deleting anything else, and
never touch `build/play`, saves or settings.
