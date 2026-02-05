<!--
  Magyar nyelvű manual a hirdetésfigyelő rendszerhez.
  Cél: lépésről lépésre útmutató telepítéshez, konfigurációhoz és bővítéshez.
-->

# Hirdetésfigyelő – Magyar Manual

<!-- Rövid, érthető összefoglaló a rendszer céljáról. -->
Ez a manual bemutatja, hogyan futtasd és konfiguráld a hirdetésfigyelő rendszert,
amely magyar hardveres hirdetéseket monitoroz több piactérről és webáruházból.

## 1) Előfeltételek
<!-- Magyarázd el, milyen környezet szükséges a futtatáshoz. -->
- Python **3.11** szükséges.
- A `requests` és `beautifulsoup4` csomagok ajánlottak, de a rendszer fallback
i módot is tartalmaz minimális környezethez.

## 2) Telepítés
<!-- Lépésről lépésre telepítési útmutató. -->
1. Lépj be a projekt könyvtárába:
   ```bash
   cd hirdetesfigyelo
   ```
2. (Ajánlott) Hozz létre virtuális környezetet:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Telepítsd a függőségeket:
   ```bash
   pip install -r requirements.txt
   ```

## 3) Konfiguráció
<!-- A config.yaml szerkezetének bemutatása. -->
A beállítások a `config.yaml` fájlban találhatók.

- **`interval_seconds`**: a ciklusok közti idő (mp).
- **`filters`**:
  - `keywords`: kulcsszavak listája.
  - `min_price` / `max_price`: árhatárok (HUF).
  - `fuzzy_threshold`: 0–1 közötti hasonlósági küszöb.
- **`ntfy.url`**: az ntfy topic URL (pl. `https://ntfy.sh/tema`).
- **`sites`**: weboldalankénti beállítások.

## 4) Futtatás
<!-- Leírja a GUI és headless módot. -->
- GUI mód (ha van grafikus környezet):
  ```bash
  python main.py
  ```
- Headless mód (szerver vagy tesztelés):
  ```bash
  python main.py --once
  ```

## 5) Értesítések (ntfy)
<!-- Rövid leírás az ntfy működéséről. -->
Az értesítések HTTP POST-tal kerülnek elküldésre az `ntfy.url`-en megadott topicra.
Ha üresen hagyod, nem lesz értesítés.

## 6) Új weboldal hozzáadása
<!-- Útmutató a bővítéshez. -->
1. Hozz létre új fájlt a `sites/` mappában (pl. `ujoldal.py`).
2. Implementáld a `scrape(settings, session, logger)` függvényt.
3. Add hozzá a bejegyzést a `config.yaml` `sites` részéhez.

## 7) Hibakeresés
<!-- Tippek, mit nézz, ha gond van. -->
- Ellenőrizd a logokat (terminál vagy GUI log ablak).
- Ha egy oldal megváltozik, frissítsd a CSS szelektorokat.
- Proxy vagy hálózati korlátozás esetén előfordulhat, hogy a lekérések tiltva vannak.

## 8) Karbantartás
<!-- Általános tanácsok. -->
- Időnként töröld vagy archiváld a `data/seen.json` fájlt, ha újra akarod értesíteni
  a korábban látott hirdetésekről.
- Frissítsd a kulcsszavakat és árhatárokat az igényeid szerint.
