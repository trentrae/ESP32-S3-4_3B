// ============================================================================
// panel.h - small formatting and mapping helpers shared by the lambdas.
//
// Pulled out of the YAML so the same string does not get built five different
// ways in five different places. Nothing here touches LVGL or any component;
// it is all pure functions over values.
// ============================================================================
#pragma once

#include <string>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include "esphome/core/time.h"

namespace panel {

using esphome::ESPTime;

// ============================================================================
// Palette
//
// design/tokens.json is the source of truth. packages/theme.yaml carries the
// same NIGHT values as ESPHome `color:` ids, because a widget definition needs
// a literal at build time; this table is the runtime half, and it is what
// every colour decision after boot goes through.
//
// Keep the two in step. If you change a value, change it in tokens.json first
// and then in both places.
//
// Never write a hex into a lambda either - go through col(ROLE).
// ============================================================================
enum Role {
  GROUND = 0, CHROME, HEADER_BG, HEADER_HAIRLINE,
  CARD, CARD_PRESSED, HAIRLINE, BORDER_STRONG, TRACK, EXIT_GROUND,
  TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, TEXT_DISABLED,
  EMBER, EMBER_ON, EMBER_TINT_BG, EMBER_TINT_BORDER, EMBER_TAB_BG,
  GREEN, GREEN_TINT_BG,
  AMBER, AMBER_TEXT, AMBER_TINT_BG, AMBER_TINT_BORDER, AMBER_MUTED,
  RED, RED_ON, RED_TINT_BG, RED_TINT_BORDER, RED_MUTED,
  BLUE, BLUE_ICON,
  NEUTRAL_DOT, BTN_BG, BTN_ON_CARD_BG, BTN_TEXT, KNOB_OFF, DOT_RING,
  KEY_BORDER, KEY_PRESSED_BORDER, RETRY_BORDER,
  LIGHT_ON_BG, LIGHT_ON_BORDER, LIGHT_ACCENT, LIGHT_TRACK_ON, LIGHT_OFF_NAME,
  AWAY_DESC, AWAY_PILL_TEXT,
  EXIT_BTN_BG, EXIT_BTN_BORDER, EXIT_BTN_TEXT, EXIT_SUB_TEXT,
  ROW_BORDER,
  ROLE_COUNT
};

static const uint32_t NIGHT[ROLE_COUNT] = {
  /* GROUND            */ 0x101114,
  /* CHROME            */ 0x15171B,
  /* HEADER_BG         */ 0x131519,
  /* HEADER_HAIRLINE   */ 0x23262C,
  /* CARD              */ 0x1A1C21,
  /* CARD_PRESSED      */ 0x24272E,
  /* HAIRLINE          */ 0x262A31,
  /* BORDER_STRONG     */ 0x383D46,
  /* TRACK             */ 0x2C3037,
  /* EXIT_GROUND       */ 0x17120D,
  /* TEXT_PRIMARY      */ 0xF4F2EE,
  /* TEXT_SECONDARY    */ 0xA8AEB8,
  /* TEXT_MUTED        */ 0x8A919C,
  /* TEXT_DISABLED     */ 0x6F7681,
  /* EMBER             */ 0xE0783C,
  /* EMBER_ON          */ 0x1B1208,
  /* EMBER_TINT_BG     */ 0x1E1B17,
  /* EMBER_TINT_BORDER */ 0x4A3A24,
  /* EMBER_TAB_BG      */ 0x1C1F24,
  /* GREEN             */ 0x4FB783,
  /* GREEN_TINT_BG     */ 0x12241C,
  /* AMBER             */ 0xE3A63E,
  /* AMBER_TEXT        */ 0xE3A63E,
  /* AMBER_TINT_BG     */ 0x1E1B17,
  /* AMBER_TINT_BORDER */ 0x4A3A24,
  /* AMBER_MUTED       */ 0xA08355,
  /* RED               */ 0xE86B5D,
  /* RED_ON            */ 0x200D0A,
  /* RED_TINT_BG       */ 0x201617,
  /* RED_TINT_BORDER   */ 0x56302C,
  /* RED_MUTED         */ 0x9AA0AA,
  /* BLUE              */ 0x5E9AD6,
  /* BLUE_ICON         */ 0x6FA8DF,
  /* NEUTRAL_DOT       */ 0x565D68,
  /* BTN_BG            */ 0x21242A,
  /* BTN_ON_CARD_BG    */ 0x21242A,
  /* BTN_TEXT          */ 0xC3C9D2,
  /* KNOB_OFF          */ 0x656C77,
  /* DOT_RING          */ 0x3A3F49,
  /* KEY_BORDER        */ 0x2B2F36,
  /* KEY_PRESSED_BORDER*/ 0x3F444D,
  /* RETRY_BORDER      */ 0x5A4527,
  /* LIGHT_ON_BG       */ 0x221E18,
  /* LIGHT_ON_BORDER   */ 0x423628,
  /* LIGHT_ACCENT      */ 0xE0A05C,
  /* LIGHT_TRACK_ON    */ 0x33291D,
  /* LIGHT_OFF_NAME    */ 0x9AA0AA,
  /* AWAY_DESC         */ 0xC6BBAE,
  /* AWAY_PILL_TEXT    */ 0xE9A375,
  /* EXIT_BTN_BG       */ 0x221A13,
  /* EXIT_BTN_BORDER   */ 0x4A3A2A,
  /* EXIT_BTN_TEXT     */ 0xD8CCBF,
  /* EXIT_SUB_TEXT     */ 0xC0B3A5,
  /* ROW_BORDER        */ 0x1A1C21,
};

static const uint32_t DAY[ROLE_COUNT] = {
  /* GROUND            */ 0xEFECE5,
  /* CHROME            */ 0xFFFFFF,
  /* HEADER_BG         */ 0xFFFFFF,
  /* HEADER_HAIRLINE   */ 0xDCD7CE,
  /* CARD              */ 0xFFFFFF,
  /* CARD_PRESSED      */ 0xE6E1D8,
  /* HAIRLINE          */ 0xDCD7CE,
  /* BORDER_STRONG     */ 0xC9C2B6,
  /* TRACK             */ 0xE6E1D8,
  /* EXIT_GROUND       */ 0xFBF1E6,
  /* TEXT_PRIMARY      */ 0x1A1815,
  /* TEXT_SECONDARY    */ 0x5E5A53,
  /* TEXT_MUTED        */ 0x6F6A61,
  /* TEXT_DISABLED     */ 0x9A948A,
  /* EMBER             */ 0xC2571F,
  /* EMBER_ON          */ 0xFFFFFF,
  /* EMBER_TINT_BG     */ 0xFDF3E9,
  /* EMBER_TINT_BORDER */ 0xE9CFAF,
  /* EMBER_TAB_BG      */ 0xFBF0E7,
  /* GREEN             */ 0x1F7A50,
  /* GREEN_TINT_BG     */ 0xE4F1EA,
  /* AMBER             */ 0xC98A14,
  /* AMBER_TEXT        */ 0x8A5D00,   // `amber` alone fails contrast on a pale fill
  /* AMBER_TINT_BG     */ 0xFDF4E3,
  /* AMBER_TINT_BORDER */ 0xE4C68B,
  /* AMBER_MUTED       */ 0x7A6440,
  /* RED               */ 0xB03A2E,
  /* RED_ON            */ 0xFFFFFF,
  /* RED_TINT_BG       */ 0xFCEFED,
  /* RED_TINT_BORDER   */ 0xEAB6AD,
  /* RED_MUTED         */ 0x8A5248,
  /* BLUE              */ 0x2C6AA8,
  /* BLUE_ICON         */ 0x2C6AA8,
  /* NEUTRAL_DOT       */ 0xA29B8F,
  /* BTN_BG            */ 0xFFFFFF,
  /* BTN_ON_CARD_BG    */ 0xF6F3EE,
  /* BTN_TEXT          */ 0x5E5A53,
  /* KNOB_OFF          */ 0xFFFFFF,
  /* DOT_RING          */ 0xC0B9AC,
  /* KEY_BORDER        */ 0xDCD7CE,
  /* KEY_PRESSED_BORDER*/ 0xC0B9AC,
  /* RETRY_BORDER      */ 0xD9B673,
  /* LIGHT_ON_BG       */ 0xFDF3E9,
  /* LIGHT_ON_BORDER   */ 0xE9CFAF,
  /* LIGHT_ACCENT      */ 0xC2571F,
  /* LIGHT_TRACK_ON    */ 0xEFDCC5,
  /* LIGHT_OFF_NAME    */ 0x9A948A,
  /* AWAY_DESC         */ 0x6B5646,
  /* AWAY_PILL_TEXT    */ 0xA24815,
  /* EXIT_BTN_BG       */ 0xFFFFFF,
  /* EXIT_BTN_BORDER   */ 0xD9C3AC,
  /* EXIT_BTN_TEXT     */ 0x5E5A53,
  /* EXIT_SUB_TEXT     */ 0x6B5646,
  /* ROW_BORDER        */ 0xE6E1D8,
};

// Which palette is live. Flipped by packages/theme_switch.yaml, read by every
// colour lambda in the UI.
inline bool &day_mode() {
  static bool d = false;
  return d;
}

// The only way a colour reaches a widget after boot.
inline uint32_t col(int role) {
  if (role < 0 || role >= ROLE_COUNT)
    return 0xFF00FF;  // loud on purpose
  return day_mode() ? DAY[role] : NIGHT[role];
}

// ============================================================================
// Semantic mapping - design/tokens.json -> "semantic"
// Bind UI to these, never to a palette role directly where a meaning exists.
// ============================================================================
inline int secure() { return GREEN; }
inline int armed() { return EMBER; }
inline int unknown() { return AMBER; }
inline int alarm() { return RED; }
inline int automation() { return BLUE; }

// ============================================================================
// Configuration pushed by Home Assistant
//
// One firmware runs at every property. Which doors, lights and zones a house
// has, what they are called, and the handful of numbers that used to be
// substitutions all arrive from the Property Panel integration in pp_config
// (docs/PROTOCOL.md) and are kept here.
//
// It is a plain struct of fixed arrays so ESPHome can restore it from flash
// as a global: the panel boots into the last layout it was given, with the
// right names on the right cards, before Home Assistant has said a word.
// ============================================================================
static const int PROTOCOL = 1;          // docs/PROTOCOL.md - bump with the integration
static const int NAME_LEN = 24;         // 23 bytes + NUL
static const int DOORS = 4;
static const int LIGHTS = 12;
static const int ZONES = 3;
static const int8_t KIND_UNUSED = -1;

struct Config {
  uint16_t protocol;                    // 0 = never configured
  char property[NAME_LEN];
  char door_name[DOORS][NAME_LEN];
  int8_t door_kind[DOORS];              // KIND_LOCK / CONTACT / COVER / UNUSED
  char light_name[LIGHTS][NAME_LEN];
  char climate_name[ZONES][NAME_LEN];
  uint8_t code_length;
  uint8_t zone_count;
  uint16_t exit_delay_stay;
  uint16_t exit_delay_away;
  uint16_t idle_return;                 // seconds
  uint16_t sleep_after;                 // seconds, 0 = never
  bool sleep_backlight;
  uint16_t stale_after;                 // seconds without HA before doors go UNKNOWN
  int16_t climate_min;
  int16_t climate_max;
  bool has_propane;
  uint8_t propane_amber;
  uint8_t propane_red;
  uint16_t lux_day;
  uint16_t lux_night;
};

// What an unconfigured panel uses: the old substitution defaults, and no slots.
inline Config default_config() {
  Config c{};
  c.protocol = 0;
  std::strncpy(c.property, "PROPERTY PANEL", NAME_LEN - 1);
  for (int i = 0; i < DOORS; i++) c.door_kind[i] = KIND_UNUSED;
  c.code_length = 6;
  c.zone_count = 0;
  c.exit_delay_stay = 30;
  c.exit_delay_away = 60;
  c.idle_return = 60;
  c.sleep_after = 180;
  c.sleep_backlight = true;
  c.stale_after = 900;
  c.climate_min = 55;
  c.climate_max = 85;
  c.has_propane = false;
  c.propane_amber = 30;
  c.propane_red = 15;
  c.lux_day = 80;
  c.lux_night = 40;
  return c;
}

inline void set_name(char *dst, const std::string &src) {
  std::strncpy(dst, src.c_str(), NAME_LEN - 1);
  dst[NAME_LEN - 1] = '\0';
}

// A float that Home Assistant sends as "no value" (docs/PROTOCOL.md).
inline bool has_value(float v) { return v > -999.0f; }

// --- door states ------------------------------------------------------------
static const int DOOR_SECURE = 0;
static const int DOOR_OPEN = 1;
static const int DOOR_UNKNOWN = 2;
static const int DOOR_JAMMED = 3;

// --- alarm states (design/flows.md) -----------------------------------------
static const int ST_DISARMED = 0;
static const int ST_ARMING = 1;
static const int ST_ARMED_STAY = 2;
static const int ST_ARMED_AWAY = 3;
static const int ST_ARMED_NIGHT = 4;
static const int ST_PENDING = 5;
static const int ST_TRIGGERED = 6;

// --- arming modes -----------------------------------------------------------
static const int MODE_STAY = 0;
static const int MODE_AWAY = 1;
static const int MODE_NIGHT = 2;

// --- activity log categories (dot colour on page_activity) ------------------
static const int LOG_SECURE = 0;   // a door or lock event that resolved
static const int LOG_FAULT = 1;    // something needs a human - row tints amber
static const int LOG_ARMED = 2;    // arm/disarm by a person
static const int LOG_AUTO = 3;     // a schedule or automation did it
static const int LOG_INFO = 4;     // a sensor reading crossed a line

// ----------------------------------------------------------------------------
// One raw Home Assistant state string -> a door slot state.
// Covers lock, cover and binary_sensor entities with the same mapping, which
// is the point of reading them all as text.
// ----------------------------------------------------------------------------
inline int door_state_from_raw(const std::string &raw) {
  if (raw.empty() || raw == "unavailable" || raw == "unknown" || raw == "None")
    return DOOR_UNKNOWN;
  if (raw == "jammed")
    return DOOR_JAMMED;
  // secure
  if (raw == "locked" || raw == "closed" || raw == "off")
    return DOOR_SECURE;
  // open / unlocked / opening / closing / on
  return DOOR_OPEN;
}

inline bool is_armed(int st) {
  return st == ST_ARMED_STAY || st == ST_ARMED_AWAY || st == ST_ARMED_NIGHT;
}

// ----------------------------------------------------------------------------
// Home Assistant's alarm_control_panel state -> our state.
//
// Alarmo owns the state machine; the panel reflects it. This is the only place
// that translation happens.
//
// armed_vacation and armed_custom_bypass have no card in this design (the
// mockups draw three modes), so they display as Away - which is what they are
// from across the room: the house is armed and nobody is home.
// ----------------------------------------------------------------------------
inline int state_from_ha(const std::string &s) {
  if (s == "armed_away" || s == "armed_vacation" || s == "armed_custom_bypass")
    return ST_ARMED_AWAY;
  if (s == "armed_home")
    return ST_ARMED_STAY;
  if (s == "armed_night")
    return ST_ARMED_NIGHT;
  if (s == "arming")
    return ST_ARMING;
  if (s == "pending")
    return ST_PENDING;
  if (s == "triggered")
    return ST_TRIGGERED;
  return ST_DISARMED;  // includes "disarmed", "unavailable" and anything new
}

// Which Alarmo service arms a given mode.
inline const char *ha_arm_mode(int mode) {
  switch (mode) {
    case MODE_STAY: return "armed_home";
    case MODE_NIGHT: return "armed_night";
    default: return "armed_away";
  }
}

// The `mode` field of the arm / arm_now events (docs/PROTOCOL.md).
inline const char *event_arm_mode(int mode) {
  switch (mode) {
    case MODE_STAY: return "home";
    case MODE_NIGHT: return "night";
    default: return "away";
  }
}

inline const char *state_key(int st) {
  switch (st) {
    case ST_ARMING: return "arming";
    case ST_ARMED_STAY: return "armed_home";
    case ST_ARMED_AWAY: return "armed_away";
    case ST_ARMED_NIGHT: return "armed_night";
    case ST_PENDING: return "pending";
    case ST_TRIGGERED: return "triggered";
    default: return "disarmed";
  }
}

inline const char *state_word(int st) {
  switch (st) {
    case ST_ARMING: return "ARMING";
    case ST_ARMED_STAY: return "ARMED STAY";
    case ST_ARMED_AWAY: return "ARMED AWAY";
    case ST_ARMED_NIGHT: return "ARMED NIGHT";
    case ST_PENDING: return "ENTRY DELAY";
    case ST_TRIGGERED: return "ALARM";
    default: return "DISARMED";
  }
}

inline const char *mode_name(int mode) {
  switch (mode) {
    case MODE_STAY: return "Stay";
    case MODE_NIGHT: return "Night";
    default: return "Away";
  }
}

// f_label renders these; the countdown kicker is small caps by design, not
// by transform, so the strings are spelled out rather than upper-cased at
// runtime.
inline const char *arming_kicker(int mode) {
  switch (mode) {
    case MODE_STAY: return "ARMING STAY";
    case MODE_NIGHT: return "ARMING NIGHT";
    default: return "ARMING AWAY";
  }
}

// ----------------------------------------------------------------------------
// Numbers
// ----------------------------------------------------------------------------
inline int bri_pct(float raw255) {
  if (raw255 <= 0)
    return 0;
  int p = (int) ((raw255 * 100.0f) / 255.0f + 0.5f);
  if (p < 1) p = 1;
  if (p > 100) p = 100;
  return p;
}

inline std::string pct(float v) {
  char buf[8];
  snprintf(buf, sizeof(buf), "%d%%", (int) (v + 0.5f));
  return std::string(buf);
}

inline std::string one_dp(float v) {
  char buf[16];
  snprintf(buf, sizeof(buf), "%.1f", v);
  return std::string(buf);
}

inline std::string whole(float v) {
  char buf[16];
  snprintf(buf, sizeof(buf), "%d", (int) (v + 0.5f));
  return std::string(buf);
}

// ----------------------------------------------------------------------------
// Clocks
//
// %-I is a glibc extension and is not reliable here, so the leading zero comes
// off by hand.
// ----------------------------------------------------------------------------
inline std::string strip_zero(std::string s) {
  if (s.size() > 1 && s[0] == '0')
    s.erase(0, 1);
  return s;
}

inline std::string clock_now(ESPTime t) {
  if (!t.is_valid())
    return "--:--";
  return strip_zero(t.strftime("%I:%M %p"));
}

inline std::string date_now(ESPTime t) {
  if (!t.is_valid())
    return "";
  return t.strftime("%a, %b %e");
}

inline std::string clock_at(time_t ts) {
  if (ts <= 0)
    return "--:--";
  ESPTime t = ESPTime::from_epoch_local(ts);
  return strip_zero(t.strftime("%I:%M %p"));
}

// "3h 20m", "18m", "2d" - how long something has been the way it is.
inline std::string dur_since(time_t then, time_t now) {
  if (then <= 0 || now <= then)
    return "just now";
  long secs = (long) (now - then);
  char buf[24];
  if (secs < 3600) {
    snprintf(buf, sizeof(buf), "%ldm", secs / 60);
  } else if (secs < 86400) {
    snprintf(buf, sizeof(buf), "%ldh %ldm", secs / 3600, (secs % 3600) / 60);
  } else {
    snprintf(buf, sizeof(buf), "%ldd", secs / 86400);
  }
  return std::string(buf);
}

// mm:ss for a countdown, or plain seconds under a minute.
inline std::string countdown(int secs) {
  if (secs < 0)
    secs = 0;
  char buf[12];
  snprintf(buf, sizeof(buf), "%d", secs);
  return std::string(buf);
}

// ============================================================================
// Door card vocabulary
//
// One place maps (state, kind) to a tint variant, a chip string, a glyph and a
// button label. The UI stays dumb: no widget makes this decision for itself.
// ============================================================================
static const int KIND_LOCK = 0;
static const int KIND_CONTACT = 1;
static const int KIND_COVER = 2;

inline int kind_id(const char *k) {
  if (strcmp(k, "lock") == 0)
    return KIND_LOCK;
  if (strcmp(k, "cover") == 0)
    return KIND_COVER;
  return KIND_CONTACT;
}

// Chip vocabulary: LOCKED UNLOCKED CLOSED OPEN UNKNOWN JAMMED
inline const char *door_chip(int state, int kind) {
  if (state == DOOR_UNKNOWN)
    return "UNKNOWN";
  if (state == DOOR_JAMMED)
    return "JAMMED";
  if (kind == KIND_LOCK)
    return state == DOOR_SECURE ? "LOCKED" : "UNLOCKED";
  return state == DOOR_SECURE ? "CLOSED" : "OPEN";
}

inline int door_role(int state) {
  if (state == DOOR_UNKNOWN)
    return AMBER;
  if (state == DOOR_SECURE)
    return GREEN;
  return RED;  // open, unlocked or jammed
}

// MDI outline glyphs, standing in for the design's 24x24 stroke set.
//
// An unknown sensor gets the CLOSED shape, not the open one. Both are claims
// the panel cannot make, but the amber chip beside it already says UNKNOWN in
// words - and an open-door icon reads as "your door is open", which is the one
// wrong thing it could say.
inline const char *door_glyph(int state, int kind) {
  const bool shut = state == DOOR_SECURE || state == DOOR_UNKNOWN;
  if (kind == KIND_COVER)
    return shut ? "\U000F12D3" : "\U000F12D4";  // garage-variant(-open)
  if (kind == KIND_LOCK)
    return shut ? "\U000F0341" : "\U000F0FC7";  // lock(-open-variant)-outline
  return shut ? "\U000F081B" : "\U000F081C";    // door-closed / door-open
}

// The next move. Never leave a card with nothing to do.
inline const char *door_button(int state, int kind) {
  if (state == DOOR_UNKNOWN || state == DOOR_JAMMED)
    return "Retry";
  if (kind == KIND_COVER)
    return state == DOOR_SECURE ? "Open" : "Close";
  if (kind == KIND_LOCK)
    return state == DOOR_SECURE ? "Unlock" : "Lock";
  return state == DOOR_SECURE ? "Open" : "Close";
}

// Which colour the security hero takes.
inline int hero_role(int st) {
  if (st == ST_DISARMED)
    return GREEN;
  if (st == ST_PENDING || st == ST_TRIGGERED)
    return RED;
  return EMBER;
}

inline int log_role(int cat) {
  switch (cat) {
    case LOG_SECURE: return GREEN;
    case LOG_FAULT: return AMBER;
    case LOG_ARMED: return EMBER;
    case LOG_AUTO: return BLUE;
    default: return NEUTRAL_DOT;
  }
}

// ----------------------------------------------------------------------------
// Joining a list of names into a sentence fragment: "Deck Slider",
// "Deck Slider and Front Door", "Deck Slider, Front Door and Garage".
// ----------------------------------------------------------------------------
inline std::string join_names(const std::string names[], int count) {
  if (count <= 0)
    return "";
  if (count == 1)
    return names[0];
  std::string out;
  for (int i = 0; i < count; i++) {
    if (i == 0)
      out = names[i];
    else if (i == count - 1)
      out += " and " + names[i];
    else
      out += ", " + names[i];
  }
  return out;
}

}  // namespace panel
