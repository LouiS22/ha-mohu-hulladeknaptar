# MOHU Waste Calendar

<img src="https://raw.githubusercontent.com/LouiS22/ha-mohu-hulladeknaptar/main/custom_components/mohu_hulladeknaptar/brand/icon.png" alt="Icon" width="96">

Home Assistant integration that shows the waste collection days of one address as sensors, a calendar and five dashboard cards. [Magyar](README.md)

![Cards](images/cards-en.png)

> Unofficial project, not affiliated with MOHU.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=LouiS22&repository=ha-mohu-hulladeknaptar&category=integration)

**Coverage:** Budapest addresses for now. Data comes from the MOHU Budapest address search ([mohubudapest.hu/hulladeknaptar](https://mohubudapest.hu/hulladeknaptar)), which covers the current week and the next four. The national calendar at mohu.hu is not connected yet.

**Install:** use the button, or in HACS add `https://github.com/LouiS22/ha-mohu-hulladeknaptar` as a custom repository of type Integration, download it, restart Home Assistant, then add the *MOHU Hulladéknaptár* integration. Requires Home Assistant 2026.3 or later.

**Change address:** open the ⋮ menu next to the gear icon and pick *Reconfigure*. Entity IDs stay the same.

**Remove:** delete the address in *Settings → Devices & services → MOHU Hulladéknaptár*, take the cards off your dashboards, then remove the integration in HACS and restart Home Assistant.

**Language:** Hungarian is the default. Choose English in the first setup step or later in the integration's options. It applies to entity names, calendar events and cards. A card can override it with `language: en`.

**Cards:** `custom:mohu-kovetkezo-card` (next collection), `custom:mohu-naptar-card` (month), `custom:mohu-lista-card` (list), `custom:mohu-kukasor-card` (bins), `custom:mohu-egysoros-card` (compact). They install with the integration and have a visual editor, where you can pick which waste types to show.

The [Hungarian README](README.md) lists every option.
