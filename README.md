# MOHU Hulladéknaptár

<img src="https://raw.githubusercontent.com/LouiS22/ha-mohu-hulladeknaptar/main/custom_components/mohu_hulladeknaptar/brand/icon.png" alt="Ikon" width="96">

Home Assistant integráció: a megadott cím hulladékszállítási napjai szenzorként, naptárként és öt grafikus kártyán. [English](README.en.md)

![Kártyák](images/kartyak.png)

> Nem hivatalos projekt, a MOHU-hoz nincs köze.

## Mely címekre működik?

Jelenleg **budapesti címekre**. Az adatok forrása a MOHU Budapest címkeresője ([mohubudapest.hu/hulladeknaptar](https://mohubudapest.hu/hulladeknaptar)), amely az aktuális hetet és az azt követő négy hetet adja meg.

A MOHU országos naptára ([mohu.hu/hu/hulladeknaptar](https://mohu.hu/hu/hulladeknaptar)) még nincs bekötve. Az adatforrások külön modulban vannak (`sources/`), így a többi rész módosítása nélkül hozzáadható.

## Telepítés

Legalább Home Assistant 2026.3 kell hozzá.

<!-- ha-marketplace:exclude-start -->
### Marketplace-ből (Home Assistant 2026.11-től)

A HACS a 2026.11-es verziótól Marketplace néven a Home Assistant része.

[![Megnyitás a Home Assistantban](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=LouiS22&repository=ha-mohu-hulladeknaptar&category=integration)

Vagy kézzel:

1. **Beállítások → Marketplace → Hozzáadás hivatkozásból**: a **GitHub-hivatkozás** mezőbe illeszd be ezt a címet: `https://github.com/LouiS22/ha-mohu-hulladeknaptar`. Ha még nem kapcsoltad össze a GitHub-fiókoddal, előbb ezt kéri.
2. Nyisd meg a listában a **MOHU Hulladéknaptár** bejegyzést, és válaszd a **Telepítés** gombot.
3. Ha a Home Assistant újraindítást kér, indítsd újra.

### HACS-szal (Home Assistant 2026.10-ig)

1. HACS → jobb felső menü → **Egyéni tárolók** → `https://github.com/LouiS22/ha-mohu-hulladeknaptar`, típus: **Integráció**.
2. Töltsd le a „MOHU Hulladéknaptár” integrációt, és indítsd újra a Home Assistantot.

### Kézzel

Másold a `custom_components/mohu_hulladeknaptar` mappát a Home Assistant `config/custom_components` mappájába, majd indítsd újra.
<!-- ha-marketplace:exclude-end -->

## Cím felvétele

[![Integráció hozzáadása](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=mohu_hulladeknaptar)

1. **Beállítások → Eszközök és szolgáltatások → Integráció hozzáadása → MOHU Hulladéknaptár**.
2. Válaszd ki a nyelvet, a kerületet, a közterületet, a házszámot és a megjelenítendő hulladékfajtákat.
3. **Frissítsd az oldalt**: számítógépen Ctrl+F5, telefonon zárd be teljesen, majd nyisd meg újra az alkalmazást. A kártyák ezután jelennek meg a választóban.

Több cím is felvehető, mindegyik külön eszköz lesz, és mindig csak a saját szállításait mutatja.

## Cím módosítása

**Beállítások → Eszközök és szolgáltatások → MOHU Hulladéknaptár**, a fogaskerék melletti ⋮ menüben **Újrakonfigurálás**. Az entitások azonosítója, a nyelv és az emlékeztető ideje változatlan marad, így az automatizmusokat és a kártyákat nem kell átírni.

## Entitások

| Entitás | Tartalom |
| --- | --- |
| Következő szállítás | a legközelebbi szállítás napja, attribútumban a hátralévő napok és a fajták |
| Kommunális, szelektív, kerti zöld, konyhai hulladék | a fajta következő napja és a további időpontok |
| Ki kell tenni | bekapcsol a szállítás előtti este (alapból 18:00), kikapcsol, ha kitetted, vagy reggel (alapból 8:00) |
| Kitéve | kapcsoló a soron következő szállításhoz, utána magától kikapcsol |
| Hulladéknaptár | naptár, fajtánként egy egész napos eseménnyel |
| Utolsó sikeres frissítés | diagnosztika |

Csak olyan fajta jelenik meg, amelyre a címen volt már kiírt szállítás. A később megjelenő fajta (például tavasszal a zöldhulladék) magától bekerül. A fajták, a nyelv és az emlékeztető ideje az integráció **Beállítás** gombjával módosítható.

A naptár 12 óránként frissül. Ha a MOHU oldala nem érhető el, a legutóbb mentett napok maradnak, három nap után pedig a Home Assistant jelzi a hibát.

## Nyelv

Minden magyarul indul, a Home Assistant nyelvétől függetlenül: a beállítás, az entitások neve, a naptár és a kártyák is. Az angol a beállítás első lépésében vagy később az integráció beállításaiban választható.

## Kártyák

A kártyák az integrációval együtt települnek, külön erőforrást nem kell felvenni. Előbb vegyél fel egy címet, enélkül a kártyák sem töltődnek be.

Az irányítópult szerkesztésekor a kártya hozzáadásánál válts a **Kártya szerint** fülre, és keress a „MOHU” szóra. Az **Entitás szerint** fülön a cím bármelyik entitását kiválasztva is megjelennek a javaslatok között.

| Kártya | Típus |
| --- | --- |
| Következő szállítás, lapozható, „Kitettem” gombbal | `custom:mohu-kovetkezo-card` |
| Havi naptár, a napokra koppintva részletekkel | `custom:mohu-naptar-card` |
| Szállítások listája hetekre bontva | `custom:mohu-lista-card` |
| Kukasor, koppintásra a fajta további időpontjai | `custom:mohu-kukasor-card` |
| Egysoros | `custom:mohu-egysoros-card` |

Minden beállítás elérhető a vizuális szerkesztőben:

| Kulcs | Jelentés | Alapérték |
| --- | --- | --- |
| `entity` | a cím „Következő szállítás” szenzora | az első cím |
| `types` | megjelenített fajták: `communal`, `selective`, `green`, `bio`, `other` | a címen elérhető összes |
| `title` | a kártya címe, üresen elrejthető | a kártya neve |
| `show_filter` | szűrőgombok a kártyán | naptár és lista: igen |
| `show_address` | cím megjelenítése | nem |
| `show_button` | „Kitettem” gomb | igen |
| `max_items` | ennyi szállítás látszik elsőre (lista) | 5 |
| `language` | `hu` vagy `en` | az integráció nyelve |

```yaml
type: custom:mohu-naptar-card
types:
  - selective
  - green
```

## Értesítés telefonra

Cseréld ki a két entitást és a telefonod nevét a sajátodra.

```yaml
alias: Kuka kitétele
triggers:
  - trigger: state
    entity_id: binary_sensor.CIM_ki_kell_tenni
    to: "on"
actions:
  - action: notify.mobile_app_TELEFON
    data:
      title: Ki kell tenni a kukát
      message: "{{ state_attr('binary_sensor.CIM_ki_kell_tenni', 'types') | join(', ') }}"
```

## Eltávolítás

1. **Beállítások → Eszközök és szolgáltatások → MOHU Hulladéknaptár**, a fogaskerék melletti ⋮ menüben **Törlés**. Ezzel a cím mentett naptára is törlődik.
2. Vedd le az irányítópultról a MOHU-kártyákat.
3. A Marketplace-ben (Home Assistant 2026.10-ig a HACS-ban) távolítsd el az integrációt, majd indítsd újra a Home Assistantot.

## Hibaelhárítás

- **Nem látszik az ikon:** a Marketplace és a HACS listájában letöltés előtt általános kép áll a helyén. A letöltés és a Home Assistant újraindítása után jelenik meg.
- **Tanúsítványhiba a beállításkor:** az ellenőrzés az első lépésben kikapcsolható. Ilyenkor a kapcsolat hitelessége nem garantált.
- **Nem jelenik meg a kártya frissítés után:** töltsd újra az oldalt, a mobilalkalmazásban pedig ürítsd a felület gyorsítótárát.
- Hibajelentéshez csatold az integráció letölthető diagnosztikáját, ebben a címed nem szerepel.

## Változások

A változatok leírása a [CHANGELOG.md](CHANGELOG.md) fájlban olvasható.

## Tesztek

Python 3.14 kell hozzájuk.

```
pip install pytest-homeassistant home-assistant-frontend
python -m pytest
```

## Köszönet

A MOHU Budapest címkeresőjének lekérdezési módját a [hacs_waste_collection_schedule](https://github.com/mampfes/hacs_waste_collection_schedule) és az [fkf-garbage-collection](https://github.com/amaximus/fkf-garbage-collection) projekt tette ismertté. A kártyák ikonjai: [Material Design Icons](https://pictogrammers.com/library/mdi/) (Apache 2.0).

## Licenc

[MIT](LICENSE)
