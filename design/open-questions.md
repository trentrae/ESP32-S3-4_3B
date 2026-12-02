# Open questions

The mockups had to show *something* in every slot. These are the places where the something was a guess. Each needs an answer from the existing config or from Trent before that part of the UI is final — none of them blocks starting work.

## Inventory

1. **How many door and window sensors are there?** The mockups show four on `page_doors` in a 2 × 2 grid: Front Door, Back Door, Garage, Deck Slider. Five to eight need a scrolling list or a smaller card; more than eight needs grouping.
2. **How many light groups?** The mockups show six in a 3 × 2 grid: Kitchen, Living Room, Porch, Deck, Hallway, Loft. Seven or more needs scrolling; three or fewer should use bigger cards rather than leaving a hole.
3. **Are all the lights dimmable?** Every card in the mockup has a brightness track. A non-dimmable light needs a variant with just the toggle.
4. **What are the twelve zones?** The Home sub-line says "All 12 zones clear". That number should come from the config, and the count of *zones* may not equal the count of door cards.

## Thresholds and timings

5. **Propane reorder threshold.** The mockups use 25 %, with the tile turning amber at 35 %. Both numbers are invented. What does the supplier actually want?
6. **Exit and entry delays.** 30 s Stay, 60 s Away, instant Night, 45 s entry. All plausible, none confirmed.
7. **Lockout.** Three attempts then five minutes. Confirm, and confirm whether a lockout should notify anything.
8. **Sensor staleness windows.** 15 minutes for battery sensors, 2 for wired. These drive the entire unknown state, so they matter more than they look.

## Behaviour not yet designed

9. **Idle and sleep.** Does the panel dim, sleep, or stay lit? The design assumes it returns to Home after 60 s and dims with the theme, but a true sleep/wake state is not drawn and probably should be.
10. **Entry delay and alarm screens.** `page_entry_delay` and `page_triggered` are specified in `screens.md` as variants of the exit-delay layout, but no mockup exists. Worth drawing before building, since the alarm screen is the one nobody will see until it matters.
11. **Settings.** The header has a gear. Nothing behind it is designed. Minimum contents: theme mode (Auto / Always day / Always night), backlight, timers, Wi-Fi status, firmware version.
12. **Night mode zones.** "Perimeter plus downstairs motion" assumes the house has an upstairs and that motion sensors are grouped by floor. Confirm the grouping exists.

## Things the mockups took a position on

These are decisions rather than questions, but they are the ones most likely to be argued with, so they are worth surfacing early:

- **`SECURITY` tab opens the arming flow, not a status page.** There is no separate security screen — Home already shows the state, so the tab goes where the action is.
- **No Enter key on the keypad.** The code commits on the sixth digit. This assumes a fixed-length code.
- **The tab bar disappears during arming.** Deliberate. If this turns out to frustrate rather than focus, the fix is to keep the bar and add a confirmation on leaving, not to do both.
- **Bypass is automatic, then reported.** Arming with a faulted zone succeeds and names what it bypassed, rather than refusing. The opposite choice is defensible; it just has to be made once.
