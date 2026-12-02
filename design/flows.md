# Flows

Two things live here: how a person moves between screens, and the alarm state machine the panel owns. The ESP32 is authoritative for both — Home Assistant, if connected, mirrors state and may issue commands, but it is not the source of truth and the panel must work with the network down.

---

## Navigation

```
                      ┌──────────────────────────────────────┐
                      │            TAB LEVEL                 │
                      │  (tab bar visible, always one tap)   │
                      │                                      │
  ┌───────────────────┤  page_home    page_doors             │
  │                   │  page_lights  page_activity          │
  │                   └───────────┬──────────────────────────┘
  │                               │
  │   tap the doors tile          │  tap SECURITY tab,
  │   ───────────────────►        │  or ARM SYSTEM on home
  │   page_doors                  ▼
  │                   ┌──────────────────────────────────────┐
  │                   │            TASK LEVEL                │
  │                   │  (no tab bar — Cancel is the way out)│
  │                   │                                      │
  │                   │  page_arm_mode                       │
  │                   │        │ pick Stay / Away / Night    │
  │                   │        ▼                             │
  │                   │  page_arm_code                       │
  │                   │        │ sixth digit accepted        │
  │                   │        ▼                             │
  │                   │  page_exit_delay  (skipped for Night)│
  │                   └───────────┬──────────────────────────┘
  │                               │ delay elapses, or Arm now
  └───────────────────────────────┴──► page_home (armed)
```

Rules that make this work:

- **The tab bar is the only navigation at tab level.** No back button, no breadcrumb, no gesture. Five destinations, all one tap from each other.
- **The task level has exactly one exit.** Cancel. Hiding the tab bar is what tells the user they are in the middle of something; putting it back while a countdown runs invites them to wander off mid-arm.
- **Disarm reuses the arming flow's code screen.** From `page_home`, tapping the state hero when armed goes straight to `page_arm_code` in disarm mode, skipping mode selection.
- **Idle returns home.** After 60 s with no touch on any tab screen, return to `page_home`. Do **not** time out at task level — someone standing at the keypad has not finished.
- **Alarm pre-empts everything.** A trigger forces `page_triggered` from any screen, cancels any task in progress and wakes the backlight to full regardless of theme.

### Entry, from the other direction

```
door opens while armed
        │
        ▼
page_entry_delay  ── code correct ──► page_home (disarmed)
        │
        │ delay elapses
        ▼
page_triggered   ── code correct ──► page_home (disarmed)
```

---

## Alarm state machine

States, and the only legal transitions between them:

| State | Enters from | On | Leaves to |
|---|---|---|---|
| `disarmed` | boot, any state on valid code | — | `arming`, `armed_night` |
| `arming` | `disarmed` + mode chosen + code accepted, for Stay and Away | exit timer running | `armed_stay` / `armed_away` on expiry; `disarmed` on Cancel |
| `armed_stay` | `arming` | perimeter only | `pending` on perimeter fault; `disarmed` on code |
| `armed_away` | `arming` | everything | `pending` on any fault; `disarmed` on code |
| `armed_night` | `disarmed` directly — no exit delay | perimeter + downstairs motion | `pending` on fault; `disarmed` on code |
| `pending` | any armed state | entry timer running | `triggered` on expiry; `disarmed` on code |
| `triggered` | `pending`, or instantly from a 24-hour zone | siren, all outputs | `disarmed` on code only |
| `lockout` | `page_arm_code` after N bad codes | keypad dead, state underneath unchanged | previous state after the lockout timer |

`lockout` is a keypad state, not an alarm state — the system stays armed or disarmed underneath it. Model it separately.

### Timers

| Timer | Default | Notes |
|---|---|---|
| exit delay, Stay | 30 s | |
| exit delay, Away | 60 s | |
| exit delay, Night | 0 | arms immediately, no `arming` state |
| entry delay | 45 s | one value for all modes unless you have a reason |
| lockout after | 3 failed codes | mockup says "3 attempts left" on a fresh screen |
| lockout duration | 5 min | |
| idle → home | 60 s | tab level only |

All of these belong in `substitutions:` so they are changed in one place.

### Bypass

Arming with a zone already faulted must not silently succeed or silently fail.

1. On `page_arm_mode`, the bottom row names every zone that will need bypassing. If the list is empty, the row is not rendered.
2. On accepting the code, zones still faulted are bypassed automatically and named on `page_exit_delay` — "Deck Slider bypassed."
3. A bypassed zone that *closes* during the exit delay rejoins the armed set. Say so on the countdown screen when it happens.
4. Bypassed zones are listed on `page_home`'s sub-line while armed: "Armed away. Deck Slider bypassed."

A **stale** sensor — one that has not reported inside its window — is treated as faulted for bypass purposes. This is the Front Door case in the mockups, and it is the whole reason the unknown state exists rather than defaulting to "closed".

---

## Sensor staleness

Every door, window and motion sensor carries a last-report timestamp. Past its window, its state becomes `unknown` and:

- its card on `page_doors` takes the amber tint set with a `Retry` action
- it counts toward the doors tile's attention count on `page_home`
- it is treated as faulted when arming
- a fault row appears in `page_activity`

Default window: 15 minutes for a battery sensor that heartbeats, 2 minutes for a wired one. Both belong in `substitutions:`.

The panel itself has the same treatment in reverse: the header dot goes `unknown` when any sensor is stale, so a problem is visible from the doorway without opening a screen.
