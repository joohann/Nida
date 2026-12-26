"""Nida Live Activity — the next prayer on the lock screen and Dynamic Island.

Drives the Home Assistant Companion app's Live Activity (iOS 17.2+, HA Core
2026.7+) and the equivalent Android live update, both triggered by sending a
notify.mobile_app_* message with `live_update: true`. Every prayer has its own
tag; the previous prayer's card is cleared before the next one starts, so cards
never stack.

Lifecycle per prayer: the card appears LEAD minutes before the adhan, counts
down with the app's own chronometer (so we never push every second), switches
bar colour for the last 10 minutes, turns gold and reads "Now" at the adhan, and
is cleared a few minutes later. A coarse interval refreshes the progress bar in between.

The card layout belongs to the Companion app; Nida only chooses the text, the
colours, the icon and the timer. The title is documented as fixed for the life
of an activity, hence a tag per prayer: the title is the prayer's name. While a
chronometer runs the lock screen shows the timer instead of the message, so the
time of the prayer goes in `critical_text`, the corner label; the message is
only seen in the expanded Dynamic Island and at the adhan itself.

Changelog:
  2.5.8 (2026-12-26): Colours and an icon per prayer, and a gold card at the
                      adhan (LIVE_ACTIVITY_STYLES in const.py). The prayer's
                      name is the title, its time the corner label. A tag per
                      prayer. The progress bar drains again: it sent the
                      remaining time together with direction "decreasing",
                      which the iOS app inverts, so the bar filled up instead.
                      No bar any more once the prayer time has started.
  2.5.7 (2026-11-27): slots use prayer_times.coordinator_datetimes(), so an
                      Isha after midnight gets its card on the coming night.
                      The progress bar refreshes every 15 minutes instead of
                      every 5 (LIVE_ACTIVITY_REFRESH_MINUTES). The texts come
                      from the translation files (texts.py) instead of an own
                      table, and the prayer's name is written as the panel
                      writes it in Nida's language (Subuh, الفجر, ...).
  2.5.0 (2026-10-10): New file — Live Activity for the next prayer, with a day
                       card (Dhuhr/Asr) and a night card (Fajr/Maghrib/Isha),
                       prayer name + time in the corner, and texts in the
                       ten panel languages. Android also gets colour, group, channel
                       and the Nida logo. async_test() sends a preview card for
                       90 seconds, for the panel's test button.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import (
    async_call_later,
    async_track_point_in_time,
    async_track_time_interval,
)
from homeassistant.util import dt as dt_util

from .const import (
    DEFAULT_LIVE_ACTIVITY_MINUTES,
    DEFAULT_NOTIFY_LARGE_ICON_ENABLED,
    DOMAIN,
    LIVE_ACTIVITY_LINGER_MINUTES,
    LIVE_ACTIVITY_REFRESH_MINUTES,
    LIVE_ACTIVITY_SOON_MINUTES,
    LIVE_ACTIVITY_STYLE_NOW,
    LIVE_ACTIVITY_STYLES,
    LIVE_ACTIVITY_TAG,
    MAX_LIVE_ACTIVITY_MINUTES,
    MIN_LIVE_ACTIVITY_MINUTES,
    NOTIFY_CHANNEL,
    NOTIFY_GROUP,
    NOTIFY_LARGE_ICON_PATH,
    OPT_NOTIFY_LARGE_ICON_ENABLED,
    OPT_LIVE_ACTIVITY_ENABLED,
    OPT_LIVE_ACTIVITY_MINUTES,
    OPT_NOTIFY_TARGETS,
    PRAYERS,
)
from .coordinator import PrayerTimesCoordinator
from .prayer_times import coordinator_datetimes
from .scheduler import brand_image_url
from .texts import NidaTexts, async_get_texts

_LOGGER = logging.getLogger(__name__)

# Only the Companion apps can show a Live Activity; a TV or any other notify
# service would just get a plain notification.
_MOBILE_APP_PREFIX = "notify.mobile_app_"
_TEST_SECONDS = 90


def _tag(prayer: str) -> str:
    return f"{LIVE_ACTIVITY_TAG}_{prayer}"


def _clamp_minutes(raw) -> int:
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_LIVE_ACTIVITY_MINUTES
    return max(MIN_LIVE_ACTIVITY_MINUTES, min(MAX_LIVE_ACTIVITY_MINUTES, n))


class _Slot:
    """One prayer's window: card appears at `start`, adhan at `target`,
    card disappears at `end`."""

    __slots__ = ("prayer", "target", "start", "end")

    def __init__(self, prayer: str, target: datetime, start: datetime, end: datetime):
        self.prayer = prayer
        self.target = target
        self.start = start
        self.end = end


class NidaLiveActivity:
    """Plans and sends the next-prayer Live Activity."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        coordinator: PrayerTimesCoordinator,
    ) -> None:
        self.hass = hass
        self.entry = entry
        self.coordinator = coordinator
        self._unsub: list = []
        self._unsub_coordinator = None
        self._slots: list[_Slot] = []
        # (prayer, phase, refresh bucket) of the last payload sent, or None
        # when no card is up. Survives a re-plan so an options change does
        # not resend an identical card.
        self._last_key: tuple | None = None
        # Tag of the card on the phone, or None. After a restart it is unknown
        # which card is still up; _async_show handles that on its first card.
        self._last_tag: str | None = None
        self._shown_before = False
        self._unsub_test = None

    @callback
    def async_setup(self) -> None:
        self._unsub_coordinator = self.coordinator.async_add_listener(
            self.async_reschedule
        )
        self.async_reschedule()

    @callback
    def async_shutdown(self) -> None:
        self._cancel()
        if self._unsub_test is not None:
            self._unsub_test()
            self._unsub_test = None
        if self._unsub_coordinator is not None:
            self._unsub_coordinator()
            self._unsub_coordinator = None

    def _cancel(self) -> None:
        for unsub in self._unsub:
            unsub()
        self._unsub = []

    @callback
    def async_reschedule(self) -> None:
        """Re-plan from fresh timings/options, then sync to the current moment."""
        self._cancel()
        self._slots = self._build_slots()
        now = dt_util.now()

        if self._enabled():
            for slot in self._slots:
                soon = slot.target - timedelta(minutes=LIVE_ACTIVITY_SOON_MINUTES)
                for moment in (slot.start, soon, slot.target, slot.end):
                    if moment > now:
                        self._unsub.append(
                            async_track_point_in_time(
                                self.hass, self._async_tick, moment
                            )
                        )
            self._unsub.append(
                async_track_time_interval(
                    self.hass,
                    self._async_tick,
                    timedelta(minutes=LIVE_ACTIVITY_REFRESH_MINUTES),
                )
            )
        self.hass.async_create_task(self._async_sync())

    async def async_test(self) -> list[str]:
        """Show a preview card for the next prayer right now, regardless of
        the toggle or the lead time, and take it down again after 90 seconds.
        Returns the mobile app targets it was sent to."""
        targets = self._targets()
        if not targets:
            return []
        now = dt_util.now()
        lead = timedelta(
            minutes=_clamp_minutes(self.entry.options.get(OPT_LIVE_ACTIVITY_MINUTES))
        )
        upcoming = [s for s in self._slots if s.target > now]
        if upcoming:
            target, prayer = upcoming[0].target, upcoming[0].prayer
        else:
            # After Isha there is no prayer left in today's timings.
            first = self._slots[0] if self._slots else None
            prayer = first.prayer if first else PRAYERS[0]
            target = first.target + timedelta(days=1) if first else now + lead
        remaining = max((target - now).total_seconds(), 1)
        total = max(lead.total_seconds(), remaining)
        slot = _Slot(prayer, target, target - timedelta(seconds=total), target)
        texts = await async_get_texts(self.hass, self.entry)
        payload = self._build_payload(slot, "ahead", remaining, False, texts)

        if self._unsub_test is not None:
            self._unsub_test()
        self._last_key = ("test", "test", 0)
        await self._async_show(prayer, payload)
        self._unsub_test = async_call_later(
            self.hass, _TEST_SECONDS, self._async_end_test
        )
        return targets

    async def _async_end_test(self, _now) -> None:
        self._unsub_test = None
        await self._async_clear_if_up()
        # Put back the real card if a window is open right now.
        await self._async_sync()

    # ── planning ─────────────────────────────────────────────────────

    def _enabled(self) -> bool:
        return bool(self.entry.options.get(OPT_LIVE_ACTIVITY_ENABLED, False))

    def _targets(self) -> list[str]:
        return [
            t
            for t in (self.entry.options.get(OPT_NOTIFY_TARGETS) or [])
            if isinstance(t, str) and t.startswith(_MOBILE_APP_PREFIX)
        ]

    def _build_slots(self) -> list[_Slot]:
        data = self.coordinator.data or {}
        timings = data.get("data", {}).get("timings", {})
        if not timings:
            return []
        lead = timedelta(
            minutes=_clamp_minutes(
                self.entry.options.get(OPT_LIVE_ACTIVITY_MINUTES)
            )
        )
        linger = timedelta(minutes=LIVE_ACTIVITY_LINGER_MINUTES)

        # 2.5.7: the shared timestamps, so an Isha after midnight gets its
        # card on the coming night (prayer_times.py).
        stamps = coordinator_datetimes(self.coordinator)
        targets = []
        for prayer in PRAYERS:
            target = stamps.get(prayer.capitalize())
            if target is not None:
                targets.append((prayer, target))
        targets.sort(key=lambda p: p[1])

        slots: list[_Slot] = []
        for prayer, target in targets:
            start = target - lead
            # Never start before the previous card has been cleared, or the
            # clear would take the new card down with it.
            if slots:
                start = max(start, slots[-1].end)
            if start >= target:
                continue
            slots.append(_Slot(prayer, target, start, target + linger))
        return slots

    # ── sending ──────────────────────────────────────────────────────

    async def _async_tick(self, _now) -> None:
        await self._async_sync()

    async def _async_sync(self) -> None:
        """Make the card on the phone match the current moment."""
        if not self._enabled():
            await self._async_clear_if_up()
            return

        now = dt_util.now()
        index = next(
            (i for i, s in enumerate(self._slots) if s.start <= now < s.end), None
        )
        if index is None:
            await self._async_clear_if_up()
            return

        slot = self._slots[index]
        remaining = (slot.target - now).total_seconds()
        if remaining <= 0:
            phase = "now"
        elif remaining <= LIVE_ACTIVITY_SOON_MINUTES * 60:
            phase = "soon"
        else:
            phase = "ahead"
        bucket = (
            int(remaining // (LIVE_ACTIVITY_REFRESH_MINUTES * 60))
            if phase == "ahead"
            else 0
        )
        key = (slot.prayer, phase, bucket)
        if key == self._last_key:
            return

        # Same prayer = a refresh; a new prayer or phase change is worth a
        # normal-priority push so iOS actually delivers it on time.
        silent = self._last_key is not None and phase == "ahead" and (
            self._last_key[0] == slot.prayer and self._last_key[1] == "ahead"
        )
        texts = await async_get_texts(self.hass, self.entry)
        payload = self._build_payload(slot, phase, max(remaining, 0), silent, texts)
        self._last_key = key
        await self._async_show(slot.prayer, payload)

    def _build_payload(
        self,
        slot: _Slot,
        phase: str,
        remaining: float,
        silent: bool,
        texts: NidaTexts,
    ) -> dict:
        # Nida's language (the panel's choice, else HA's), see texts.py.
        time = slot.target.strftime("%H:%M")
        style = (
            LIVE_ACTIVITY_STYLE_NOW
            if phase == "now"
            else LIVE_ACTIVITY_STYLES[slot.prayer]
        )
        data: dict = {
            "tag": _tag(slot.prayer),
            "live_update": True,
            "notification_icon": style["icon"],
            "notification_icon_color": style["notification_icon_color"],
            "background_color": style["background_color"],
            "text_color": style["text_color"],
            "url": "/nida",
        }
        if phase == "now":
            message = texts.get("live_time_to_pray")
            data["critical_text"] = texts.get("live_now")
        else:
            message = texts.get("live_starts_at", time=time)
            data.update(
                {
                    # The lock screen shows the timer instead of `message`
                    # while a chronometer runs, so the time is in the corner.
                    "critical_text": time,
                    "chronometer": True,
                    "when": int(slot.target.timestamp()),
                    # The remaining time, so the bar drains by itself. No
                    # progress_bar_direction: "decreasing" would invert it.
                    "progress": int(remaining),
                    "progress_max": max(int((slot.target - slot.start).total_seconds()), 1),
                    "progress_bar_color": (
                        style["progress_bar_color_soon"]
                        if phase == "soon"
                        else style["progress_bar_color"]
                    ),
                }
            )
        # Android only (iOS ignores them): the accent colour, and the same
        # grouping/channel/logo as Nida's other notifications, so the live
        # update is labelled and styled as Nida's rather than plain Home
        # Assistant. The grouping keys are fixed values; see
        # _apply_notify_branding in scheduler.py for the reasoning.
        data["color"] = style["notification_icon_color"]
        data["group"] = NOTIFY_GROUP
        data["channel"] = NOTIFY_CHANNEL
        if bool(
            self.entry.options.get(
                OPT_NOTIFY_LARGE_ICON_ENABLED, DEFAULT_NOTIFY_LARGE_ICON_ENABLED
            )
        ):
            data["icon_url"] = brand_image_url(
                NOTIFY_LARGE_ICON_PATH,
                str((self.hass.data.get(DOMAIN) or {}).get("brand_rev") or ""),
            )
        if silent:
            data["silent"] = True
        return {"title": texts.prayer(slot.prayer), "message": message, "data": data}

    async def _async_show(self, prayer: str, payload: dict) -> None:
        """Send a card, after taking down the card of another prayer."""
        tag = _tag(prayer)
        if not self._shown_before:
            # First card since Home Assistant started: the previous prayer's
            # card, or one from before 2.5.8, can still be on the phone.
            self._shown_before = True
            previous = PRAYERS[PRAYERS.index(prayer) - 1]
            stale = [_tag(previous), LIVE_ACTIVITY_TAG]
        elif self._last_tag is not None and self._last_tag != tag:
            stale = [self._last_tag]
        else:
            stale = []
        self._last_tag = tag
        for old in stale:
            await self._async_clear(old)
        await self._async_send(payload)

    async def _async_clear(self, tag: str) -> None:
        await self._async_send({"message": "clear_notification", "data": {"tag": tag}})

    async def _async_clear_if_up(self) -> None:
        self._last_key = None
        if self._last_tag is None:
            return
        tag, self._last_tag = self._last_tag, None
        await self._async_clear(tag)

    async def _async_send(self, payload: dict) -> None:
        for target in self._targets():
            domain, service = target.split(".", 1)
            try:
                await self.hass.services.async_call(
                    domain, service, payload, blocking=False
                )
                _LOGGER.debug("Live Activity sent to %s: %s", target, payload.get("message"))
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Live Activity call failed on %s: %s", target, err)
