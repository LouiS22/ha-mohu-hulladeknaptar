"""Beállítás a felületről: nyelv, cím lépésenként, hulladékfajták."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TimeSelector,
)

from .const import (
    CONF_DISTRICT,
    CONF_EXCLUDED,
    CONF_HOUSE,
    CONF_LANGUAGE,
    CONF_REMINDER_END,
    CONF_REMINDER_START,
    CONF_SOURCE,
    CONF_STREET,
    CONF_TYPES,
    CONF_VERIFY_SSL,
    DEFAULT_LANGUAGE,
    DEFAULT_REMINDER_END,
    DEFAULT_REMINDER_START,
    DOMAIN,
    LANGUAGES,
    text,
    translation_key,
)
from .coordinator import address_key, open_source, sort_types
from .sources import (
    AddressNotFound,
    Choice,
    MohuBudapest,
    SourceConnectionError,
    SourceError,
    SourceSslError,
)

_LOGGER = logging.getLogger(__name__)

LANGUAGE_SELECTOR = SelectSelector(
    SelectSelectorConfig(
        options=LANGUAGES, translation_key="language", mode=SelectSelectorMode.LIST
    )
)


def _dropdown(choices: list[Choice]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[SelectOptionDict(value=c.value, label=c.label) for c in choices],
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _type_selector(types: list[str], language: str) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[SelectOptionDict(value=k, label=text(language, k)) for k in types],
            multiple=True,
            mode=SelectSelectorMode.LIST,
        )
    )


def _label(choices: list[Choice], value: str) -> str:
    return next((choice.label for choice in choices if choice.value == value), value)


class MohuConfigFlow(ConfigFlow, domain=DOMAIN):
    """Új cím felvétele."""

    VERSION = 1

    def __init__(self) -> None:
        """A lépések között megőrzött adatok."""
        self._language = DEFAULT_LANGUAGE
        self._data: dict[str, Any] = {CONF_SOURCE: MohuBudapest.key, CONF_VERIFY_SSL: True}
        self._districts: list[Choice] = []
        self._streets: list[Choice] = []
        self._houses: list[Choice] = []
        self._types: list[str] = []

    def _key(self, key: str) -> str:
        return translation_key(self._language, key)

    async def _ask[T](
        self, question: Callable[[MohuBudapest], Awaitable[T]], errors: dict[str, str]
    ) -> T | None:
        """Lekérdezés, a hibát az űrlapon jelezve."""
        try:
            async with open_source(
                self.hass, MohuBudapest.key, self._data[CONF_VERIFY_SSL]
            ) as source:
                assert isinstance(source, MohuBudapest)
                return await question(source)
        except SourceSslError:
            errors["base"] = self._key("invalid_certificate")
        except SourceConnectionError:
            errors["base"] = self._key("cannot_connect")
        except AddressNotFound:
            errors["base"] = self._key("address_not_found")
        except SourceError as err:
            _LOGGER.warning("A MOHU válasza nem értelmezhető: %s", err)
            errors["base"] = self._key("unexpected_response")
        return None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Nyelv és kapcsolat."""
        errors: dict[str, str] = {}
        if user_input is not None:
            self._language = user_input[CONF_LANGUAGE]
            self._data[CONF_VERIFY_SSL] = user_input[CONF_VERIFY_SSL]
            if districts := await self._ask(lambda s: s.districts(), errors):
                self._districts = districts
                return await self.async_step_district()
        return self.async_show_form(
            step_id=self._key("user"),
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_LANGUAGE, default=self._language): LANGUAGE_SELECTOR,
                    vol.Required(
                        CONF_VERIFY_SSL, default=self._data[CONF_VERIFY_SSL]
                    ): BooleanSelector(),
                }
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Meglévő bejegyzés címének módosítása."""
        entry = self._get_reconfigure_entry()
        self._language = entry.options.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
        errors: dict[str, str] = {}
        if user_input is not None:
            self._data[CONF_VERIFY_SSL] = user_input[CONF_VERIFY_SSL]
            if districts := await self._ask(lambda s: s.districts(), errors):
                self._districts = districts
                return await self.async_step_district()
        else:
            self._data = dict(entry.data)
        return self.async_show_form(
            step_id=self._key("reconfigure"),
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_VERIFY_SSL, default=self._data[CONF_VERIFY_SSL]
                    ): BooleanSelector()
                }
            ),
            errors=errors,
            description_placeholders={"address": entry.title},
        )

    async def async_step_district(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Kerület."""
        errors: dict[str, str] = {}
        if user_input is not None:
            district = user_input[CONF_DISTRICT]
            if streets := await self._ask(lambda s: s.streets(district), errors):
                self._data[CONF_DISTRICT] = district
                self._streets = streets
                return await self.async_step_street()
        return self.async_show_form(
            step_id=self._key("district"),
            data_schema=vol.Schema({vol.Required(CONF_DISTRICT): _dropdown(self._districts)}),
            errors=errors,
        )

    async def async_step_street(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Közterület."""
        errors: dict[str, str] = {}
        if user_input is not None:
            street = user_input[CONF_STREET]
            if houses := await self._ask(
                lambda s: s.houses(self._data[CONF_DISTRICT], street), errors
            ):
                self._data[CONF_STREET] = street
                self._houses = houses
                return await self.async_step_house()
        return self.async_show_form(
            step_id=self._key("street"),
            data_schema=vol.Schema({vol.Required(CONF_STREET): _dropdown(self._streets)}),
            errors=errors,
        )

    async def async_step_house(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Házszám."""
        errors: dict[str, str] = {}
        if user_input is not None:
            address = {**self._data, CONF_HOUSE: user_input[CONF_HOUSE]}
            await self.async_set_unique_id(address_key(address))
            # Újrakonfigurálásnál a saját cím maradhat, másik bejegyzésé nem lehet.
            if not (
                self.source == SOURCE_RECONFIGURE
                and self._get_reconfigure_entry().unique_id == self.unique_id
            ):
                self._abort_if_unique_id_configured(error=self._key("already_configured"))
            if schedule := await self._ask(lambda s: s.schedule(address), errors):
                self._data = address
                self._types = sort_types({k for kinds in schedule.values() for k in kinds})
                return await self.async_step_types()
        return self.async_show_form(
            step_id=self._key("house"),
            data_schema=vol.Schema({vol.Required(CONF_HOUSE): _dropdown(self._houses)}),
            errors=errors,
        )

    @property
    def _title(self) -> str:
        data = self._data
        street = _label(self._streets, data[CONF_STREET])
        house = _label(self._houses, data[CONF_HOUSE])
        return f"{data[CONF_DISTRICT]} Budapest, {street} {house}"

    async def async_step_types(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """A címen elérhető hulladékfajták kiválasztása."""
        errors: dict[str, str] = {}
        excluded: list[str] = []
        if self.source == SOURCE_RECONFIGURE:
            excluded = self._get_reconfigure_entry().options.get(CONF_EXCLUDED, [])
        if user_input is not None:
            if wanted := user_input[CONF_TYPES]:
                if self.source == SOURCE_RECONFIGURE:
                    return self._finish_reconfigure(wanted, excluded)
                return self.async_create_entry(
                    title=self._title,
                    data=self._data,
                    options={
                        CONF_LANGUAGE: self._language,
                        CONF_EXCLUDED: [k for k in self._types if k not in wanted],
                        CONF_REMINDER_START: DEFAULT_REMINDER_START,
                        CONF_REMINDER_END: DEFAULT_REMINDER_END,
                    },
                )
            errors[CONF_TYPES] = self._key("no_types")
        return self.async_show_form(
            step_id=self._key("types"),
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_TYPES, default=[k for k in self._types if k not in excluded]
                    ): _type_selector(self._types, self._language)
                }
            ),
            errors=errors,
            description_placeholders={"address": self._title},
        )

    def _finish_reconfigure(self, wanted: list[str], excluded: list[str]) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        # Az új címen most nem elérhető fajtákra vonatkozó korábbi döntés megmarad.
        kept = [k for k in excluded if k not in self._types]
        return self.async_update_reload_and_abort(
            entry,
            unique_id=self.unique_id,
            title=self._title,
            data=self._data,
            options={
                **entry.options,
                CONF_EXCLUDED: [*kept, *(k for k in self._types if k not in wanted)],
            },
            reason=self._key("reconfigure_successful"),
        )

    # Az angol szövegű lépések ugyanazt teszik.
    async_step_user_en = async_step_user
    async_step_reconfigure_en = async_step_reconfigure
    async_step_district_en = async_step_district
    async_step_street_en = async_step_street
    async_step_house_en = async_step_house
    async_step_types_en = async_step_types

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> MohuOptionsFlow:
        """Utólagos beállítások."""
        return MohuOptionsFlow()


class MohuOptionsFlow(OptionsFlowWithReload):
    """Nyelv, hulladékfajták és az emlékeztető ideje."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Egyetlen űrlap."""
        options = self.config_entry.options
        language = options.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
        excluded = options.get(CONF_EXCLUDED, [])
        # Ha a cím még nem töltődött be, csak a már kizárt fajták ismertek.
        coordinator = getattr(self.config_entry, "runtime_data", None)
        types = coordinator.data.types if coordinator and coordinator.data else []
        errors: dict[str, str] = {}

        if user_input is not None:
            if types and not user_input[CONF_TYPES]:
                errors[CONF_TYPES] = translation_key(language, "no_types")
            else:
                wanted = user_input.pop(CONF_TYPES, None)
                if wanted is None:
                    new_excluded = excluded
                else:
                    new_excluded = [
                        *(k for k in excluded if k not in types),
                        *(k for k in types if k not in wanted),
                    ]
                return self.async_create_entry(
                    data={**options, **user_input, CONF_EXCLUDED: new_excluded}
                )

        schema: dict[Any, Any] = {
            vol.Required(CONF_LANGUAGE, default=language): LANGUAGE_SELECTOR
        }
        if types:
            schema[
                vol.Required(CONF_TYPES, default=[k for k in types if k not in excluded])
            ] = _type_selector(types, language)
        schema[
            vol.Required(
                CONF_REMINDER_START,
                default=options.get(CONF_REMINDER_START, DEFAULT_REMINDER_START),
            )
        ] = TimeSelector()
        schema[
            vol.Required(
                CONF_REMINDER_END,
                default=options.get(CONF_REMINDER_END, DEFAULT_REMINDER_END),
            )
        ] = TimeSelector()
        return self.async_show_form(
            step_id=translation_key(language, "init"),
            data_schema=vol.Schema(schema),
            errors=errors,
        )

    async_step_init_en = async_step_init
