"""Nida constants: domain, sound categories, prayer names, sensor entity_ids.

Changelog:
  2.5.8 (2026-12-26): LIVE_ACTIVITY_STYLES (colours and icon per prayer) and
                       LIVE_ACTIVITY_STYLE_NOW replace the day/night palettes
                       and icons. LIVE_ACTIVITY_TAG is now a prefix.
  2.5.7 (2026-11-27): PRODUCT_NAME and PANEL_TITLE (moved here from
                       panel.py) are the one place for the product's names;
                       translations use {name} and {panel} instead.
                       OPT_LANGUAGE and SUPPORTED_LANGUAGES for texts.py.
                       DEFAULT_NOTIFY_TITLE_FALLBACK follows PRODUCT_NAME.
                       LIVE_ACTIVITY_REFRESH_MINUTES 5 -> 15. The countdown
                       runs on the phone (chronometer), so the interval only
                       moves the progress bar; at 5 minutes a 120-minute lead
                       time cost about 135 pushes per device per day, and iOS
                       may delay or drop frequent Live Activity updates.
  2.5.4 (2026-11-15): VOICED_JINGLE_PREFIX / VOICED_JINGLE_FALLBACK_LANG and
                       OPT_PRE_ADHAN_JINGLE_FOLLOW_LANGUAGE for the voiced
                       pre-adhan jingles (jingle + spoken line in one file).
  2.5.0 (2026-10-10): dua trigger_state ("on"/"off") picks the state the trigger
                       entity must change to. Live Activity for the next prayer. New OPT_LIVE_ACTIVITY_ENABLED,
                       OPT_LIVE_ACTIVITY_MINUTES (lead time, 15-360, default
                       120) and the fixed LIVE_ACTIVITY_* tag/colour/timing
                       constants used by live_activity.py.
  2.2.2 (2026-07-12): Mac-shortcut duck. Johann's MacBook, exposed via HA's
                       Apple TV/AirPlay-receiver integration, turned out to
                       only control audio being AirPlayed TO it, not local
                       playback — volume_set even failed outright ("audio
                       is blocked") whenever nothing was actively AirPlaying
                       to it. New OPT_DUCK_MAC_SHORTCUT_ENABLED +
                       OPT_DUCK_MAC_SHORTCUT_NOTIFY (a notify.* target,
                       typically the macOS Companion app) plus two fixed
                       message constants (DUCK_MAC_SHORTCUT_DUCK_MESSAGE /
                       _RESTORE_MESSAGE) a macOS 27+ Shortcuts automation
                       can watch for, to actually mute/restore the Mac's
                       own local audio via a user-built Shortcut. See
                       services.py's changelog for the send-side logic.
  2.1.35 (2026-07-11): Fajr wake-up alarm (Johann: "do we have a Fajr
                       alarm for Ramadan?") + countdown-to-Ramadan pill
                       (frontend-only, no new const.py options). Ramadan-
                       only (confirmed via AskUserQuestion), gated the same
                       way as the other 2.1.34 Ramadan features. Wakes the
                       user OPT_FAJR_ALARM_MINUTES before Fajr — Fajr, not
                       Imsak, since Johann described this as a wake-up
                       alarm for cooking prep time, distinct from the
                       suhoor-ending reminder. New options:
                       OPT_FAJR_ALARM_ENABLED/MINUTES/SCENE (an existing
                       HA scene.* entity the user picks, e.g. a "wake-up
                       light")/TRANSITION_MINUTES (forwarded as
                       scene.turn_on's `transition` field in seconds — HA
                       docs confirm scenes support this for lights) and
                       OPT_FAJR_ALARM_SOUND_MODE (together|delayed — sound
                       fires at wake time, or only once the light
                       transition finishes, for a gentler wake-up).
                       OPT_FAJR_ALARM_SOUND/MEDIA_PLAYER/VOLUME are an
                       independent sound setup (Johann's choice via
                       AskUserQuestion: "a separate wake-up sound with its
                       own speaker/volume", not the Fajr adhan sound reused).
                       The sound picker deliberately reuses the Sound
                       Library's existing pre_adhan_jingle category
                       (a short attention sound is exactly what a jingle
                       already is) rather than inventing a new external
                       manifest category that doesn't exist upstream —
                       the chosen rel_path is stored independently
                       (fajr_alarm_sound) from sound_pre_adhan_jingle so
                       it doesn't have to match the user's regular
                       pre-adhan jingle. See scheduler.py's changelog for
                       the trigger-side implementation.
  2.1.34 (2026-07-11): Ramadan features (Johann: "what can we build in
                       for Ramadan?"). Four additions, all gated on "is
                       today within Ramadan" (Hijri month 9 —
                       HIJRI_MONTH_RAMADAN), checked directly against the
                       coordinator's own already-fetched Hijri data, no
                       extra API call needed:
                       (1) OPT_IMSAK_OFFSET_MIN — was already a de-facto
                       option key written by the panel (imsak_offset_min)
                       but never had a proper OPT_* constant on the
                       backend; added one so scheduler.py can read it too
                       (see next point).
                       (2) Suhoor reminder — OPT_SUHOOR_REMINDER_* — fires
                       N minutes before the (offset-adjusted) Imsak time,
                       reusing the existing general OPT_NOTIFY_TARGETS
                       list rather than adding yet another target picker.
                       (3) Iftar reminder — OPT_IFTAR_REMINDER_* — same
                       idea, N minutes before Maghrib. Plus an optional
                       auto-played dua AT Maghrib (OPT_IFTAR_DUA_ENABLED +
                       OPT_IFTAR_DUA_ID), reusing the existing
                       nida.play_dua service (2.0.51) so it behaves
                       identically to pressing "Use" on that dua by hand.
                       (4) Laylatul Qadr / last-10-nights —
                       OPT_CALENDAR_LAYLATUL_QADR_ENABLED +
                       LAYLATUL_QADR_NIGHTS/LAYLATUL_QADR_DATES — a fifth
                       Islamic Calendar reminder type (odd nights 21/23/
                       25/27/29 of Ramadan) alongside Holidays/Ashura-
                       Arafah/White Days/Weekly Sunnah, sharing their fire
                       time + target list. Also required a real
                       sensor.nida_imsak entity (sensor.py) — the panel's
                       Today-card Imsak row already referenced this
                       entity_id (2.0.9x-era comment) but the sensor was
                       never actually built, so the row was silently
                       hiding on every install; fixed as part of this
                       work since the suhoor reminder needs the same
                       Imsak timing anyway.
  2.1.26 (2026-07-09): Duck media players. New OPT_DUCK_MEDIA_ENABLED +
                       OPT_DUCK_MEDIA_PLAYERS — Johann wants selected
                       media players (music/video, unrelated to the adhan
                       speakers themselves) paused before the pre-adhan
                       jingle or the adhan plays, with their volume saved
                       and restored before resuming, so a saved-then-
                       resumed player doesn't come back at the wrong
                       level. See services.py for the pause/resume logic.
  2.1.0 (2026-07-08): Islamic Calendar reminders — new option keys
                       (OPT_CALENDAR_*) and fixed-date tables
                       (ISLAMIC_HOLIDAYS, ASHURA_ARAFAH_DATES, WHITE_DAYS,
                       WEEKLY_SUNNAH_WEEKDAYS) for four reminder types:
                       Holidays (with lead-time), Ashura/Arafah fasting,
                       White Days, Weekly Sunnah fasting. See the section
                       comment above these constants for why Aladhan's own
                       `holidays` field isn't used (wrong list — Sufi
                       scholar anniversaries, not the widely-observed
                       occasions this ports from the Android app).
  2.0.95 (2026-07-08): New OPT_NOTIFY_TTS_WORKAROUND_TARGETS
                       ("notify_tts_workaround_targets") — per-target
                       opt-in for the Android TTS/alarm-stream workaround
                       needed on Samsung devices where critical
                       notifications stay silent regardless of channel/
                       importance (OS-level block, see scheduler.py).
  2.0.90 (2026-07-07): OPT_NOTIFY_CRITICAL_ENABLED (single master flag,
                       2.0.89) replaced by OPT_NOTIFY_CRITICAL_ENABLED_
                       PREFIX ("notify_critical_enabled_"), per prayer —
                       mirrors OPT_NOTIFY_ENABLED_PREFIX. Corrects 2.0.89
                       before it shipped on the backend: critical is a
                       per-prayer choice, not all-or-nothing.
  2.0.89 (2026-07-07): New OPT_NOTIFY_CRITICAL_ENABLED ("notify_critical_
                       enabled"), backend half of the panel's "Critical
                       notifications" toggle. Used by scheduler.py's
                       adhan-time notify handler only (not Jumu'ah).
                       SUPERSEDED by 2.0.90.
  2.0.61 (2026-07-03): Dua triggers. Each dua dict may carry a
                       trigger_entity; __init__.py auto-plays the dua
                       when that entity turns on/open, rate-limited by
                       DUA_TRIGGER_COOLDOWN_SECONDS (60) per dua.
  2.0.56 (2026-07-03): Per-language TTS default messages. New
                       DEFAULT_TTS_MESSAGES dict (mirror of the panel's
                       TTS_DEFAULT_MESSAGES, must stay identical);
                       DEFAULT_TTS_PRE_ADHAN_MESSAGE_FALLBACK now
                       derives from its "en" entry. services.py uses it
                       to auto-follow the resolved TTS language when
                       the stored message is empty or a known default.
  2.0.52 (2026-07-02): Random adhan. New option random_adhan_enabled
                       (default False): play_adhan picks a random
                       locally downloaded sound from the prayer's
                       category instead of the fixed choice. Falls back
                       to the configured sound when nothing qualifies.
  2.0.51 (2026-07-02): Duas. New options duas (list of per-dua configs,
                       each with its own media player and volume) and
                       dua_catalog_url (second manifest, default
                       majikan.nl/nida/dua/manifest.json). New category
                       constant SOUND_CATEGORY_DUA — deliberately NOT
                       added to SOUND_CATEGORIES so the sound_/volume_
                       option loops stay untouched. Playback via
                       nida.play_dua and per-dua button entities.
  2.0.46 (2026-07-02): Guest mode gets a duration. New options
                       guest_mode_hours (1-24, default 4) and
                       guest_mode_until (ISO timestamp, set by the
                       panel when switching on). services.py treats
                       the mode as active while enabled=True and the
                       until time has not passed; without until it
                       means "on until switched off manually". Lazy
                       expiry — no background timer needed, the
                       comparison happens at playback time.
  2.0.45 (2026-07-02): Guest mode. New option
                       guest_mode_enabled (default False): while on,
                       play_adhan, play_pre_adhan_jingle and
                       speak_pre_adhan skip their audio. Test buttons
                       keep working (explicit user action).
                       The panel subgroup is now called "Sound modes".
  2.0.41 (2026-07-01): Open-contact volume added as a second
                       volume adjustment next to night mode. New
                       options open_contact_enabled (default False),
                       open_contact_sensors (list of binary_sensor
                       entity_ids, device_class door/window/opening),
                       open_contact_volume_factor (percentage of
                       normal, default 130 = louder). With several
                       active conditions services.py takes the LOWEST
                       factor (quietest wins), so a loud open-contact
                       boost does not beat night mode at night.
  2.0.32 (2026-06-29): TTS pre-adhan announcement options added
                       (enabled/services list/message/delay). Fires
                       AFTER pre_adhan_jingle on the same speakers.
                       Language follows the panel setting. Empty services
                       list = silent no-op even when enabled.
  2.0.29 (2026-06-29): DEFAULT_CATALOG_URL set to
                       https://majikan.nl/nida/adhan/manifest.json
                       so new installs see items right away without a
                       config step.
  2.0.28 (2026-06-29): OPT_CATALOG_URL + DEFAULT_CATALOG_URL added
                       for the Sound Library catalog fetcher. Schema in
                       the comment above. The user sets their own
                       server URL via the options flow.
  2.0.23 (2026-06-28): OPT_VOLUME_PRE_ADHAN_TEST + DEFAULT_VOLUME_PRE_ADHAN_TEST
                       added for the play/stop pre-adhan test in
                       the panel — it gets its own volume like the
                       Speakers test. Service play_pre_adhan_test in
                       services.py uses this key.
  2.0.22 (2026-06-28): Three features in one — pre-adhan audio playback,
                       speakers test play/stop + own volume, and
                       night-mode volume reduction. New options:
                       pre_adhan_audio_enabled (default True),
                       volume_test (default 30), night_mode_enabled
                       (default False), night_start "22:00",
                       night_end "07:00", night_volume_factor 50.
                       The night_volume_factor is a percentage of
                       the normal volume within the time window —
                       services.py applies it to all play_*
                       service calls.
  2.0.18 (2026-06-28): OPT_JUMUAH_TARGETS added — Jumu'ah now has
                       its own target list separate from the general
                       notify_targets (use case: not every family member
                       needs that specific reminder).
                       Plus TEST_SOUND_PATH for the Speakers test
                       button — a dedicated jingle instead of the Dhuhr adhan.
                       The user has to supply sounds/test/test_jingle.mp3
                       themselves.
  2.0.17 (2026-06-28): OPT_THEME + theme constants added for the
                       light/dark/auto picker in the header. Default
                       stays dark — existing installs notice nothing
                       until they actively switch in the panel.
  2.0.15 (2026-06-28): Notification + Jumu'ah constants added for
                       Release B. Notifications: master toggle, targets
                       (list of notify.* services), title, message
                       (with [prayer] placeholder), per-prayer enabled
                       toggles. Jumu'ah (Friday): reminder enabled,
                       minutes-before-Dhuhr (30-120, default 60),
                       message (with [minutes] placeholder). Backend
                       defaults are fallbacks — on first init the panel
                       fills in the text defaults based on the
                       active panel language.
  2.0.13 (2026-06-28): DEFAULT_VOLUMES adjusted to Johann's preference
                       (fajr_adhan 10, adhan 20, pre_adhan_jingle 20)
                       and an optional second pre-adhan reminder
                       added: OPT_PRE_ADHAN_TWO_ENABLED +
                       OPT_PRE_ADHAN_MINUTES_2 + DEFAULT_PRE_ADHAN_MINUTES_2.
                       The scheduler plans both reminders when
                       pre_adhan_two_enabled is True.
  2.0.12 (2026-06-28): OPT_VOLUME_PREFIX + DEFAULT_VOLUMES added for
                       the panel volume sliders per sound category.
                       Volumes are stored as int 0-100 in options
                       (volume_fajr_adhan, volume_adhan,
                       volume_pre_adhan_jingle); services.py converts them
                       to the 0.0-1.0 float media_player.volume_set
                       wants.
  2.0.7 (2026-06-28): OPT_PRE_ADHAN_MINUTES + DEFAULT_PRE_ADHAN_MINUTES
                       added for the pre-adhan reminder feature.
                       The scheduler now plans a second trigger N min before
                       each adhan that sends a persistent_notification.
  2.0.1 (2026-06-28): DEFAULT_SOUNDS added — the three default mp3 paths
                       shipped in sounds/. Used by
                       services.py as a fallback when
                       options.sound_<category> is not set. Plus the
                       OPT_ADHAN_MEDIA_PLAYERS option key for the scheduler.
  2.0.0 (2026-06-27): Sensor set revised — PRAYERS scaled down from 9 to the
                       5 prayers with an adhan (imsak/sunrise/sunset/midnight
                       removed, they return with the Ramadan rebuild). Entity
                       id naming changed from the sequence-number prefix
                       (sensor.02_fajr) to a domain prefix (sensor.nida_fajr) —
                       no migration, clean rebuild. Sound categories
                       (fajr_adhan/adhan/pre_adhan_jingle) replace the old
                       per-prayer _SOUND_FIELDS.
"""
from __future__ import annotations

DOMAIN = "nida"

# The product's names, in one place (2.5.7). Texts in translations/*.json
# say {name} and {panel} instead, filled in from here, so a rename is a
# change to these two lines plus the "name" in manifest.json, which Home
# Assistant reads itself.
PRODUCT_NAME = "Nida"
PANEL_TITLE = "Nida²"  # sidebar label and panel header

# Nida's language choice (the panel's setting); "auto" or nothing follows
# Home Assistant's language. The ten languages of the panel, the card and
# the server-side texts (texts.py); anything else falls back to English.
OPT_LANGUAGE = "language"
SUPPORTED_LANGUAGES = ("en", "nl", "ar", "tr", "de", "fr", "ms", "id", "ur", "fa")

# ─────────────────────────────────────────────────────────────────────────────
# Config flow / options keys (basic settings, not sound-related)
# ─────────────────────────────────────────────────────────────────────────────
CONF_CITY = "city"
CONF_COUNTRY = "country"
CONF_METHOD = "method"

# ─────────────────────────────────────────────────────────────────────────────
# Prayers — only the 5 with an adhan playback moment. imsak/sunrise/sunset/
# midnight were deliberately dropped in 2.0.0 phase 1 (see changelog above);
# they come back once the Ramadan/fasting features are rebuilt.
# ─────────────────────────────────────────────────────────────────────────────
PRAYERS = ("fajr", "dhuhr", "asr", "maghrib", "isha")

ADHAN_PRAYERS = PRAYERS

# ─────────────────────────────────────────────────────────────────────────────
# Sound-categorieën
# ─────────────────────────────────────────────────────────────────────────────
SOUND_CATEGORY_FAJR_ADHAN = "fajr_adhan"
SOUND_CATEGORY_ADHAN = "adhan"
SOUND_CATEGORY_PRE_ADHAN_JINGLE = "pre_adhan_jingle"

SOUND_CATEGORIES = (
    SOUND_CATEGORY_FAJR_ADHAN,
    SOUND_CATEGORY_ADHAN,
    SOUND_CATEGORY_PRE_ADHAN_JINGLE,
)

PRAYER_SOUND_CATEGORY = {
    "fajr": SOUND_CATEGORY_FAJR_ADHAN,
    "dhuhr": SOUND_CATEGORY_ADHAN,
    "asr": SOUND_CATEGORY_ADHAN,
    "maghrib": SOUND_CATEGORY_ADHAN,
    "isha": SOUND_CATEGORY_ADHAN,
}

OPT_ENABLED_PREFIX = "enabled_"
OPT_SOUND_PREFIX = "sound_"

# Volume per sound category. Stored as int 0-100 (UI-friendly).
# services.py converts to float 0.0-1.0 for media_player.volume_set.
# Defaults are deliberately low — the adhan/fajr adhan can come across as
# loud in a quiet living room; the user can always go higher in the panel.
# Fajr is lower than the daytime adhan because it sounds early in the morning.
OPT_VOLUME_PREFIX = "volume_"
DEFAULT_VOLUMES = {
    SOUND_CATEGORY_FAJR_ADHAN: 10,
    SOUND_CATEGORY_ADHAN: 20,
    SOUND_CATEGORY_PRE_ADHAN_JINGLE: 20,
}

OPT_ADHAN_MEDIA_PLAYERS = "adhan_media_players"

OPT_PRE_ADHAN_MINUTES = "pre_adhan_minutes"
DEFAULT_PRE_ADHAN_MINUTES = 25

# Per-prayer pre-adhan enable toggle (2.0.38). Lets the user suppress
# pre-adhan reminders for individual prayers (e.g. Fajr at 04:30) while
# keeping them for the rest. Key shape: pre_adhan_enabled_<prayer>.
# Missing = True (backward compat for users upgrading from <2.0.38).
OPT_PRE_ADHAN_ENABLED_PREFIX = "pre_adhan_enabled_"

# Optional second pre-adhan reminder. When `pre_adhan_two_enabled` is True,
# the scheduler plants a second persistent_notification at
# `pre_adhan_minutes_2` minutes before each adhan. Notification-ids are
# distinct so the two reminders don't overwrite each other.
OPT_PRE_ADHAN_TWO_ENABLED = "pre_adhan_two_enabled"
OPT_PRE_ADHAN_MINUTES_2 = "pre_adhan_minutes_2"
DEFAULT_PRE_ADHAN_MINUTES_2 = 10

# Whether to play the pre-adhan jingle audio on the configured adhan
# speakers at each pre-reminder moment. The notification is always sent
# (regardless of this); this toggle controls only the audio. Default
# ON because users who configured pre-reminders typically also want
# the audible cue — they can disable for quiet hours via night mode.
OPT_PRE_ADHAN_AUDIO_ENABLED = "pre_adhan_audio_enabled"
DEFAULT_PRE_ADHAN_AUDIO_ENABLED = True

# Speakers-test volume (0-100). Separate from volume_adhan so users
# can run quieter tests without disturbing the household. Honoured by
# nida.play_test_sound.
OPT_VOLUME_TEST = "volume_test"
DEFAULT_VOLUME_TEST = 30

# Pre-adhan test playback volume (0-100). Separate from
# volume_pre_adhan_jingle (the scheduled-playback volume) so the user
# can test loudly without changing the volume that actually fires N
# minutes before each adhan. Honoured by nida.play_pre_adhan_test.
OPT_VOLUME_PRE_ADHAN_TEST = "volume_pre_adhan_test"
DEFAULT_VOLUME_PRE_ADHAN_TEST = 30

# Fajr-specific pre-adhan TTS volume (0-100). Optional: when unset the
# TTS uses the pre-adhan jingle volume like every other prayer. Fajr
# fires at dawn, where the spoken line is often too loud for the house.
OPT_VOLUME_TTS_FAJR = "volume_tts_fajr"

# Sound catalog. URL of a JSON document listing available sounds.
# Default points at majikan.nl/nida/adhan/manifest.json (Johann's own
# server) — schema documented inline in catalog.py's _adapt_item.
# Empty allowed: user can repoint to a self-hosted mirror via panel.
OPT_CATALOG_URL = "catalog_url"
# 2.4.6 — the library moved to nida.majikan.nl and split per sound type:
# sounds/adhan, sounds/jingles, sounds/dua. Jingles used to ride along in
# the adhan manifest as type "jingle"; they now have their own, which is
# why OPT_JINGLE_CATALOG_URL exists at all.
#
# LEGACY_CATALOG_URLS maps every URL a previous version shipped as a
# DEFAULT to its replacement. __init__.py rewrites a stored URL only when
# it matches one of these exactly — the same "equals a known default =
# never customised" rule used for the notify title. A URL the user typed
# themselves is left alone, since it may well point at their own mirror.
DEFAULT_CATALOG_URL = "https://nida.majikan.nl/sounds/adhan/manifest.json"

# TTS pre-adhan announcement (2.0.32). Fires AFTER the pre-adhan
# jingle, on the same adhan speakers, via one or more user-selected
# TTS entities (Google Translate, Nabu Casa Cloud, Piper, etc.).
# Language follows the panel language at fire time so the message is
# pronounced correctly. Empty services list = nothing fires even if
# the master toggle is on.
OPT_TTS_PRE_ADHAN_ENABLED = "tts_pre_adhan_enabled"
OPT_TTS_PRE_ADHAN_SERVICES = "tts_pre_adhan_services"
OPT_TTS_PRE_ADHAN_MESSAGE = "tts_pre_adhan_message"
OPT_TTS_PRE_ADHAN_DELAY = "tts_pre_adhan_delay_seconds"
OPT_TTS_PRE_ADHAN_LANGUAGE = "tts_pre_adhan_language"
DEFAULT_TTS_PRE_ADHAN_ENABLED = False
DEFAULT_TTS_PRE_ADHAN_SERVICES: list[str] = []
# 2.0.56 — per-language default pre-adhan TTS messages. MUST stay
# byte-identical to NidaPanel.TTS_DEFAULT_MESSAGES in nida-panel.js:
# both sides detect "user has not customised the message" by exact
# match against this set, so a stored default written by the panel has
# to be recognised here (and vice versa). services.py resolves the
# effective message at speak time: stored value if customised, else the
# sentence matching the resolved TTS language.
DEFAULT_TTS_MESSAGES = {
    "en": "It's almost time for [prayer] prayer",
    "nl": "Het is bijna tijd voor [prayer]",
    "ar": "حان وقت صلاة [prayer] تقريباً",
    "tr": "[prayer] namazı için neredeyse vakit geldi",
    "de": "Es ist fast Zeit für das [prayer]-Gebet",
    "fr": "C'est presque l'heure de la prière [prayer]",
    "ms": "Hampir tiba waktu solat [prayer]",
    "id": "Sudah hampir waktu salat [prayer]",
    "ur": "[prayer] کی نماز کا وقت تقریباً ہو گیا ہے",
    "fa": "تقریباً وقت نماز [prayer] است",
}
DEFAULT_TTS_PRE_ADHAN_MESSAGE_FALLBACK = DEFAULT_TTS_MESSAGES["en"]
# 2.5.0 — seconds of silence between the END of the pre-adhan jingle and the
# spoken line (it used to be a fixed pause counted from the jingle's start).
DEFAULT_TTS_PRE_ADHAN_DELAY = 2
# "auto" = follow panel language, which itself falls back to HA system.
DEFAULT_TTS_PRE_ADHAN_LANGUAGE = "auto"

# ─────────────────────────────────────────────────────────────────────────────
# Night mode — reduces all play_* service volumes by a factor during a
# user-defined time window. Useful for keeping the Fajr adhan audible
# but not jarring at 4 AM. The factor is a PERCENTAGE of the normal
# volume (50 means "half as loud as configured"), so existing settings
# stay meaningful — user doesn't have to dial down each category.
#
# Times are "HH:MM" strings in HA's local timezone. The window may
# cross midnight (e.g. 22:00 → 07:00); services.py handles both cases.
# ─────────────────────────────────────────────────────────────────────────────
OPT_NIGHT_MODE_ENABLED = "night_mode_enabled"
OPT_NIGHT_START = "night_start"
OPT_NIGHT_END = "night_end"
OPT_NIGHT_VOLUME_FACTOR = "night_volume_factor"
DEFAULT_NIGHT_MODE_ENABLED = False
DEFAULT_NIGHT_START = "22:00"
DEFAULT_NIGHT_END = "07:00"
DEFAULT_NIGHT_VOLUME_FACTOR = 50

# ─────────────────────────────────────────────────────────────────────────────
# Open-contact volume (2.0.41) — a second volume-adjust condition alongside
# night mode. When enabled AND any of the configured binary_sensors reads
# "on" (open), the play volume is multiplied by open_contact_volume_factor/100
# at fire time (services.py reads the live sensor state at the adhan moment).
# The factor is a PERCENTAGE of the normal volume, same convention as night
# mode; values above 100 boost (result still capped at 1.0), below 100 reduce.
# Sensors are binary_sensor entity_ids, typically device_class door/window/
# opening/garage_door. When both night mode and open-contact apply at the same
# time, services.py takes the LOWEST factor (quietest wins) so a loud open-
# contact boost never overrides night quiet.
# ─────────────────────────────────────────────────────────────────────────────
OPT_OPEN_CONTACT_ENABLED = "open_contact_enabled"
OPT_OPEN_CONTACT_SENSORS = "open_contact_sensors"   # list of binary_sensor entity_ids
OPT_OPEN_CONTACT_VOLUME_FACTOR = "open_contact_volume_factor"
DEFAULT_OPEN_CONTACT_ENABLED = False
DEFAULT_OPEN_CONTACT_VOLUME_FACTOR = 130

# 2.1.26 — duck (pause) other media players while the pre-adhan jingle or
# the adhan itself is playing. Deliberately no separate "applies to
# pre-adhan too?" toggle — Johann asked for both together, so it's a
# single enabled flag covering both playback events.
OPT_DUCK_MEDIA_ENABLED = "duck_media_enabled"
OPT_DUCK_MEDIA_PLAYERS = "duck_media_players"   # list of media_player entity_ids
DEFAULT_DUCK_MEDIA_ENABLED = False

# 2.2.3 — restore what was playing ON THE ADHAN SPEAKERS themselves.
# Distinct from duck-media above: that pauses OTHER players (a TV in
# another room) and never touches the adhan speakers, so music playing on
# the adhan speaker itself was simply overwritten by the adhan and never
# came back. Johann: "when I listen to music the media player is not
# restored afterwards ... it would be nice if the music came back".
# Sonos gets sonos.snapshot/restore (with_group, so a grouped zone comes
# back grouped and at the same queue position); everything else falls
# back to saving volume_level + state and re-issuing media_play, which
# resumes a paused stream but cannot restore an exact queue position.
OPT_RESTORE_PLAYBACK_ENABLED = "restore_playback_enabled"
DEFAULT_RESTORE_PLAYBACK_ENABLED = False

# 2.2.4 — pre-adhan dip. Johann, after 2.2.3 shipped: "the volume is
# raised while the music is still playing. Maybe it is calmer if it is
# lowered a little [for] the jingle and TTS and then restored to the
# value from before the pre-adhan." Setting the configured
# pre-adhan level BEFORE play_media means the music itself audibly jumps
# to that level for a moment first — jarring when the point of a
# pre-adhan is a gentle heads-up. So when the adhan speaker is already
# playing something (i.e. 2.2.3's snapshot captured it), the jingle/TTS
# instead plays at a percentage of whatever the music was already at,
# which is a reduction rather than a jump; the snapshot restore afterwards
# puts the original level back.
#
# Deliberately relative to the music's own level rather than a fixed
# volume: the user already chose a comfortable listening level, so a
# fraction of it is quiet-but-audible on any speaker, whereas a fixed
# level would be a jump-up again for anyone listening quietly.
# Deliberately NOT applied to the adhan itself — that one is meant to
# be heard at its configured volume, and Johann only asked about "the
# jingle and TTS". Also deliberately not passed through
# _apply_volume_modifiers: night mode / open-contact already shaped the
# level the music is playing at right now, so scaling again would
# double-count them.
#
# Only has any effect when OPT_RESTORE_PLAYBACK_ENABLED is on (no
# snapshot otherwise) AND something was actually playing — an idle
# speaker still gets the normal configured pre-adhan volume.
# 2.3.2 — smooth the hand-over into the adhan. Johann: "the music is
# paused, abruptly, and right after it the adhan starts — could that
# transition be better." Until now the sequence was a hard cut: pause
# the music mid-note, snap the volume to the adhan level, start the
# adhan. Now, when something is genuinely playing, its volume is ramped
# down over fade_seconds, the player is paused while silent, and after a
# short beat the adhan starts. The pause happens at volume zero on
# purpose: without it, setting the adhan volume while the music is still
# running would blast the music at adhan level for the length of the gap.
#
# Costs a couple of seconds before the adhan actually sounds, so it is
# deliberately skipped entirely when nothing is playing — the common
# case, which stays exactly as immediate as before.
# 2.3.4 — Sonos announcements. Johann: "doesn't Sonos also have an
# announcement mode?" — yes, and it's strictly better than everything
# we hand-roll around it. media_player.play_media accepts announce: True,
# which on Sonos goes through its native audioClip API: the speaker ducks
# whatever is playing, plays the clip at extra.volume, and restores the
# previous stream AND its volume itself. No snapshot, no fade, no
# _wait_until_idle polling, and — the part our own restore can never
# match — it resumes at the exact queue position rather than restarting
# the track.
#
# Deliberately opt-in, and default OFF, because of one real limitation:
# Sonos audioClip is built for short notification sounds. Long files can
# be cut off, so a 3-minute adhan is exactly the wrong shape for it,
# while the pre-adhan jingle and the speaker volume-test nasheed are
# exactly the right one. Rather than guess per sound, the toggle is
# yours; leave it off and everything keeps using the snapshot/fade path.
# Non-Sonos players in the same target list are unaffected either way —
# they always take the manual path, since announce is a no-op or an error
# on players that don't implement it.
# 2.3.12 — make Nida's notifications recognisable at a glance. Johann:
# "right now you cannot tell an HA notification from a Nida notification
# ... and that is about Android and iOS." The two platforms allow very
# different things here, so this is deliberately not one setting:
#
#   ANDROID — the Companion app honours data.notification_icon, an
#   mdi:* name that REPLACES the Home Assistant logo in the status bar
#   and notification shade. This is a real, complete fix: the icon you
#   see is Nida's, not HA's. data.color tints it.
#
#   iOS — the app icon on a notification CANNOT be changed; it is the
#   Home Assistant app's, and only a Notification Service Extension
#   inside that app could alter it. Nothing we send changes that. What we
#   can do: data.push.thread-id groups all Nida notifications into their
#   own stack in Notification Centre (so they sit apart from other HA
#   ones rather than interleaved), and an attachment shows Nida's icon as
#   a thumbnail on the notification itself. The attachment is opt-in
#   because it makes the phone fetch an image for every single
#   notification.
NOTIFY_ICON_DEFAULT = "mdi:mosque"
OPT_NOTIFY_ICON = "notify_icon"            # mdi:* name, Android only
OPT_NOTIFY_ICON_COLOR = "notify_icon_color"
DEFAULT_NOTIFY_ICON_COLOR = "#1F7A4D"      # Nida green
# 2.3.13 — the thing Johann actually wants: "they [should] not stack
# under Home Assistant, you simply see no difference." Both platforms
# bundle notifications per APP, so everything Nida sends lands on the
# same Home Assistant pile as every other automation. Each platform has
# exactly one key that splits that pile, and neither is the icon:
#
#   iOS     — push.thread-id. Notifications sharing a thread-id stack
#             together and separately from ones that don't.
#   Android — data.group. Same idea: a distinct group key makes Android
#             build its own bundle instead of folding them into the app's
#             default one.
#
# Fixed values rather than settings: their only job is to be stable and
# distinct, and a user-editable grouping key is a footgun (change it and
# old notifications stop grouping with new ones).
NOTIFY_THREAD_ID = "nida"
NOTIFY_GROUP = "nida"
# Android channel. Separate from the group: the channel is what appears
# as the source label under the app name, and it gives the user per-Nida
# notification settings (sound, importance, DND exception) in Android's
# own settings instead of one lump "Home Assistant" entry. Deliberately
# NOT applied to critical notifications — those must keep
# channel: "alarm_stream", a reserved value that routes audio over the
# alarm stream (see _critical_notify_data); overwriting it with a display
# name would silently undo the whole silent-mode bypass.
NOTIFY_CHANNEL = "Nida"

# 2.3.15 — the big round image on an Android notification. Johann, on a
# screenshot of a live adhan notification: "can we now change that
# little bell into our own logo?" That bell is the SMALL icon
# (notification_icon), which Android blows up to fill the circle whenever
# no large icon was supplied — and a small icon can only ever be a
# monochrome mdi path, never an image, so the logo cannot go there.
# data.icon_url can: it sets the large icon from an image URL, which is
# exactly the circle the bell was sitting in, and it keeps full colour.
#
# Points at a 192px copy rather than the 1024px brand icon: the large
# icon renders at roughly 64dp, so the big one would be ~200 kB fetched
# over mobile data per notification for no visible gain. Both live in
# brand/ and helpers.py mirrors the whole folder.
NOTIFY_LARGE_ICON_PATH = "/local/nida/brand/icon_notify.png"
OPT_NOTIFY_LARGE_ICON_ENABLED = "notify_large_icon_enabled"

# 2.5.0 — Live Activity for the next prayer (iOS Live Activity / Android
# live update, both driven by the Companion app's `live_update: true`).
# Delivery reuses OPT_NOTIFY_TARGETS, narrowed to mobile_app services: a
# TV or a persistent_notification cannot show one. Off by default, since
# it needs HA 2026.7+ and iOS 17.2+ to do anything.
OPT_LIVE_ACTIVITY_ENABLED = "live_activity_enabled"
OPT_LIVE_ACTIVITY_MINUTES = "live_activity_minutes"   # how long before the adhan it appears
DEFAULT_LIVE_ACTIVITY_MINUTES = 120
MIN_LIVE_ACTIVITY_MINUTES = 15
# iOS ends any Live Activity after 8 hours, so the lead time is capped well under that.
MAX_LIVE_ACTIVITY_MINUTES = 360
# Prefix: every prayer has its own tag (nida_next_prayer_fajr, ...), because an
# update may not change an activity's title. The bare tag is the one used
# before 2.5.8.
LIVE_ACTIVITY_TAG = "nida_next_prayer"
LIVE_ACTIVITY_SOON_MINUTES = 10      # "last stretch" colour switch + silent update
LIVE_ACTIVITY_LINGER_MINUTES = 5     # how long "Now" stays up after the adhan
# Progress-bar refresh while a card is up. The countdown itself runs on the
# phone; phase changes (start, last 10 minutes, adhan, end) push on their own.
LIVE_ACTIVITY_REFRESH_MINUTES = 15
# 2.5.8: one style per prayer, plus one for the moment the prayer time starts.
# The Companion app uses notification_icon_color both on this background and on
# the black Dynamic Island, so an icon colour must be readable on both.
# progress_bar_color_soon is the bar in the last LIVE_ACTIVITY_SOON_MINUTES.
LIVE_ACTIVITY_STYLES = {
    "fajr": {
        "icon": "mdi:weather-sunset-up",
        "background_color": "#16284F", "text_color": "#EAF0FF",
        "notification_icon_color": "#9DB8F2", "progress_bar_color": "#9DB8F2",
        "progress_bar_color_soon": "#EAF0FF",
    },
    "dhuhr": {
        "icon": "mdi:weather-sunny",
        "background_color": "#F6E7B4", "text_color": "#2E2408",
        "notification_icon_color": "#8F5E00", "progress_bar_color": "#8F5E00",
        "progress_bar_color_soon": "#2E2408",
    },
    "asr": {
        "icon": "mdi:weather-partly-cloudy",
        "background_color": "#5A3508", "text_color": "#FFEFD9",
        "notification_icon_color": "#F5B45C", "progress_bar_color": "#F5B45C",
        "progress_bar_color_soon": "#FFEFD9",
    },
    "maghrib": {
        "icon": "mdi:weather-sunset-down",
        "background_color": "#4A1635", "text_color": "#FFE9E2",
        "notification_icon_color": "#FF9A76", "progress_bar_color": "#FF9A76",
        "progress_bar_color_soon": "#FFE9E2",
    },
    "isha": {
        "icon": "mdi:weather-night",
        "background_color": "#0C0E20", "text_color": "#E8E6FA",
        "notification_icon_color": "#B9A8FF", "progress_bar_color": "#B9A8FF",
        "progress_bar_color_soon": "#E8E6FA",
    },
}
LIVE_ACTIVITY_STYLE_NOW = {
    "icon": "mdi:mosque",
    "background_color": "#6B4C0A", "text_color": "#FFF6DC",
    "notification_icon_color": "#F7DC8A",
}
DEFAULT_NOTIFY_LARGE_ICON_ENABLED = True

OPT_SONOS_ANNOUNCE_ENABLED = "sonos_announce_enabled"
DEFAULT_SONOS_ANNOUNCE_ENABLED = False

OPT_FADE_ENABLED = "fade_enabled"
DEFAULT_FADE_ENABLED = True
OPT_FADE_SECONDS = "fade_seconds"
DEFAULT_FADE_SECONDS = 2
FADE_SECONDS_MIN = 0
FADE_SECONDS_MAX = 10

OPT_PRE_ADHAN_DIP_ENABLED = "pre_adhan_dip_enabled"
DEFAULT_PRE_ADHAN_DIP_ENABLED = True
OPT_PRE_ADHAN_DIP_FACTOR = "pre_adhan_dip_factor"   # percent of the music's own level
DEFAULT_PRE_ADHAN_DIP_FACTOR = 70

# ─────────────────────────────────────────────────────────────────────────────
# Guest mode (2.0.45) — temporarily mute all scheduled adhan audio while
# visitors are around. When enabled, play_adhan, play_pre_adhan_jingle and
# speak_pre_adhan return early without playing. The explicit TEST services
# (play_test_sound, play_pre_adhan_test) are deliberately NOT gated: pressing
# a test button is a conscious user action, and being able to verify the
# setup while guest mode is on is useful. Manual toggle only — no auto-off
# timer (yet).
# ─────────────────────────────────────────────────────────────────────────────
OPT_GUEST_MODE_ENABLED = "guest_mode_enabled"
DEFAULT_GUEST_MODE_ENABLED = False
# Duration handling (2.0.46): the panel writes guest_mode_until =
# now + guest_mode_hours when the toggle goes on. services.py treats the
# mode as active while enabled AND until is in the future; a missing
# until means "on until manually switched off" (backward compat with a
# 2.0.45 toggle-on). Expiry is lazy — checked at fire time, no timer.
OPT_GUEST_MODE_HOURS = "guest_mode_hours"
OPT_GUEST_MODE_UNTIL = "guest_mode_until"
DEFAULT_GUEST_MODE_HOURS = 4

# ─────────────────────────────────────────────────────────────────────────────
# Duas (2.0.51). options[OPT_DUAS] is a list of dicts:
#   { "id": str, "name": str, "sound": rel_path or None,
#     "media_player": entity_id or "", "volume": int 0-100,
#     "trigger_entity": entity_id or "" }
# Each dua targets its OWN media player, independent of the global
# adhan_media_players — a sleep dua belongs on the bedroom speaker, not
# on every adhan target. Playback is manual-only (nida.play_dua service
# or the per-dua button entity from button.py) and deliberately ignores
# the sound modes: whoever presses the button wants to hear it.
# Sound files come from a second manifest on the same server as the
# adhan manifest (type "dua" → category "dua", folder dua/), fetched and
# downloaded on demand exactly like the other categories.
# 2.0.61 — trigger_entity: optional entity (binary_sensor, switch,
# input_boolean) that auto-plays the dua on its transition TO "on"
# (door/window opens, switch turns on). __init__.py subscribes state
# listeners for all configured trigger entities and calls play_dua,
# rate-limited per dua by the cooldown below so a bouncing contact
# sensor cannot machine-gun the playback.
# ─────────────────────────────────────────────────────────────────────────────
OPT_DUAS = "duas"
OPT_DUA_CATALOG_URL = "dua_catalog_url"
DEFAULT_DUA_CATALOG_URL = "https://nida.majikan.nl/sounds/dua/manifest.json"

OPT_JINGLE_CATALOG_URL = "jingle_catalog_url"
DEFAULT_JINGLE_CATALOG_URL = "https://nida.majikan.nl/sounds/jingles/manifest.json"

# Old default → new default. Both the bare and www hostnames shipped at
# various points, so both are listed.
LEGACY_CATALOG_URLS = {
    "https://majikan.nl/nida/adhan/manifest.json": DEFAULT_CATALOG_URL,
    "https://www.majikan.nl/nida/adhan/manifest.json": DEFAULT_CATALOG_URL,
    "https://majikan.nl/nida/dua/manifest.json": DEFAULT_DUA_CATALOG_URL,
    "https://www.majikan.nl/nida/dua/manifest.json": DEFAULT_DUA_CATALOG_URL,
}
SOUND_CATEGORY_DUA = "dua"
DEFAULT_DUA_VOLUME = 40
DUA_TRIGGER_COOLDOWN_SECONDS = 60

# ─────────────────────────────────────────────────────────────────────────────
# Random adhan (2.0.52). When enabled, play_adhan ignores the fixed
# sound_<category> choice and picks a random LOCALLY DOWNLOADED sound
# from the prayer's category (fajr prayers pick among fajr_adhan items,
# the rest among adhan items). Only downloaded files qualify — playing
# an undownloaded catalog entry would 404 at adhan time. Falls back to
# the configured sound when no candidates are available.
# ─────────────────────────────────────────────────────────────────────────────
OPT_RANDOM_ADHAN_ENABLED = "random_adhan_enabled"
DEFAULT_RANDOM_ADHAN_ENABLED = False

# ─────────────────────────────────────────────────────────────────────────────
# Notifications (Release B) — push notification at adhan time per prayer.
# Distinct from the pre-adhan reminders above: those fire BEFORE the adhan
# with their own minutes setting; these fire AT the adhan, alongside the
# audio playback, and route to user-chosen `notify.*` HA services.
# ─────────────────────────────────────────────────────────────────────────────
OPT_NOTIFY_ENABLED = "notify_enabled"
OPT_NOTIFY_TARGETS = "notify_targets"            # list of "notify.<x>" service paths
OPT_NOTIFY_TITLE = "notify_title"                 # string, supports no placeholders
OPT_NOTIFY_MESSAGE = "notify_message"             # string, supports [prayer] and [time]
OPT_NOTIFY_ENABLED_PREFIX = "notify_enabled_"     # per-prayer toggle, e.g. notify_enabled_fajr
# 2.0.90 — critical notifications, PER PRAYER (2.0.89 shipped this as one
# master switch; corrected before backend release since "critical" is a
# per-prayer choice, e.g. Fajr yes, the rest no). Mirrors
# OPT_NOTIFY_ENABLED_PREFIX: notify_critical_enabled_fajr, _dhuhr, etc.
# Only meaningful (and only shown in the panel) when the matching
# notify_enabled_<prayer> is also on; the adhan-time notify call gets
# extra `data` when set (see _critical_notify_data in scheduler.py).
# Jumu'ah is untouched — it has no critical option.
OPT_NOTIFY_CRITICAL_ENABLED_PREFIX = "notify_critical_enabled_"
# 2.0.95 — per-target opt-in for the Android TTS/alarm-stream workaround.
# Some OEMs (confirmed: Samsung, see scheduler.py's
# _tts_critical_notify_data docstring) deliberately block apps from
# overriding a regular notification's audio attributes, so a critical
# notification's `channel`/`importance` is silently ignored and it stays
# muted in silent mode / DND. The one thing that reliably rings through
# on those devices is a spoken TTS notification played over the alarm
# stream — a materially different experience (spoken message instead of
# a notification tone), so it's opt-in per notify.* target from the
# panel's target picker, not an automatic behaviour change. List of
# "notify.<x>" service paths, same shape as OPT_NOTIFY_TARGETS.
OPT_NOTIFY_TTS_WORKAROUND_TARGETS = "notify_tts_workaround_targets"

# Fallbacks used by the backend when the panel hasn't seeded language-
# specific defaults yet. EN-only on the backend; the panel localises
# at first-init time and writes the per-language strings into options.
# 2.4.0 — plain "Nida", no mosque emoji. Johann dropped it once the iOS
# Companion app icon was doing the visual identifying: the emoji was a
# stand-in for branding we now have properly, and it ate the start of
# every notification title.
#
# LEGACY_NOTIFY_TITLES holds the values earlier versions wrote into
# options.notify_title verbatim. __init__.py treats a stored title that
# exactly equals one of them as "never customised" and migrates it, the
# same trick services.py's _resolve_tts_message uses. A title the user
# actually typed is left alone.
DEFAULT_NOTIFY_TITLE_FALLBACK = PRODUCT_NAME
LEGACY_NOTIFY_TITLES = ("🕌 Nida",)
DEFAULT_NOTIFY_MESSAGE_FALLBACK = "It's [time] time for [prayer] prayer"

# 2.5.4 — the notify message gained a [time] placeholder so it can read
# "It's 16:45 time for Asr prayer". The panel seeds a per-language default
# into options.notify_message at first init, so most installs have the old
# time-less default sitting there as a stored value, where changing the
# panel default alone would never reach them. Map each former per-language
# default to its new "...with [time]..." form; __init__.py rewrites a
# stored message that still matches one of these exactly (same "untouched
# equals a known former default" rule as LEGACY_NOTIFY_TITLES). A message
# the user typed themselves matches nothing here and is left as it is.
LEGACY_NOTIFY_MESSAGES = {
    "It's time for [prayer] prayer": "It's [time] time for [prayer] prayer",
    "Het is tijd voor het [prayer]-gebed": "Het is [time] tijd voor het [prayer]-gebed",
    "حان وقت صلاة [prayer]": "الساعة [time]، حان وقت صلاة [prayer]",
    "[prayer] namazı vakti geldi": "Saat [time], [prayer] namazı vakti geldi",
    "Es ist Zeit für das [prayer]-Gebet": "Es ist [time] Uhr, Zeit für das [prayer]-Gebet",
    "C'est l'heure de la prière du [prayer]": "Il est [time], c'est l'heure de la prière du [prayer]",
    "Sudah tiba waktu solat [prayer]": "Pukul [time], sudah tiba waktu solat [prayer]",
    "Sudah waktunya salat [prayer]": "Pukul [time], sudah waktunya salat [prayer]",
    "[prayer] کی نماز کا وقت ہو گیا ہے": "[time] بجے، [prayer] کی نماز کا وقت ہو گیا ہے",
    "وقت نماز [prayer] فرا رسیده است": "ساعت [time]، وقت نماز [prayer] فرا رسیده است",
}

# ─────────────────────────────────────────────────────────────────────────────
# Jumu'ah (Friday prayer) — congregational Dhuhr on Friday. The prayer
# itself follows Dhuhr's time and isn't separately toggleable (it's
# religiously obligatory). The reminder below is the only configurable
# part: a notification N minutes before Dhuhr on Friday.
# ─────────────────────────────────────────────────────────────────────────────
OPT_JUMUAH_REMINDER_ENABLED = "jumuah_reminder_enabled"
OPT_JUMUAH_REMINDER_MINUTES = "jumuah_reminder_minutes"
OPT_JUMUAH_MESSAGE = "jumuah_message"            # supports [minutes]
# Targets just for the Jumu'ah reminder. Separate from the general
# notify_targets so the user can route the Friday-only reminder to a
# subset of devices (e.g. exclude family members for whom Jumu'ah
# isn't religiously required). Empty list → scheduler falls back to
# persistent_notification.
OPT_JUMUAH_TARGETS = "jumuah_targets"
DEFAULT_JUMUAH_MINUTES = 60
DEFAULT_JUMUAH_MESSAGE_FALLBACK = "Jumu'ah prayer is in [minutes] minutes"
JUMUAH_MIN_MINUTES = 30
JUMUAH_MAX_MINUTES = 120

# Speakers volume-test sound. Played by nida.play_test_sound on the
# configured adhan speakers. Ships at
# custom_components/nida/sounds/test/test_nasheed.mp3 — helpers.copy_sounds
# mirrors it to <config>/www/nida/sounds/test/test_nasheed.mp3 like the
# other sounds. If the file is missing the test will fail silently
# (media_player.play_media gets a 404).
#
# 2.3.3 — renamed from test_jingle.mp3. The bundled sound is a nasheed,
# not a jingle, and the panel row now says so; the filename lagged behind.
# Note for upgrades: helpers.copy_sounds only ADDS files, it never removes
# them, so an existing install keeps a stale www/nida/sounds/test/
# test_jingle.mp3 lying around after this. Harmless (nothing references
# it any more) but worth deleting by hand if you like a tidy www/.
TEST_SOUND_PATH = "test/test_nasheed.mp3"

# ─────────────────────────────────────────────────────────────────────────────
# Theme — panel-side preference, drives a CSS class on both the shadow root
# host and the body-portal overlay element. "auto" follows the user's OS
# preference via prefers-color-scheme. The integration backend doesn't act
# on this — it's purely a frontend rendering preference.
# ─────────────────────────────────────────────────────────────────────────────
OPT_THEME = "theme"
THEME_DARK = "dark"
THEME_LIGHT = "light"
THEME_AUTO = "auto"
DEFAULT_THEME = THEME_DARK

# ─────────────────────────────────────────────────────────────────────────────
# Default mp3 files shipped in sounds/<category>/.
# ─────────────────────────────────────────────────────────────────────────────
# 2.5.4 — voiced jingles: a pre-adhan jingle whose file name starts with this
# prefix already carries the spoken announcement (jingle + voice in one file,
# one per language: jingle_nida_<lang>.mp3). While one is the active jingle
# the separate pre-adhan TTS is skipped. Mirrored in the panel
# (VOICED_JINGLE_PREFIX / VOICED_JINGLE_FALLBACK_LANG in nida-panel.js).
VOICED_JINGLE_PREFIX = "jingle_nida_"
VOICED_JINGLE_FALLBACK_LANG = "en"
# Panel-written flag: the active voiced jingle follows the panel language.
OPT_PRE_ADHAN_JINGLE_FOLLOW_LANGUAGE = "pre_adhan_jingle_follow_language"

DEFAULT_SOUNDS = {
    SOUND_CATEGORY_FAJR_ADHAN: "adhan/adhan_fajr_ahmed_saeed_al-omrany.mp3",
    SOUND_CATEGORY_ADHAN: "adhan/adhan_day_ahmed_saeed_al-omrany.mp3",
    SOUND_CATEGORY_PRE_ADHAN_JINGLE: "pre_adhan_jingle/announcement.mp3",
}

# ─────────────────────────────────────────────────────────────────────────────
# Sensor entity_id-naamgeving
# ─────────────────────────────────────────────────────────────────────────────
SENSOR_ENTITY_PREFIX = "nida_"

HIJRI_FIELDS = ("date", "day", "month", "year", "holiday")

# ─────────────────────────────────────────────────────────────────────────────
# Islamic Calendar reminders (2.1.0) — four independent reminder types tied
# to fixed Hijri dates, distinct from the adhan/prayer-time notifications
# above. All four share one fire time and one target list; each has its own
# on/off toggle. Holidays is the only type with a lead-time concept (remind
# N days before, optionally a closer second reminder) — the other three fire
# on the day itself, matching the reference Android app this was ported from.
#
# Data source: Aladhan's /gToHCalendar/{month}/{year} endpoint (same API
# Nida already depends on for prayer timings — see coordinator.py) gives the
# Hijri day+month for every Gregorian date in a month, so a lookahead needs
# no extra dependency. Its own `holidays` field is deliberately NOT used:
# that's Aladhan's curated list of mostly-Sufi scholar-anniversary dates,
# not the handful of widely-observed occasions below. Instead the tables
# below are Nida's own fixed (month, day) list, matched against the looked-
# up Hijri date for each day in the lookahead window (see the calendar
# lookahead helper).
# ─────────────────────────────────────────────────────────────────────────────
OPT_CALENDAR_NOTIFY_TARGETS = "calendar_notify_targets"  # separate from OPT_NOTIFY_TARGETS
OPT_CALENDAR_FIRE_TIME = "calendar_fire_time"  # "HH:MM", all four types fire together
DEFAULT_CALENDAR_FIRE_TIME = "05:30"

OPT_CALENDAR_HOLIDAYS_ENABLED = "calendar_holidays_enabled"
OPT_CALENDAR_HOLIDAYS_LEAD_DAYS = "calendar_holidays_lead_days"
OPT_CALENDAR_HOLIDAYS_SECOND_ENABLED = "calendar_holidays_second_enabled"
OPT_CALENDAR_HOLIDAYS_SECOND_LEAD_DAYS = "calendar_holidays_second_lead_days"
DEFAULT_CALENDAR_HOLIDAYS_LEAD_DAYS = 7
DEFAULT_CALENDAR_HOLIDAYS_SECOND_LEAD_DAYS = 1
CALENDAR_LEAD_DAYS_MIN = 0
CALENDAR_LEAD_DAYS_MAX = 30

OPT_CALENDAR_ASHURA_ARAFAH_ENABLED = "calendar_ashura_arafah_enabled"
OPT_CALENDAR_WHITE_DAYS_ENABLED = "calendar_white_days_enabled"
OPT_CALENDAR_WEEKLY_SUNNAH_ENABLED = "calendar_weekly_sunnah_enabled"

# Weekly Sunnah fasting needs no Hijri lookup at all — pure Gregorian weekday
# check. date.weekday() convention: Monday=0 .. Sunday=6.
WEEKLY_SUNNAH_WEEKDAYS = (0, 3)  # Monday, Thursday

# Fixed Hijri (month, day) table for the "Holidays" reminder type. month is
# the 1-12 Hijri month number as returned by Aladhan (hijri.month.number).
# Eid al-Adha is tagged for day 10 only (the reminder date) — not the
# following days of Eid. name is EN-only for now, same convention as
# DEFAULT_NOTIFY_MESSAGE_FALLBACK/DEFAULT_JUMUAH_MESSAGE_FALLBACK above
# (backend fallback text; full i18n of notification bodies is a follow-up,
# not something this table blocks on).
ISLAMIC_HOLIDAYS = (
    {"month": 1, "day": 1, "key": "islamic_new_year", "name": "Islamic New Year"},
    {"month": 3, "day": 12, "key": "mawlid", "name": "Mawlid an-Nabi"},
    {"month": 10, "day": 1, "key": "eid_al_fitr", "name": "Eid al-Fitr"},
    {"month": 12, "day": 10, "key": "eid_al_adha", "name": "Eid al-Adha"},
)

# Ashura & Arafah fasting — a separate reminder type from Holidays above,
# even though Ashura (10 Muharram) falls in the same Hijri month as Islamic
# New Year (1 Muharram). 9/10/11 Muharram: the recommended day-before and
# day-after alongside Ashura itself (scholarly difference of opinion on
# which is preferred — Nida reminds for all three, same as the reference
# app, and leaves the choice to the user). 9 Dhul Hijjah: Day of Arafah.
ASHURA_ARAFAH_DATES = (
    {"month": 1, "day": 9, "key": "ashura_pre", "name": "Ashura fasting (9 Muharram)"},
    {"month": 1, "day": 10, "key": "ashura", "name": "Ashura fasting (10 Muharram)"},
    {"month": 1, "day": 11, "key": "ashura_post", "name": "Ashura fasting (11 Muharram)"},
    {"month": 12, "day": 9, "key": "arafah", "name": "Day of Arafah fasting"},
)

# White Days (Ayyam al-Beed) — 13th/14th/15th of EVERY Hijri month, not a
# single-occurrence date like the tables above. Recurs 12x/year.
WHITE_DAYS = (13, 14, 15)

# ─────────────────────────────────────────────────────────────────────────────
# Ramadan features (2.1.34) — see the changelog entry at the top of this file
# for the full rationale. Hijri month 9 = Ramadan (Aladhan's month.number).
# ─────────────────────────────────────────────────────────────────────────────
HIJRI_MONTH_RAMADAN = 9

# Imsak offset (was already a de-facto panel-written option key; this gives
# it a proper backend constant so scheduler.py's suhoor reminder can apply
# the same user-chosen "show it N minutes earlier" adjustment the Today
# card already displays, instead of the raw Aladhan Imsak time).
OPT_IMSAK_OFFSET_MIN = "imsak_offset_min"
DEFAULT_IMSAK_OFFSET_MIN = 0
IMSAK_OFFSET_MIN_MAX = 60

# Suhoor reminder — fires N minutes before the (offset-adjusted) Imsak time,
# Ramadan only. Reuses the general OPT_NOTIFY_TARGETS list (same targets as
# the adhan-time notifications) rather than a dedicated picker; falls back
# to persistent_notification when that list is empty, same convention as
# Jumu'ah/Islamic Calendar.
OPT_SUHOOR_REMINDER_ENABLED = "suhoor_reminder_enabled"
OPT_SUHOOR_REMINDER_MINUTES = "suhoor_reminder_minutes"
OPT_SUHOOR_REMINDER_MESSAGE = "suhoor_reminder_message"  # supports [minutes]
DEFAULT_SUHOOR_REMINDER_ENABLED = False
DEFAULT_SUHOOR_REMINDER_MINUTES = 30
DEFAULT_SUHOOR_REMINDER_MESSAGE_FALLBACK = "Suhoor ends in [minutes] minutes"
SUHOOR_REMINDER_MINUTES_MIN = 5
SUHOOR_REMINDER_MINUTES_MAX = 120

# Iftar reminder — same idea, N minutes before Maghrib, Ramadan only.
OPT_IFTAR_REMINDER_ENABLED = "iftar_reminder_enabled"
OPT_IFTAR_REMINDER_MINUTES = "iftar_reminder_minutes"
OPT_IFTAR_REMINDER_MESSAGE = "iftar_reminder_message"  # supports [minutes]
DEFAULT_IFTAR_REMINDER_ENABLED = False
DEFAULT_IFTAR_REMINDER_MINUTES = 10
DEFAULT_IFTAR_REMINDER_MESSAGE_FALLBACK = "Iftar is in [minutes] minutes"
IFTAR_REMINDER_MINUTES_MIN = 2
IFTAR_REMINDER_MINUTES_MAX = 60

# Optional auto-played dua AT Maghrib during Ramadan — reuses the existing
# nida.play_dua service (2.0.51) with a user-chosen dua id, so it behaves
# identically to pressing "Use" on that dua by hand (own media player, own
# volume, all already configured on the dua itself).
OPT_IFTAR_DUA_ENABLED = "iftar_dua_enabled"
OPT_IFTAR_DUA_ID = "iftar_dua_id"
DEFAULT_IFTAR_DUA_ENABLED = False

# Laylatul Qadr / last-10-nights — a fifth Islamic Calendar reminder type
# (odd nights of the last ten days of Ramadan), sharing OPT_CALENDAR_
# FIRE_TIME + OPT_CALENDAR_NOTIFY_TARGETS with the existing four types.
OPT_CALENDAR_LAYLATUL_QADR_ENABLED = "calendar_laylatul_qadr_enabled"
DEFAULT_CALENDAR_LAYLATUL_QADR_ENABLED = False
LAYLATUL_QADR_NIGHTS = (21, 23, 25, 27, 29)
LAYLATUL_QADR_DATES = tuple(
    {
        "month": HIJRI_MONTH_RAMADAN,
        "day": night,
        "key": f"laylatul_qadr_{night}",
        "name": f"Laylatul Qadr (night of {night} Ramadan)",
    }
    for night in LAYLATUL_QADR_NIGHTS
)

# ─────────────────────────────────────────────────────────────────────────────
# Fajr wake-up alarm (2.1.35), Ramadan only. Wakes the user
# OPT_FAJR_ALARM_MINUTES before Fajr (cooking/suhoor prep time) by
# activating a chosen HA scene with a smooth brightness ramp
# (scene.turn_on's own `transition` field, seconds — supported for scenes
# containing lights) and, independently, playing a wake sound either at
# the same moment or delayed until the light transition finishes. See
# scheduler.py for the trigger math and services.py-style playback calls
# (re-implemented locally there rather than importing services.py's
# private _play_media_safe/_set_volume_safe, per this codebase's existing
# convention of not importing underscore-prefixed names across modules).
# ─────────────────────────────────────────────────────────────────────────────
OPT_FAJR_ALARM_ENABLED = "fajr_alarm_enabled"
DEFAULT_FAJR_ALARM_ENABLED = False

OPT_FAJR_ALARM_MINUTES = "fajr_alarm_minutes"  # minutes BEFORE Fajr to wake
DEFAULT_FAJR_ALARM_MINUTES = 30
FAJR_ALARM_MINUTES_MIN = 5
FAJR_ALARM_MINUTES_MAX = 120

OPT_FAJR_ALARM_SCENE = "fajr_alarm_scene"  # entity_id of a scene.* entity, "" = none
DEFAULT_FAJR_ALARM_SCENE = ""

OPT_FAJR_ALARM_TRANSITION_MINUTES = "fajr_alarm_transition_minutes"
DEFAULT_FAJR_ALARM_TRANSITION_MINUTES = 15
FAJR_ALARM_TRANSITION_MINUTES_MIN = 1
FAJR_ALARM_TRANSITION_MINUTES_MAX = 60

FAJR_ALARM_SOUND_MODE_TOGETHER = "together"
FAJR_ALARM_SOUND_MODE_DELAYED = "delayed"
OPT_FAJR_ALARM_SOUND_MODE = "fajr_alarm_sound_mode"
DEFAULT_FAJR_ALARM_SOUND_MODE = FAJR_ALARM_SOUND_MODE_TOGETHER

# Independent wake sound — deliberately NOT the Fajr adhan sound (Johann's
# choice). rel_path comes from the Sound Library's existing
# pre_adhan_jingle category (see catalog.py); media_player + volume are
# this alarm's own, separate from adhan_media_players.
OPT_FAJR_ALARM_SOUND = "fajr_alarm_sound"
OPT_FAJR_ALARM_MEDIA_PLAYER = "fajr_alarm_media_player"
OPT_FAJR_ALARM_VOLUME = "fajr_alarm_volume"
DEFAULT_FAJR_ALARM_VOLUME = 40

# ─────────────────────────────────────────────────────────────────────────────
# Settings access (2.3.16) — Johann: "can we hide the settings from
# other users? We have admins, but can we also hide the settings from
# regular users and from other admins."
#
# Empty list  → every Home Assistant ADMIN may change Nida's settings.
# Non-empty   → ONLY the listed user ids may, admin or not. That is what
#               shuts out other admins.
#
# Read the honest limit before relying on this: it is not a security
# boundary against an admin. Any HA admin can open Nida's options flow from
# the Integrations page, edit .storage directly, or simply remove this
# allowlist again. What it genuinely buys you is that the panel's settings
# are out of sight and the websocket refuses their writes — enough to keep
# a household's other admins from changing prayer times or adhan volumes by
# accident, not enough to stop one who sets out to.
#
# Against NON-admins it is a real boundary, because they have none of those
# routes. And it closes a genuine hole: before this every logged-in user,
# admin or not, could call nida/update_settings and change everything.
OPT_SETTINGS_USERS = "settings_users"   # list of HA user ids
DEFAULT_SETTINGS_USERS: list[str] = []

# 2.3.18 — hide the Nida sidebar entry from non-admins entirely (Johann
# asked for this on top of the settings allowlist). Unlike that allowlist,
# this one is enforced by Home Assistant itself: require_admin on a
# registered panel is a core check, not something we police.
#
# Default False, i.e. unchanged behaviour. A prayer-times panel is
# genuinely useful to every member of a household, so turning it off for
# them is a household decision rather than a sensible default to impose
# on every install.
#
# Note what this canNOT do: HA has no per-user panel visibility, so an
# admin who is NOT on the settings allowlist still sees the sidebar entry.
# They just find the settings hidden once inside.
OPT_SIDEBAR_ADMIN_ONLY = "sidebar_admin_only"
DEFAULT_SIDEBAR_ADMIN_ONLY = False
