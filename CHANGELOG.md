# Változások

Verziószámozás: új funkciónál és törlésnél a második, javításnál a harmadik szám nő. A kiadás magától elkészül, amint a `manifest.json` új verziószáma a main ágra kerül, a leírása pedig az itteni szakasz.

## 0.2.1

- A kártyák akkor is betöltődnek, ha induláskor nem érhető el a MOHU oldala.
- Az utolsó cím törlése után a kártyák szkriptje azonnal eltűnik, nem csak a következő újraindításkor.
- Frissítés után a böngésző biztosabban az új kártyafájlt tölti be.
- A sikertelen lekérdezés hibaüzenete a választott nyelven jelenik meg.
- A manifest megadja, hogyan éri el az integráció az adatokat (`connectivity`), így a Marketplace szűrőjében is megtalálható.
- A README a Marketplace-es telepítéssel kezd, és gombbal nyitja meg a telepítést és a beállítást. A Marketplace-ben a telepítési rész nem jelenik meg.
- A tesztek a Home Assistant hivatalos tesztcsomagjára álltak át, és minden módosításkor maguktól lefutnak.

## 0.2.0

- A felvett cím az integráció menüjében, az Újrakonfigurálás ponttal módosítható. A régi cím napjai nem maradnak meg.
- Az emlékeztető másodpercre pontosan indul és áll le.
- A „Ki kell tenni” érzékelőnek van ikonja, eddig hiányzott.
- Az ikonok külön `icons.json` fájlból jönnek, ahogy a Home Assistant ajánlja.
- A leírásban szerepel a cím módosítása és az eltávolítás.

## 0.1.3

- A kommunális kuka sötétzöld lett.

## 0.1.2

- A kártyaválasztó az „Entitás szerint” fülön is felajánlja a kártyákat, ha az integráció valamelyik entitását választod.
- A kártyák régebbi böngészőkben is betöltődnek.

## 0.1.1

- A beállító ablakok és a hibajelzések is magyarul indulnak, akkor is, ha a Home Assistant nyelve más. Az angol az első lépésben választható.
- Az ikon a leírásban is látszik.

## 0.1.0

- Budapesti cím felvétele a felületről (kerület, közterület, házszám).
- Szenzorok, naptár, „Ki kell tenni” érzékelő és „Kitéve” kapcsoló.
- Öt kártya vizuális szerkesztővel.
- Magyar és angol nyelv.
