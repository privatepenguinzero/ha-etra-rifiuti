"""Config flow: comune -> street -> house number."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import EtraClient, EtraError
from .const import (
    CONF_BARRATO,
    CONF_CIVICO,
    CONF_COMUNE,
    CONF_COMUNE_NAME,
    CONF_COMUNE_SLUG,
    CONF_UTENZA,
    CONF_VIA,
    CONF_VIA_NAME,
    DOMAIN,
    UTENZA_DOMESTICA,
    UTENZA_NON_DOMESTICA,
)


def _dropdown(options: dict[str, str]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[SelectOptionDict(value=k, label=v) for k, v in options.items()],
            mode=SelectSelectorMode.DROPDOWN,
            sort=True,
        )
    )


# Selector option -> code the ETRA site expects.
UTENZE = {"domestica": UTENZA_DOMESTICA, "non_domestica": UTENZA_NON_DOMESTICA}


class EtraConfigFlow(ConfigFlow, domain=DOMAIN):
    """Pick the address whose calendar to follow."""

    VERSION = 1

    def __init__(self) -> None:
        self._client: EtraClient | None = None
        self._comuni: dict[str, tuple[str, str]] = {}
        self._vie: dict[str, str] = {}
        self._data: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        self._client = EtraClient(async_get_clientsession(self.hass))
        if not self._comuni:
            try:
                self._comuni = await self._client.comuni()
            except EtraError:
                return self.async_abort(reason="cannot_connect")

        if user_input is not None:
            cid = user_input[CONF_COMUNE]
            name, slug = self._comuni[cid]
            try:
                self._vie = await self._client.vie(cid, slug)
            except EtraError:
                self._vie = {}
            if self._vie:
                self._data = {CONF_COMUNE: cid, CONF_COMUNE_NAME: name, CONF_COMUNE_SLUG: slug}
                return await self.async_step_indirizzo()
            errors["base"] = "no_streets"

        schema = vol.Schema(
            {vol.Required(CONF_COMUNE): _dropdown({k: v[0].title() for k, v in self._comuni.items()})}
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_indirizzo(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            via = user_input[CONF_VIA]
            civico = str(user_input.get(CONF_CIVICO, "")).strip()
            barrato = str(user_input.get(CONF_BARRATO, "")).strip()
            utenza = UTENZE[user_input[CONF_UTENZA]]
            try:
                sched = await self._client.calendar(via, civico, barrato, utenza)
            except EtraError:
                errors["base"] = "cannot_connect"
            else:
                if not sched.collections:
                    errors["base"] = "no_calendar"
                else:
                    uid = f"{via}_{civico}{barrato}_{utenza}".lower()
                    await self.async_set_unique_id(uid)
                    self._abort_if_unique_id_configured()
                    street = self._vie[via].title()
                    num = f" {civico}{('/' + barrato) if barrato else ''}" if civico else ""
                    title = f"{street}{num}, {self._data[CONF_COMUNE_NAME].title()}"
                    return self.async_create_entry(
                        title=title,
                        data={
                            **self._data,
                            CONF_VIA: via,
                            CONF_VIA_NAME: self._vie[via],
                            CONF_CIVICO: civico,
                            CONF_BARRATO: barrato,
                            CONF_UTENZA: utenza,
                        },
                    )

        schema = vol.Schema(
            {
                vol.Required(CONF_VIA): _dropdown(self._vie),
                vol.Optional(CONF_CIVICO, default=""): str,
                vol.Optional(CONF_BARRATO, default=""): str,
                vol.Required(CONF_UTENZA, default="domestica"): SelectSelector(
                    SelectSelectorConfig(
                        options=list(UTENZE),
                        translation_key="utenza",
                        mode=SelectSelectorMode.LIST,
                    )
                ),
            }
        )
        return self.async_show_form(
            step_id="indirizzo",
            data_schema=schema,
            errors=errors,
            description_placeholders={"comune": self._data[CONF_COMUNE_NAME].title()},
        )
