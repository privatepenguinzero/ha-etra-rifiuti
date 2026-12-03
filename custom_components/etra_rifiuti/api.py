"""Small client for the public collection calendar on www.etraspa.it."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import html
import re

import aiohttp

BASE = "https://www.etraspa.it"
CALENDAR_ENDPOINT = f"{BASE}/ajax/action/get-calendario-raccolta-per-zone-rifiuti-per-via"
HEADERS = {"User-Agent": "Mozilla/5.0 (HomeAssistant etra_rifiuti)"}
TIMEOUT = aiohttp.ClientTimeout(total=30)

_OPTION_COMUNE = re.compile(
    r"<option value='(COM-[^']+)' data-saniturl='([^']+)'>\s*([^<]+?)\s*</option>"
)
_ADDRESS_SELECT = re.compile(r'<select id="address-selector">(.*?)</select>', re.S)
_OPTION_VIA = re.compile(r'<option value="(VIA-[^"]+)">\s*([^<]+?)\s*</option>')
_MONTH_BLOCK = re.compile(r'<div id="data(\d{2})(\d{4})-content"[^>]*>(.*?)</table>', re.S)
_ROW = re.compile(r"<tr>\s*<td[^>]*>([^<]*)</td>\s*<td[^>]*>([^<]*)</td>\s*<td[^>]*>([^<]*)</td>", re.S)


class EtraError(Exception):
    """Raised when the ETRA site cannot be read."""


@dataclass(frozen=True)
class Collection:
    """One waste type collected on one day."""

    day: date
    waste: str
    zone: str


@dataclass
class Schedule:
    """Everything the site published for one address."""

    collections: list[Collection]
    months: set[tuple[int, int]]  # (year, month) published, even if empty

    def covers(self, day: date) -> bool:
        """True if the site has published the month of this day."""
        return (day.year, day.month) in self.months

    @property
    def zone(self) -> str | None:
        """Most frequent zone letter in the published calendar (e.g. "B")."""
        zones = [c.zone for c in self.collections if c.zone]
        return max(set(zones), key=zones.count) if zones else None

    def on(self, day: date) -> list[str]:
        """Waste types collected on a day."""
        return [c.waste for c in self.collections if c.day == day]


class EtraClient:
    """Read comuni, streets and the collection calendar."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, url: str, comune: str | None = None) -> str:
        cookies = {"comuneScelto": comune} if comune else None
        try:
            async with self._session.get(
                url, headers=HEADERS, cookies=cookies, timeout=TIMEOUT
            ) as resp:
                resp.raise_for_status()
                return await resp.text()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise EtraError(f"GET {url}: {err}") from err

    async def comuni(self) -> dict[str, tuple[str, str]]:
        """Return {comune id: (name, url slug)}."""
        page = await self._get(BASE + "/")
        out: dict[str, tuple[str, str]] = {}
        for cid, slug, name in _OPTION_COMUNE.findall(page):
            if cid == "COM-NULL-0":  # "ALTRI COMUNI" placeholder
                continue
            out.setdefault(cid, (html.unescape(name).strip(), slug))
        if not out:
            raise EtraError("no comuni found on the home page")
        return out

    async def vie(self, comune: str, slug: str) -> dict[str, str]:
        """Return {street id: street name} for a comune (empty if none listed)."""
        page = await self._get(
            f"{BASE}/{slug}/casa/ambiente/calendario-la-raccolta-differenziata", comune
        )
        block = _ADDRESS_SELECT.search(page)
        if not block:
            return {}
        return {vid: html.unescape(name).strip() for vid, name in _OPTION_VIA.findall(block.group(1))}

    async def calendar(
        self, via: str, civico: str, barrato: str, utenza: str
    ) -> Schedule:
        """Return the collections the site publishes (previous, current, next month)."""
        data = {"via": via, "civico": civico, "barrato": barrato, "tipoUtenza": utenza}
        try:
            async with self._session.post(
                CALENDAR_ENDPOINT, data=data, headers=HEADERS, timeout=TIMEOUT
            ) as resp:
                resp.raise_for_status()
                page = await resp.text()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise EtraError(f"calendar request: {err}") from err
        return parse_calendar(page)


def parse_calendar(page: str) -> Schedule:
    """Parse the HTML returned by the calendar endpoint."""
    out: list[Collection] = []
    months: set[tuple[int, int]] = set()
    for month, year, body in _MONTH_BLOCK.findall(page):
        months.add((int(year), int(month)))
        for day_txt, zone, waste in _ROW.findall(body):
            m = re.search(r"(\d{1,2})", day_txt)
            if not m or not waste.strip():
                continue
            try:
                day = date(int(year), int(month), int(m.group(1)))
            except ValueError:
                continue
            out.append(Collection(day, html.unescape(waste).strip(), zone.strip()))
    out.sort(key=lambda c: (c.day, c.waste))
    return Schedule(out, months)
