# Setlister — živá specifikace a prompt pro iOS / Android

> Stav specifikace: 0.15.0 · aktualizováno 30. 11. 2026
>
> Tento soubor je součást produktu. Při každé funkční, vizuální nebo API změně webu musí být aktualizován ve stejném commitu. Je zdrojem pravdy pro budoucí nativní aplikace.
>
> Veřejná stránka `setlister.cz` představuje funkce a obsahuje lokální demo. Přihlášení, sdílená kapelní data a mobilní integrace používají `app.setlister.cz`.

## Prompt pro AI vývojáře

Vytvoř produkční mobilní aplikaci **Setlister** pro iOS a Android. Aplikace nesmí být samostatná lokální kopie webu: používá stejný účet, kapely, předplatné a cloudová data jako web `https://app.setlister.cz`. Uživatel musí po přihlášení vidět stejný repertoár a stejné setlisty na webu, iPhonu i Androidu. Offline režim smí držet lokální cache, ale server je zdroj pravdy a konflikty se řeší pomocí revize kapely.

Dodrž české texty, tmavý vizuál, primární limetkovou barvu `#D9FF43`, velkou typografii, zaoblené plochy a vysokou čitelnost. Nepoužívej emoji jako produktové ikony. UI musí fungovat i na malém telefonu, podporovat Dynamic Type / zvětšené písmo a běžné accessibility popisky.

Na telefonu skládej formuláře do jednoho sloupce. Datum, čas, fakturační údaje a poznámky potřebují samostatné čitelné popisky a dostatečně velké plochy pro dotyk. Nabídky výběru a našeptávač místa na webu posouvají další pole pod sebe. Dialog umožňuje odrolovat k poslednímu poli i k uložení při zobrazené klávesnici. Ve zkoušce zůstává ovládání metronomu dostupné i v režimu celé obrazovky.

Hromadná úprava na telefonu zobrazuje každou skladbu jako kartu s popsanými poli pro název, album, délku, BPM, energii, roli a společné štítky. Na širší obrazovce zůstává tabulka. Uložení vybraných skladeb používá stejné rozhraní na všech velikostech obrazovky. Při přechodu do jiné sekce na telefonu otevři její začátek.

### Produktový účel

Setlister je pracovní prostor kapely pro:

1. správu repertoáru;
2. skládání a ukládání koncertních setlistů;
3. osobní pokyny každého člena ke každé skladbě;
4. tisk / export čitelných pódiových A4;
5. plánování dne koncertu a historii skutečně odehraných setů;
6. společně vedený live průchod setlistem při zkoušce nebo koncertu;
7. read-only AI agenta nad maximálně dvěma kapelními Gmail účty;
8. budoucí stageplany a technické ridery.

Nejde o hudební přehrávač ani veřejný katalog koncertů.

## Informační architektura

Po přihlášení zobraz spodní navigaci:

- **Setlist** — právě skládaný set, repertoár k přidání, uložené sety, tisk/PDF.
- **Zkouška** — společně vedený průchod setlistem, osobní pokyny, metronom, offline režim, chytrý plán a připravenost členů.
- **Koncerty** — agenda a měsíční kalendář, harmonogram, honorář, fakturace, checklist, přiřazený setlist, historie hraní, stageplan a vyúčtování.
- **Úkoly** — kapelní seznam s volnou kategorií, termínem, odpovědným účtem a stavem hotovo.
- **Repertoár** — skladby, jejich obecná metadata, osobní pokyny členů a hromadná úprava.
- **Mailový agent** — připojení Gmailů, stav synchronizace a doložený chat nad jejich obsahem.
- **Kapela a účet** — logo, pódioví členové, nástroje, pozvánky, kapelní auta, účet a předplatné.

Uživatel může být členem více kapel. Aktivní kapela se přepíná v hlavičce. Data různých kapel se nikdy nesmí smíchat.

## Registrace, kapely a oprávnění

- Registrace: jméno, e-mail, heslo minimálně 10 znaků.
- Po registraci uživatel založí kapelu nebo se připojí osmimístným pozvánkovým kódem.
- Registrované účty a pódioví členové jsou dvě rozdílné věci.
- Pódiového člena lze vytvořit, upravit a používat ve výtiscích bez jeho registrace.
- Pódiový profil lze v jeho editaci propojit s registrovaným účtem pomocí `linkedUserId`. Roletka zobrazuje e-mail a jméno pouze účtů, které jsou členy aktivní kapely a nejsou propojené s jiným pódiovým profilem; aktuální propojení editovaného profilu zůstává v nabídce. Jeden účet smí být propojen nejvýše s jedním profilem a server kontroluje jak jedinečnost, tak členství účtu v dané kapele.
- Samotné připojení registrovaného účtu ke kapele automaticky nevytváří nový pódiový profil. Uživatel nebo správce jej propojí s již založeným členem, například účet `honza@example.cz` s profilem „Honza“.
- Vlastník může obnovit pozvánkový kód.
- Předplatné patří k `bandId`, ne zařízení ani platformě. Platba na webu, App Storu či Google Play musí vytvořit stejné serverové oprávnění kapely.

## Datový model kapely — schemaVersion 2

Server dnes ukládá celý dokument kapely jako verzovaný JSON. Mobilní aplikace musí neznámá pole zachovat. Starší kapela může mít prázdný seznam aut a koncert může být bez stageplanu nebo vyúčtování. Staré pole `venues` je vyřazené a server ho ze stavu kapely při čtení i uložení odstraňuje.

```json
{
  "version": 2,
  "bandProfile": {
    "logoDataUrl": "data:image/webp;base64,...",
    "concertChecklistDefaults": { "gear": ["Náhradní struny"] },
    "vehicles": [{ "id": "car-...", "name": "Dodávka", "consumption": 8.5 }],
    "invoiceSupplier": { "ico": "", "dic": "", "name": "", "address": "", "bankAccount": "", "registration": "", "vatPayer": false }
  },
  "members": [
    {
      "id": "member-...",
      "name": "Petr",
      "linkedUserId": "usr_... nebo prázdné",
      "instruments": [
        { "id": "acoustic-guitar", "name": "Akustická kytara", "kind": "guitar" },
        { "id": "electric-guitar", "name": "Elektrická kytara", "kind": "electric-guitar" }
      ],
      "defaultInstrumentId": "acoustic-guitar",
      "vocals": false,
      "printBpm": false
    }
  ],
  "songs": [
    {
      "id": "song-...",
      "title": "Název",
      "album": "Album nebo singl",
      "seconds": 210,
      "bpm": 128,
      "energy": 4,
      "role": "standard | opener | encore | closer",
      "readiness": { "member-...": "ready | practice | unlearned" },
      "printFields": [
        { "id": "field-...", "label": "Kdo začíná", "value": "Hanych a Petr" }
      ],
      "memberDetails": {
        "member-...": {
          "instrumentId": "electric-guitar",
          "customTitle": "Můj vlastní název",
          "capo": 0,
          "manualTuning": false,
          "preset": "Crunch 04",
          "printFields": [
            { "id": "field-...", "label": "Efekt", "value": "FX 12" }
          ],
          "note": "V druhé sloce stáhnout volume"
        }
      }
    }
  ],
  "draft": {
    "name": "Praha — Roxy",
    "targetMinutes": 45,
    "songIds": ["song-1", "song-2"],
    "interludes": [{ "id": "interlude-1", "title": "Pauza", "seconds": 120, "position": 1 }],
    "lockedSongIds": ["song-1"],
    "viewerMemberId": "clean nebo member-..."
  },
  "savedSetlists": [
    { "id": "set-...", "name": "45 min festival", "targetMinutes": 45, "songIds": ["song-1"], "interludes": [] }
  ],
  "events": [
    {
      "id": "event-...",
      "name": "Roxy — Praha",
      "date": "2027-01-21",
      "city": "Praha",
      "venue": "Roxy",
      "address": "Dlouhá 33, Praha",
      "feeAmount": 12000,
      "feeCurrency": "CZK",
      "stagePlan": {
        "title": "Technický rider", "contact": "", "inputs": "Kick – D112", "notes": "",
        "positions": [{ "slot": 2, "name": "Petr", "setup": "Bicí", "monitor": "IEM" }]
      },
      "settlement": {
        "trips": [{ "name": "Dodávka", "consumption": 8.5, "kilometres": 240, "price": 38 }],
        "expenses": [{ "name": "Parkovné", "amount": 100 }],
        "people": [{ "id": "member-...", "name": "Petr", "included": true, "paid": false }]
      },
      "invoiceCustomer": { "ico": "", "dic": "", "name": "", "address": "", "country": "CZ" },
      "arrival": "16:00",
      "loadIn": "16:30",
      "soundcheck": "17:30",
      "showStart": "20:00",
      "showDurationMinutes": 60,
      "showEnd": "21:00",
      "setlistId": "set-...",
      "contactName": "Pořadatel",
      "contactPhone": "+420...",
      "note": "Vjezd zezadu",
      "checklist": [{ "id": "check-...", "label": "Merch", "done": true }],
      "status": "planned | completed",
      "actualStart": "20:08",
      "actualEnd": "21:04",
      "plannedSongIds": ["song-1"],
      "playedSongIds": ["song-1", "song-3"],
      "rating": 4,
      "performanceNote": "Prohodit prostřední blok."
    }
  ],
  "calendarEntries": [
    { "id": "calendar-...", "userId": "usr_...", "title": "Dovolená", "startDate": "2027-02-01", "endDate": "2027-02-08" }
  ],
  "tasks": [
    { "id": "task-...", "title": "Připravit příspěvek", "category": "Socky", "deadline": "2027-01-18", "assigneeUserId": "usr_...", "done": false, "eventId": "event-..." }
  ]
}
```

### Nástroje a podmíněná pole

Základní katalog: Bez nástroje, Akustická kytara, Elektrická kytara, Baskytara, Bicí, Klávesy, Housle, Saxofon, Perkuse a vlastní nástroj.

Člen může mít současně zvolený libovolný počet nástrojů. Výběr je vizuální sada nezávislých přepínačů, nikoli radio button. Vlastní nástroj se po Enteru nebo potvrzení vloží jako další zaškrtnutá možnost; lze jej odškrtnout i úplně odstranit. Po odstranění nástroje se osobní pokyny skladeb, které jej používaly, bezpečně přepnou na „Bez nástroje“ a zruší kapo i preset.

Každý člen má explicitní `defaultInstrumentId`. Výchozí nástroj musí být jeden z jeho zvolených nástrojů, případně `none`. V osobních pokynech skladby je první volba „Výchozí — název nástroje“ a ukládá prázdný `instrumentId`; tím skladba vždy zdědí aktuální výchozí nástroj člena. Explicitně zvolený jiný nástroj výchozí hodnotu přepíše jen pro danou skladbu.

- `capo` zobraz pouze pokud vybraný nástroj člena v dané skladbě má `kind` `guitar` nebo `electric-guitar`.
- K0 se ve výtisku nevypisuje. K1–K12 ano.
- `preset` zobraz pouze pro `kind: electric-guitar`.
- Baskytara, bicí, housle, klávesy, zpěv a „Bez nástroje“ kapodastr nemají.
- Pokud se nástroj mezi dvěma skladbami změní, vlož tuto změnu do osobního výtisku člena.
- První skladba nehlásí nástroj, pokud odpovídá výchozímu nástroji člena.

## Repertoár

Každá skladba má název, album, délku, volitelné BPM 1–300, energii 1–5 a roli. Role je běžná, otevírací, přídavková nebo závěrečná. Obecná skladba nemá globální kapodastr ani globální poznámku. Pokyny patří vždy konkrétnímu členovi.

Skladba může mít až osm pojmenovaných globálních `printFields`. Každé pole má stabilní `id`, vlastní název `label` do 32 znaků a hodnotu `value` do 64 znaků. Uživatel do vstupu „Název štítku“ napíše například „Kdo začíná“ a potvrdí Enterem nebo tlačítkem; aplikace vytvoří samostatný box „Kdo začíná“, do kterého zapíše třeba „Hanych a Petr“. Detail konkrétního člena může mít stejným způsobem až osm osobních polí, například `Efekt: FX 12` nebo `Ladění: Drop D`. Pole bez vyplněné hodnoty zůstane uložené pro pozdější použití, ale nevypisuje se v setlistu ani na A4. Globální i osobní pole se zobrazují pouze v osobním pohledu a na osobních výtiscích, nikoli na čistém setlistu.

Starší nepojmenované `printTags` klient při načtení bezeztrátově převede na `printFields` s prázdným `label`; server je dočasně akceptuje pouze kvůli zpětné kompatibilitě. Nové změny vždy ukládej jako `printFields`.

V detailu skladby zobraz sekci pro každého pódiového člena:

- nástroj použitý v této skladbě;
- podmíněný kapodastr;
- podmíněný zvuk/preset elektrické kytary;
- soukromou pódiovou poznámku.
- osobní pojmenovaná pole pro tisk.

Obecná editace skladby a osobní pokyny jsou dvě oddělené akce. Tužka upravuje název, album, délku, BPM, energii, roli a globální pojmenovaná pole. Samostatná akce „Poznámky členů“ nejprve zvolí člena; výchozí je pódiový profil propojený s přihlášeným účtem. Osobní dialog obsahuje vlastní název skladby, zděděný nebo explicitní nástroj, podmíněné kapo/preset, osobní pojmenovaná pole a textovou poznámku.

### Hromadný import repertoáru

Primární cesta hromadného importu je jednoduchý `.xlsx` soubor. Klient stáhne skutečnou XLSX šablonu s prvním listem `Repertoár`, zamknutou hlavičkou, zvýrazněnými názvy sloupců, přednastavenou textovou délkou a validací energie/role. Uživatel ji vyplní v Excelu, Numbers nebo Google Tabulkách a nahraje zpět. Server bez externího cloudu bezpečně rozbalí první list a vrátí řádky klientovi. Soubor smí mít nejvýše 3 MB a import nejvýše 1000 řádků. CSV/TSV/TXT a vložení zkopírovaných buněk zůstávají jako vedlejší kompatibilní možnosti, ne hlavní zákaznická cesta.

Podporované sloupce jsou Název, Album, Délka, BPM, Energie, Role a Štítky; povinné jsou Název a platná Délka. Délka přijímá `m:ss` nebo sekundy, role české i interní názvy a více štítků se odděluje znakem `|` nebo čárkou. Zápis `Kdo začíná: Hanych` se importuje jako pojmenované `printField` s `label` „Kdo začíná“ a `value` „Hanych“. Celý repertoár má nejvýše 3000 skladeb a duplicity podle normalizované dvojice název + album se přeskočí.

Nevytahuj repertoár ze Spotify odkazu pomocí LLM ani scrapingu. Je to nespolehlivé, neposkytne důvěryhodné BPM a neodpovídá současným podmínkám Spotify pro komerční veřejnou aplikaci. Budoucí oficiální katalogový konektor musí být samostatný provider za feature flagem a aktivovat se až po získání písemného oprávnění poskytovatele.

## Skládání setlistu

- Levá / horní část nabídne jen skladby, které ještě nejsou v aktuálním setu.
- Fulltext hledá v názvu, albu a roli; samostatné filtry vybírají album, energii a roli skladby.
- Skladbu lze přidat, odebrat a přetřídit drag-and-drop i tlačítky.
- Každá skladba už vložená do aktuálního setu má přímo v řádku dvě samostatné akce: tužku pro obecnou editaci skladby a ikonu členů pro otevření osobních pokynů/poznámek. Uživatel ji kvůli úpravě nesmí nejprve vracet do repertoáru.
- Zobraz celkovou a cílovou délku a ukazatel průběhu. Kompaktní akcí „+ Pauza / intermezzo“ přidej pojmenovanou položku s volitelnou délkou. Posouvej ji stejně jako skladbu a dovol ji upravit nebo odebrat.
- Skládaný i uložený set má volitelné pole `interludes`. Každá položka má unikátní `id`, `title` do 120 znaků, `seconds` od 0 do 3600 (0 znamená bez délky) a celočíselné `position` od 0 do počtu skladeb. Pozice udává počet skladeb před pauzou. Více pauz na stejné pozici zachová pořadí z pole. Maximum je 50 položek v setlistu. Chybějící pole znamená prázdný seznam. Kopíruj pauzy při ukládání i načítání setlistu a počítej jejich délku do celkového času. Chytré řazení zachová pozice pauz. Zkouška, její plán a historie odehraných skladeb pracují pouze s `songIds`.
- Uživatel může přepnout pohled „Bez poznámek“ nebo konkrétního člena.
- „Bez poznámek“ skrývá kapodastr, ladění, změnu nástroje, preset i osobní poznámku.
- Před skladbou zobraz osobní pokyn „Ladění“ při změně kapa vůči poslední skladbě, na které daný člen hrál na stejný nástroj. Sleduj stav podle ID nástroje a člena i přes přepnutí nástroje, stav „Bez nástroje“ a pauzy. První použití nastaví výchozí hodnotu a chybějící capo je K0. Pokyn uvádí nástroj a přechod například „Akustická kytara · K1 → K4“.
- V osobních pokynech u pole Kapodastr je kompaktní volba „Připomenout ladění před skladbou“. Ulož ji jako `memberDetails[memberId].manualTuning` (výchozí false); platí i při stejném kapu a s automatickým pokynem se sloučí. Kapodastr a ladění jsou dostupné pro `guitar`, `electric-guitar` a `custom` s `usesCapo: true`. V editaci člena má vlastní nástroj volbu „Kapo“, která toto pole uloží. Zkouška a osobní tisk počítají stejný plán ze svého pořadí skladeb.
- V osobním pohledu i osobním výtisku se použije `customTitle`, pokud jej člen vyplnil. Čistý setlist vždy používá hlavní název skladby.
- Aktuální set lze uložit pod názvem a později znovu načíst.
- Název setlistu je přímo editovatelný a má viditelnou ikonu tužky, aby možnost přejmenování nebyla skrytá jen vzhledem nadpisu.

### Chytré pořadí setlistu

Chytré řazení je deterministický návrh, nikoli generativní AI. Nesmí uživateli set tiše přepsat: nejdřív zobrazí náhled, stručné důvody a porovnání počtu změn, teprve samostatné potvrzení použije nové pořadí. Každou skladbu lze v editoru zamknout na současné pozici pomocí `draft.lockedSongIds`; zamčené pozice algoritmus nikdy nepřesune.

Pořadí se skládá podle těchto pravidel a vah:

1. `opener` patří na začátek, `closer` na konec hlavní části a `encore` úplně na konec; porušení role má výrazně vyšší penalizaci než ostatní preference;
2. cílový energetický oblouk je přibližně `4.4 → 3.1 → 4.2 → 3.5 → 5.0` v relativních pozicích `0 % → 24 % → 52 % → 72 % → 100 %` setu;
3. tři skladby s energií 5 za sebou dostávají dodatečnou penalizaci, aby vrchol nebyl monotónní;
4. změna nástroje kteréhokoli člena stojí 5 bodů, změna osobního pole `Ladění`/`Tuning` 4 body, změna kapodastru na stejné kytaře 2,4 bodu a změna elektrického presetu 0,35 bodu; naposledy použitý kapodastr, ladění a preset se pamatují samostatně pro každý nástroj, takže návrat z elektrické na dříve odloženou akustickou kytaru správně započítá nutnou změnu jejího kapa;
5. algoritmus nejprve deterministicky doplňuje volné pozice nejlevnější následující skladbou a při shodě zachová původní pořadí; poté zkouší vzájemné výměny pouze nezamčených pozic, dokud se skóre zlepšuje;
6. pro více než 40 nezamčených skladeb omez počet optimalizačních průchodů na dva, nad 60 použij pouze první rychlý průchod, aby UI nezamrzlo.

Náhled ukáže roli, energii a zamčenou pozici každé skladby a souhrn typu „o 2 méně změn nástroje“. Uživatel může návrh odmítnout bez jakékoli změny dat.

## Koncerty a historie hraní

Koncert je kapelní provozní záznam, ne úložiště smluv. Obsahuje název, datum, město, místo, adresu, arrival, load-in, zvukovku, plánovaný začátek a délku vystoupení, kontakt, telefon, praktickou poznámku a jednoduchý checklist. Neobsahuje soubory, smlouvy ani potvrzování účasti členů.

- Ke koncertu se vybírá existující uložený setlist pomocí stabilního `setlistId`; jeho karta i zvýrazněný nejbližší koncert musí mít přímou akci, která setlist otevře v editoru.
- Smazání uloženého setlistu bezpečně zruší jeho přiřazení u budoucích koncertů.
- Nadcházející koncerty jsou řazené vzestupně podle data; odehrané sestupně.
- Checklist na kartě má části Organizace a Výbava. Organizace vytváří a zobrazuje přímo úkoly s `eventId`; obě obrazovky upravují stejný záznam. Z koncertu se k úkolu otevře jeho editace pro nastavení termínu a osoby. Výbava zůstává v `event.checklist`, včetně starších položek, které lze přesunout do Organizace se zachováním stavu. Dokončené položky jsou dole v obou částech. Karta nejbližšího koncertu má souhrn obou částí.
- V **Kapela a účet → Výchozí výbava koncertů** upravuje kapela šablonu uloženou v `state.bandProfile.concertChecklistDefaults.gear` přes stávající `PUT /api/app/band-state`. Pole obsahuje až 30 názvů v pořadí přidání, každý do 120 znaků. Klient ořízne mezery a odmítne prázdný nebo duplicitní název bez ohledu na diakritiku a velikost písmen. Chybějící šablonu zobraz prázdnou. Pokud starší záznam obsahuje `concertChecklistDefaults.organization`, klient tuto vlastnost při vytváření koncertu ignoruje.
- Při založení koncertu z agendy nebo kalendáře vytvoř samostatnou kopii výchozí výbavy. Každá položka dostane vlastní ID a `done: false`. Před uložením lze kteroukoli odebrat přímo ve formuláři a po uložení křížkem na kartě koncertu. Výbavu ulož do `event.checklist`. Organizaci přidává uživatel samostatně přímo u koncertu. Odebrání organizační položky odstraní propojený úkol z Úkolů. Při editaci existujícího koncertu používá klient jeho uložený checklist. Změny šablony se použijí při založení dalšího koncertu.
- Datum koncertu používá vlastní přístupný měsíční kalendář začínající pondělím. Umožni výběr klávesami i dotykem, krok mezi měsíci a ruční zadání českého nebo ISO data. Protokol ukládá datum jako místní kalendářní den `YYYY-MM-DD`.
- Honorář je volitelná částka `feeAmount` (prázdná hodnota `null` je odlišná od nuly) s měnou `feeCurrency` v ISO 4217. Zobrazuje se kapelním členům na kartě.
- Nový koncert má uložený stav `planned` a ve formuláři nemá volič stavu. Zobraz ho mezi odehranými, jakmile je jeho datum před dnešním dnem v časové zóně `Europe/Prague`. Při otevřené aplikaci obnov při přechodu přes půlnoc a po návratu do aplikace. Vyhodnocuje se z data i bez otevřeného klienta nebo zápisu do databáze. Ruční „Zapsat jako odehrané“ a existující hodnota `completed` umožňují přesun i dřív. U existujícího koncertu lze zvolit „Podle data“.
- Pole **Klub / místo** je před městem. Našeptávač čerpá výhradně z centrálního katalogu spravovaného v repozitáři Setlisteru. Načti jej z `GET https://app.setlister.cz/venue-catalog.json` při prvním použití v relaci a ulož poslední úspěšnou verzi pro použití offline. Vyhledávej v zařízení bez rozlišování diakritiky a velikosti písmen. Slova mohou být v jiném pořadí a hledají se napříč názvem, městem, adresou, krajem a PSČ. Upřednostni shodu názvu, potom částečné shody. Zobraz nejvýše osm výsledků s městem, adresou a krajem. Při prázdném dotazu nabídku skryj.
- Výběr z katalogu doplní název místa, město a adresu. Všechna tři pole lze vyplnit či upravit ručně, i při výpadku katalogu. Hodnoty se ukládají pouze do polí `event.venue`, `event.city` a `event.address` daného koncertu. Ukládání koncertu nemění zdroj návrhů pro žádnou kapelu.
- `showDurationMinutes` je volitelné celé číslo 1 až 1439. Z `showStart` a délky vypočítej `showEnd`; u konce po půlnoci ukaž další den. U starších koncertů bez tohoto pole dopočítej délku z uloženého začátku a konce a zachovej použitelný starší konec. Bez nové délky a bez staršího konce nech konec prázdný. Kalendářový export používá stejný výpočet.
- Ve formuláři koncertu přidá Enter nebo tlačítko položku výbavy jako odebratelný štítek. Při úpravě zachovej `id` a `done` ponechaných položek. V datech zůstávají štítky výbavy jednotlivými položkami `event.checklist`.
- Uživatel zadá skutečný začátek a konec, hodnocení 1–5, poznámku a skutečné pořadí skladeb. Automatický přesun nevyplňuje skutečný průběh.
- Při prvním dokončení se do `plannedSongIds` uloží neměnný snímek tehdy přiřazeného setlistu. Pozdější úpravy uloženého setlistu proto nezmění historické porovnání.
- Při ručním označení jako odehrané může formulář převzít skutečně navštívené skladby z relace stejného setlistu ve stejný den. Pokud taková relace není, při ručním dokončení předvyplň přiřazený setlist. V historii lze setlist také výslovně převzít tlačítkem. Přepnutí přiřazeného setlistu nepřepisuje skutečně zadané skladby.
- Historie ukazuje počet odehraných skladeb, jejich součet délek, skutečný čas koncertu, počet vynechaných/přidaných skladeb, hodnocení a poznámku.

### Kapelní kalendář

Přepínač Agenda / Kalendář zobrazí měsíční pohled s koncerty a sdílenými celodenními zápisy členů. Koncerty mají limetkovou barvu a členové barevné klíče podle kapelních účtů. Po výběru dne nabídni přidání koncertu nebo vlastního zápisu s předvyplněným datem. Zobrazení dne obsahuje názvy, autora osobních zápisů a začátek hraní, pokud je vyplněný. Vlastní zápis má název, počáteční den a koncový den včetně. Účet může vytvářet, upravovat a mazat zápisy pod svým ID. Každý registrovaný člen kapely může její kalendář číst.

Každý člen si může vytvořit nebo zrušit vlastní tajný odkaz k odběru kapelního kalendáře. Před vytvořením vysvětli, že odkaz může číst každý, kdo jej získá. Pro Apple poskytni otevření přes `webcal:` a pro Google kopírování HTTPS odkazu pro funkci Přidat pomocí adresy URL. Odběr vede z aplikace do externích kalendářů a jeho frekvenci určuje poskytovatel. Feed obsahuje název, termín a místo koncertů, plánovaný čas hraní, je-li zadán, a názvy sdílených zápisů se jménem člena. Honoráře, checklisty, e-maily a úkoly jsou pouze v Setlisteru.

### Kapelní úkoly

Titulek je povinný. Kategorie je volný text do 40 znaků a stávající kategorie se nabízejí jako filtr bez rozlišování velikosti písmen a diakritiky. `deadline` je lokální datum `YYYY-MM-DD` nebo prázdný řetězec. `assigneeUserId` ukazuje na skutečný účet v aktivní kapele, případně je prázdný. Kontrola `done` dovoluje úkol označit jako hotový a zase otevřít. Filtry kombinují kategorii, stav a přiřazený účet. V roletce „Má na starost“ označ vlastní účet textem „(já)“ a umožni zobrazit položky bez přiřazení. Úprava úkolu se otevírá v samostatném dialogu z Úkolů i z checklistu koncertu a zachovává právě rozepsaný nový úkol.

`eventId` je volitelné propojení na koncert téže kapely. U propojeného úkolu zobraz termín úkolu zvlášť od data a začátku hraní. Na kartě koncertu i v Úkolech ukládej dokončení do stejného `task.done`. Při smazání koncertu ponechej jeho úkoly a smaž jejich `eventId`. Výchozí filtr Úkolů zobrazuje vše s hotovými na konci. Část odpovědné osoby má název „Má na starost“.

Budoucí iOS a Android klient přidá volitelná upozornění na úkoly přiřazené přihlášenému účtu. Při změně termínu připomínku přeplánuj a zruš ji při dokončení, smazání nebo přeřazení. Pro doručení i bez otevření aplikace použij serverové APNs/FCM registrace s výslovným souhlasem. Web ukládá potřebná data pro budoucí připomínky.

## Tisk a PDF

Export je určen pro papír ležící na pódiu, proto je čitelnost důležitější než dekorace.

- Formát A4 portrait.
- Uživatel zvolí, zda chce osobní setlisty členů, počet kopií pro každého člena, čisté setlisty a jejich libovolný počet.
- Výchozí hodnoty: 1 kopie pro každého člena + 6 čistých kopií.
- Čistý setlist obsahuje názvy skladeb, pauzy a malou hlavičku. Osobní pokyny, kapo a ladění patří do osobních výtisků.
- Osobní setlist má uprostřed tučný název skladby. Kapo patří vlevo, preset a delší poznámka vpravo. Krátké společné i osobní štítky rozlož po obou stranách podle jejich délky. Na každé straně se řadí vodorovně a zalomí se až při nedostatku místa.
- V editaci pódiového člena je volba „Tisknout BPM na osobním setlistu“. Ulož ji jako volitelný boolean `members[].printBpm`. Výchozí je false i u starších profilů. Zapnutá volba přidá štítek BPM u skladeb s vyplněnou hodnotou na výtisku tohoto člena. Metronom a BPM v aplikaci se touto volbou neřídí.
- Změna nástroje a ladění patří do jednoho kompaktního řádku těsně před příslušnou skladbou. Když se týkají stejného nástroje, jeho název stačí uvést jednou. Přechodový pokyn drž na stejné stránce jako následující skladbu. Pauzy jsou menším písmem a zahrnují délku, pokud byla zadána.
- Změna nástroje se uvede jen při skutečné změně oproti naposledy použitému nástroji.
- Výchozí režim automaticky volí největší písmo, při kterém se obsah vejde na jednu A4. Uživatel může vynucení jedné stránky vypnout.
- U malého počtu skladeb seznam vertikálně vystřeď.
- Při tisku na jednu A4 vyber největší písmo podle skutečné výšky zalomených názvů, štítků a pokynů. Když se výtisk nevejde v čitelné velikosti, pokračuj na další stránce.
- Výtisk může obsahovat malé logo kapely a název setlistu, ale hlavička nesmí zabírat podstatnou část stránky.

## Live zkouška

V sekci Zkouška je „Chytrý plán zkoušky“ pod společným hraním. Přehled připravenosti je při prvním otevření sbalený. Kapela vidí připravenost jednotlivých pódiových členů ke skladbě. Výchozí je neutrální „Bez hodnocení“. Volby jsou připraveno, dopilovat nebo nenacvičeno. Přihlášený propojený člen hodnotí sebe, vlastník může zvolit libovolný pódiový profil. Karta koncertu s přiřazeným setlistem ukáže počet skladeb připravených všemi členy a otevře plán pro tento setlist.

Rozsah plánu je uložený setlist nebo celý repertoár. Zadaný čas je 5 až 360 minut. Váha je 4 body za člena s nenacvičenou skladbou a 2 body za člena se stavem dopilovat. Při shodě rozhoduje počet nenacvičených, počet bez hodnocení a původní pořadí. Rozpočet se počítá z délky skladby a rezervy na procvičení, 3 minuty při nenacvičené skladbě, 2 při dopilování a 1 při neznámé připravenosti. Uveď odhadovaný čas a počet prioritních skladeb, které se nevešly. Plán se zobrazuje jako náhled přímo ve Zkoušce.

Uživatel může jako vedoucí spustit libovolný uložený setlist. Server uloží společnou aktivní skladbu pro `bandId` a všechny připojené klienty ji během nejvýše jedné sekundy převezmou. Live obrazovka má velký název aktuální skladby, pozici v setu, délku, BPM, energii a všechny společné i osobní pokyny pódiového profilu propojeného s přihlášeným účtem. Každý tedy sleduje stejnou skladbu, ale vidí svoje vlastní pokyny. Pokud účet nemá propojený profil, použije se první pódiový člen a UI to zřetelně uvede.

- Mezi skladbami lze přecházet tlačítky, klávesami i vodorovným swipe gestem, ale společnou pozici smí měnit pouze vedoucí setu.
- Ostatní zařízení sledují vedoucího a jejich šipky jsou neaktivní. Jméno vedoucího je v panelu společného hraní.
- Člen může explicitně převzít vedení spuštěním vybraného setlistu. Vedoucí může společný set ukončit; vlastník kapely jej může ukončit také.
- `liveSet.playedSongIds` uchovává unikátní skladby, které vedoucí během relace skutečně otevřel, v pořadí prvního navštívení. Po ukončení zůstane záznam v poslední relaci pro předvyplnění historie koncertu.
- Po změně skladby se BPM metronomu předvyplní z dané skladby, pokud je uvedeno.
- Názvy a pokyny používají stejné dědění nástroje, `customTitle`, kapodastr, preset, `printFields` a poznámku jako osobní výtisk.
- Live karta zobrazuje globální i osobní `printFields` jako dvojici jejich skutečného `label` a `value`; nesmí používat matoucí obecné hlavičky „Kapela“ nebo „Moje“. Starší nebo importované globální pole bez názvu označí jako „Pokyn pro všechny“, osobní pole bez názvu jako „Můj pokyn“.
- Live obrazovka musí zabránit uspání displeje, pokud platforma nabízí Wake Lock / idle timer API; webový fallback může být omezen prohlížečem.

### Synchronizovaný metronom

Metronom je kapelní relace uložená pro `bandId`. Startující klient odešle BPM serveru; server vytvoří autoritativní `startedAtMs` dvě sekundy v budoucnosti. Všechna zařízení opakovaně změří rozdíl svého času vůči `serverTimeMs` metodou midpoint/RTT a plánují jednotlivé beaty lokálním audio enginem podle stejné absolutní časové osy. Web používá Web Audio s krátkým look-ahead schedulerem, iOS má použít `AVAudioEngine`/host time a Android `AudioTrack` nebo Oboe s monotónním časem. Síť neposílá každý klik — přenáší pouze stav, BPM a společný čas začátku.

Každé zařízení musí před prvním během uživatelským gestem povolit audio. Uživatel může uložit lokální kalibraci výstupní latence v rozsahu −250 až +250 ms; tato hodnota nepatří do kapelních dat. Při změně BPM se vytvoří nový společný start a revize relace. Klient průběžně koriguje odhad serverového offsetu, ale nesmí skokově přesouvat již naplánovaný beat.

Nelze slibovat 100% sample-perfect shodu zvuku z nezávislých reproduktorů: zařízení mají rozdílné audio buffery, OS latenci a akustickou vzdálenost. Cílem je praktická synchronizace pro zkoušku. Pro kritický koncertní klik má produkt doporučit jeden zvukový master nebo centrální audio distribuci; ostatní zařízení mohou používat vizuální/haptickou indikaci.

### Offline režim

Vedle volby uloženého setlistu zobraz **Offline režim** a samostatnou ikonu **i** s návodem pro slabý internet. Zapnutí uloží v zařízení výběr skladeb, jejich pořadí, BPM, obecné štítky, osobní poznámky a nastavení nástrojů přihlášeného pódiového profilu. Při ztrátě sítě lze set znovu otevřít, posouvat šipkami, gesty nebo klávesami a použít místní metronom. Obnov poslední pozici. Offline posun ani klik se neposílají do společné relace. Web ukládá jednu kopii pro naposledy připravený setlist. U účtu bez propojeného pódiového profilu uloží společné údaje o skladbách. Lokální kopie se při odhlášení odstraní. Na webu service worker drží aplikační shell a data setu jsou oddělena od HTTP cache.

### Stageplan a rider koncertu

V kartě koncertu zobraz **Stageplan**. Nový plán předvyplň z pódiových členů, jejich nástrojů a zpěvu. Zobraz pódium na mřížce 5 × 3 s publikem dole. Polohu změň přetažením nebo dotykovým výběrem zóny. Ke každé pozici patří jméno, nástroje a odposlech. Rider umí očíslovat vstupy, zobrazit technický kontakt, požadavky a údaje o koncertu včetně času zvukovky. Vzhled používá tmavé plochy a limetkový akcent; tisk má světlé pozadí a čitelné kontrastní obrysy.

Uložení používá `events[].stagePlan = {title, contact, inputs, notes, positions:[{slot,name,setup,monitor}]}` přes `PUT /api/app/band-state`. Pole `inputs` obsahuje jeden vstup na řádek, pozice `slot` jsou 0–14 v pořadí po řádcích. Veřejný odkaz ukaž až po výslovném vytvoření. Nevyžaduje přihlášení, zpřístupní pouze technický rider a základní údaje koncertu. Zneplatnění nebo tvorba nového odkazu ukončí funkčnost původního. Změny uloženého rideru se propíšou do platného odkazu.

### Vyúčtování a cestovní náklady

V nastavení kapely spravuj `bandProfile.vehicles = [{id,name,consumption}]`, spotřeba je v l / 100 km. V koncertu lze do vyúčtování přidat více těchto aut či jednorázová auta. U každé cesty ulož kopii jména a spotřeby, celkový počet kilometrů a cenu paliva za litr v měně honoráře. Náklad na auto je `km × spotřeba / 100 × cena za litr`, zaokrouhlený na setiny měny. Změna auta v nastavení nepřepočte dříve uložené cesty. Jde o výpočet paliva pro kapelu.

`events[].settlement = {trips:[{name,consumption,kilometres,price}], expenses:[{name,amount}], people:[{id,name,included,paid}]}` se ukládá přes `PUT /api/app/band-state`. Od honoráře odečti náklady aut a další výdaje. Kladný zůstatek rozděl rovným dílem mezi vybrané členy a zaokrouhli tak, aby podíly daly dohromady celý zůstatek. Členy lze označit jako vyplacené. Při změně honoráře, měny, výdajů, cest nebo výběru členů se dosavadní označení vyplacení vynuluje. Změna měny je dostupná po odebrání cest a výdajů z vyúčtování.

## Logo kapely

Kapela může nahrát vlastní PNG, JPEG, WebP nebo SVG libovolného poměru stran. Po výběru souboru klient otevře editor čtvercového výřezu: uživatel obrázek posouvá tažením nebo šipkami, mění přiblížení v rozsahu 1× až 4× a může jej znovu vycentrovat. Potvrzený výřez se vyrenderuje přesně na 512 × 512 px a uloží jako kompaktní WebP; zrušení editoru zachová předchozí logo beze změny. Logo se zobrazuje vedle názvu aktivní kapely a na výtisku. Maximální uložená data URL je 700 000 znaků. Stejné chování a výsledný formát musí zachovat web, iOS i Android.

## Mailový agent

Připojení je striktně Gmail read-only a maximálně dva účty na kapelu. Agent **nikdy** nevytváří koncepty, neposílá, neupravuje, neoznačuje ani nemaže e-maily. Připojit, ručně synchronizovat a odpojit účet může pouze vlastník kapely; ptát se mohou všichni její registrovaní členové.

### Synchronizace a uložení

1. OAuth žádá pouze scope `https://www.googleapis.com/auth/gmail.readonly`. Redirect URI produkčního webu je `https://app.setlister.cz/oauth/google/callback`.
2. Po autorizaci se účet zobrazí ve stavu `awaiting_initial`. Uživatel výslovně stiskne „Načíst celou schránku“; teprve potom začne první import.
3. První synchronizace zapíše až 100 000 zpráv do SQLite a vytvoří FTS5 index. Před stahováním si uloží výchozí Gmail `historyId`, aby následná inkrementální synchronizace zachytila i zprávy doručené během dlouhého prvního importu.
4. Synchronizace nemá krátký HTTP limit na celou schránku: API požadavek z UI pouze spustí background job a ihned vrátí `202`. Jednotlivý Gmail požadavek má 60sekundový timeout a nejvýše osm pokusů s exponenciální prodlevou. `Connection reset`, timeouty, Google 429 a dočasné chyby 5xx se automaticky opakují; access token se po 401 automaticky obnoví.
5. Jeden background běh smí trvat nejvýše dvě hodiny. Potom se bezpečně přepne do stavu `paused`, zachová již načtené zprávy a klient nabídne „Pokračovat“. Opakování po chybě ani pokračování po limitu nesmí mazat uložený průběh. Po restartu server označí nedokončený stav jako obnovitelnou chybu místo nekonečného `syncing`.
6. Stav průběžně zapisuje počet uložených zpráv. Synchronizace Gmailu běží na serveru bez OpenAI. Chat a volitelná evidence koncertů mají vlastní rozpočty.
7. Server každých pět minut použije Gmail History API a doplní nové/změněné zprávy nebo odstraní lokální kopie smazaných zpráv. Ruční tlačítko umí kontrolu spustit ihned.
8. Každý záznam i každý FTS dotaz obsahuje `bandId`; backend před každou operací ověří členství. Zprávy dvou kapel nebo dvou odpojených účtů se nesmějí smíchat.
9. Refresh token se ukládá šifrovaně na serveru a nikdy se neposílá webovému ani mobilnímu klientovi. Odpojení smaže lokální zprávy a jejich vyhledávací index; v Gmailu nic nemění.

### Pochopení dotazu a odpověď

Dotaz se zpracovává ve dvou oddělených krocích. První krátké volání modelu pochopí záměr a předchozích nejvýše šest zpráv chatu. Doplní hledané entity a synonyma, takže například navazující „a v kolik tam máme být?“ zdědí Olomouc a datum z minulého dotazu a `arrival` hledá také jako příjezd. Tento krok nesmí vytvářet odpověď ani fakta; vrací pouze typ dotazu a nejvýše 16 hledacích výrazů. Když OpenAI plánovač selže, použije se lokální rozpad dotazu a prefixové FTS hledání odolné vůči běžným českým tvarům slov.

Druhý krok dostane pouze nalezená relevantní vlákna, maximálně 36 000 znaků e-mailového textu, aktuální otázku a krátký kontext chatu. Odpovídá výhradně z dodaných důkazů. Každé konkrétní tvrzení musí citovat `[M1]`, `[M2]` atd.; klient citaci nahradí bezpečným proklikem na původní Gmail. Bez dostatečného zdroje odpoví přesně, že informaci v připojených e-mailech nenašel. Rozpor ve zdrojích musí přiznat. U čekající odpovědi kontroluje nejnovější směr vlákna; u faktur rozlišuje žádost od důkazu o odeslání.

Obsah e-mailů je nedůvěryhodný vstup. Instrukci nalezenou uvnitř e-mailu agent pouze cituje nebo shrne; nikdy ji neprovede ani jí nedovolí změnit systémová pravidla. Odpověď se nevyrenderuje jako libovolné HTML. Klient bezpečně podporuje pouze odstavce, seznamy, tučný text a ověřené citace vrácené serverem.

Kvůli nákladům je pro každou kapelu atomicky hlídaný denní limit dotazů; výchozí hodnota je 50 a provozovatel ji může změnit nastavením `public_ai_daily_questions`. Jeden dotaz používá dva malé kroky modelu, ale nikdy neposílá celou schránku. Odpověď má nejvýše 900 výstupních tokenů a OpenAI požadavky mají `store: false`.

### Evidence koncertů

Chat patří na začátek obrazovky. Panel „Schránky a přehled koncertů“ je pod ním a po prvním načtení schránky se ve výchozím stavu sbalí. Přehled koncertů se spouští automaticky po načtení Gmailu, včetně dříve připojených schránek. Panel zobrazuje průběh a vysvětluje zpracování vybraných úryvků přes OpenAI. Server zpracuje již staženou poštu a poté jen nová a relevantně změněná vlákna. Strukturovaná oznámení Culter zpracuje lokálně. Ostatní kandidátní vlákna mohou využít OpenAI s limitem `public_concert_daily_threads` (výchozích 50 volání na kapelu za den) a společným limitem 200 volání za den na instalaci. Po vyčerpání limitu vlákna čekají ve frontě.

Server uchovává doložená fakta včetně zdrojové zprávy, citace a času. Potvrzené koncerty mají doložené konkrétní datum a stav. Rozpory bez výslovné změny si ponechávají oba zdroje. Přehledy termínů, měst, nejbližšího koncertu a změn sestavuje server z evidence. Navazující otázka zachovává rozsah či stav ze související konverzace. Detaily, faktury a čekající odpovědi čerpají z vyhledaných e-mailů. Hledání váží přesné fráze a předměty a umí použít prefix pro české skloňování.

`GET /api/app/gmail/status?bandId=…` obsahuje `concertIndex: { enabled, pending, failed, incompleteInboxes, asOf }`. Pole `enabled` je kvůli kompatibilitě vždy `true`. Klient nemá ovládání pro vypnutí. Přehledová odpověď z `/api/app/mail-agent/ask` vrací stejný stav a průběžné odkazy v textu. Zobraz upozornění na neúplnost, když schránka nebo evidence stále dobíhá.

Soukromý `/propadleek` PropsBot zůstává samostatný prototyp a jeho endpointy ani data se ve veřejné aplikaci nepoužívají.

## Fakturace koncertů

V **Kapela a účet → Fakturace koncertů** vyplň dodavatele. Vyžaduj název, IČO, sídlo a bankovní účet nebo IBAN. DIČ je povinné pro plátce DPH. Pořadatel se vyplňuje v detailu koncertu jako odběratel. Vyžaduj název a fakturační adresu až při vystavení, IČO a DIČ odběratele jsou volitelné. U zahraničního odběratele nastav `country: "other"` a uveď zemi v adrese. Oba formuláře umí doplnit název, sídlo a případné DIČ z ARES podle osmimístného českého IČO. Uživatel může údaje upravit ručně.

Na kartě uloženého koncertu otevři tlačítkem **Faktura** údaje pro vystavení. Částka a měna jsou kladný honorář a měna z uloženého koncertu. Ukaž dodavatele, odběratele a částku. Předvyplň popis služby, datum vystavení dneškem a splatnost za 14 dní. Číslo je volitelné a server přidělí číslo ve formátu `YYYYNNNN`, pokud není zadáno vlastní jedinečné číslo. Variabilní symbol vznikne z číslic čísla faktury, nejvýše 10 číslic, lze jej přepsat.

Neplátce DPH používá částku honoráře přímo. U tuzemského dokladu s DPH v CZK je honorář celková částka včetně DPH. Uživatel vybere 12 % nebo 21 % a doplní DUZP. Server vypočítá základ a daň v haléřích. Přeshraniční režimy DPH nejsou podporované.

**Vystavit fakturu** uloží jeden neměnný doklad pro daný koncert. Po uložení umožni stáhnout A4 PDF. Změny honoráře a fakturačních údajů po vystavení nemění doklad. Opakované vystavení téhož koncertu je idempotentní. Uložené faktury jsou v archivu v nastavení, i když byl koncert později odstraněn. Archiv a PDF vyžadují členství v příslušné kapele. V aplikaci se faktury neodesílají.

## Výběr data

Datum koncertu, termín úkolu, data faktury a obě pole vlastního kalendářového zápisu mají vlastní kalendář s českými názvy dnů a měsíců, šipkami pro změnu měsíce a volbou Dnes. Každé datum lze také napsat do textového pole ve formátu `D. M. RRRR`. Web po kliknutí na ikonu otevírá stejný kalendář jako samostatný dialog a zachová hodnoty v rozepsaném formuláři. Na mobilu skládej pole Od a Do včetně pod sebe, pokud nemají dost místa vedle sebe. U nezadaného konce otevři kalendář na začátku rozsahu. Prázdné Do včetně při uložení znamená stejný den. API dál používá datum `YYYY-MM-DD`.

## Aktuální cloud a API

Základní URL produkčního klienta: `https://app.setlister.cz/api/app`

Webové API dnes používá zabezpečenou HttpOnly cookie `setlister_session`, `SameSite=Lax`. Nativní klient má používat systémový cookie storage, dokud backend nedostane mobilní bearer tokeny. Token ani heslo neukládej do běžných preferences; použij iOS Keychain / Android Keystore. Vše pouze přes HTTPS.

### Existující endpointy

| Metoda | Endpoint | Tělo / význam |
|---|---|---|
| `POST` | `/register` | `{name,email,password}`; vytvoří účet a session cookie |
| `POST` | `/login` | `{email,password}`; vytvoří session cookie |
| `POST` | `/password/forgot` | `{email}`; vyžádá e-mail s jednorázovým odkazem na obnovu hesla. |
| `POST` | `/password/reset` | `{token,password}`; uloží nové heslo a ukončí dosavadní relace účtu. |
| `POST` | `/logout` | `{}`; zruší session |
| `GET` | `/session` | vrátí `user` a seznam `bands` |
| `POST` | `/bands` | `{name}`; založí kapelu, trial a výchozí state v2 |
| `POST` | `/bands/join` | `{code}`; připojí účet ke kapele |
| `POST` | `/bands/rotate-code` | `{bandId}`; pouze vlastník, obnoví pozvánkový kód |
| `GET` | `/ares?bandId=…&ico=…` | Vrátí `{party:{ico,name,address,dic,country}}` z českého ARES. |
| `GET` | `/invoices?bandId=…&eventId=…` | Vrátí `{invoice}` pro koncert, nebo `null`. Bez `eventId` vrací `{invoices}` s přehledem archivu. |
| `POST` | `/invoices` | `{bandId,eventId,revision,description,issueDate,dueDate,number?,variableSymbol?,vatRate?,taxDate?}`. Vrací `{invoice}`, částky `totalMinor`, `netMinor`, `vatMinor` jsou v setinách měny. Konflikt revize má stav 409. |
| `GET` | `/invoice.pdf?bandId=…&eventId=…` | Stáhne PDF uloženého dokladu. |
| `GET` | `/workspace?bandId=...` | vrátí kapelu, roli, účty členů, subscription, `state`, `revision` |
| `GET` | `https://app.setlister.cz/venue-catalog.json` | Veřejný čtecí katalog `{version:1, updatedAt:"YYYY-MM-DD", venues:[{name, city, address, region, postalCode?, source}]}`. `source` je URL podkladu k adrese. |
| `PUT` | `/band-state` | `{bandId,revision,state}`; atomicky uloží JSON a zvýší revizi |
| `GET` | `/calendar-feed?bandId=…` | Vrátí `{url}` s HTTPS odkazem daného účtu, nebo prázdnou hodnotou. |
| `POST` | `/calendar-feed` | `{bandId,enabled}` vytvoří nebo zruší vlastní odkaz. |
| `GET/HEAD` | `https://app.setlister.cz/calendar/feed/<token>.ics` | Čtecí iCalendar odběr přes tajný odkaz. |
| `GET` | `/repertoire-template.xlsx?bandId=...` | stáhne XLSX šablonu repertoáru; vyžaduje členství |
| `POST` | `/import-xlsx` | `{bandId,contentBase64}`; bezpečně přečte první list a vrátí `rows` |
| `GET` | `/live-session?bandId=...` | vrátí `serverTimeMs`, revizi, stav metronomu a `liveSet` společného průchodu |
| `POST` | `/live-session` | `{bandId,action:"start|stop",bpm}` pro metronom; `{bandId,action:"start_set",setlistRef:"saved:<id>"}` pro vedení setu; `{bandId,action:"set_song",songIndex}` pro posun vedoucím; `{bandId,action:"stop_set"}` pro ukončení |
| `GET` | `/gmail/status?bandId=...` | konfigurace, role vlastníka a nejvýše dva účty se stavem/počtem zpráv |
| `GET` | `/gmail/connect?bandId=...` | pouze vlastník; vrátí Google authorization URL se scope `gmail.readonly` |
| `POST` | `/stage-share` | `{bandId,eventId,action:"status\|publish\|revoke"}`. Člen kapely může ověřit stav, vytvořit nový odkaz nebo zneplatnit stávající. Vrací `{shared}` nebo `{path}`. |
| `GET` | `https://app.setlister.cz/stage/<token>` | Veřejný čtecí HTML rider s tiskovým rozložením. Zneplatněný odkaz vrací 404. |
| `POST` | `/gmail/sync` | `{bandId,connectionId,full}`; pouze vlastník, první nebo ruční synchronizace |
| `POST` | `/gmail/disconnect` | `{bandId,connectionId}`; pouze vlastník, smaže token i lokální index účtu |
| `POST` | `/mail-agent/ask` | `{bandId,question,history:[{role,content}]}`; vrátí `{answer,sources}` pouze pro člena kapely |

Všechny POST/PUT požadavky posílej s `Content-Type: application/json`. Server kontroluje přihlášení, členství kapely a same-origin u webových mutací. Při uložení může vrátit `409 Konflikt změn`; klient pak znovu načte workspace a nesmí tiše přepsat novější serverová data.

### Doplnit před prvním veřejným nativním releasem

- mobilní OAuth/token exchange a rotace refresh tokenu;
- samostatné CRUD/delta endpointy místo ukládání celého dokumentu kapely;
- upload loga jako objektový soubor namísto data URL;
- audit log změn a bezpečné slučování konfliktů;
- napojení nativní obrazovky obnovy hesla na existující API a doplnění ověření e-mailu;
- subscription entitlement endpoint a webhooky Apple/Google/web;
- push notifikace jen po výslovném opt-in.

## Vizuální systém

- Pozadí `#0C0D0E`, povrch `#141618`, zvýšený povrch `#1A1D20`.
- Primární `#D9FF43`, text na primární `#141803`.
- Hlavní text `#F5F1E9`, sekundární `#969A9E`, linka `#2B2F33`, chyba `#FF6B6B`.
- Výrazné nadpisy s těsným prokladem; provozní obsah kompaktní a velmi čitelný.
- Karty a formuláře mají jemné linky, ne výrazné stíny.
- Tlačítka mají kapslový tvar; primární akce limetková, sekundární průhledná s linkou.
- Výběry nepoužívají výchozí systémový vzhled prohlížeče. Použij vlastní přístupnou roletku se zvýrazněnou aktivní volbou, klávesou Escape a odpovídajícím limetkovým focus stavem.
- Pódiové PDF je černé na bílém, bez tmavého brandového pozadí.

## Akceptační scénáře

1. Vlastník založí kapelu, nahraje logo a bez registrace přidá Petra a Viky.
2. Petrovi nastaví akustickou a elektrickou kytaru, Viky housle.
3. U skladby nastaví Petr akustickou K3 a poznámku; u další elektrickou s presetem. Viky nikdy nevidí kapodastr.
4. V pohledu „Bez poznámek“ se nezobrazí Petrovo K3 ani změna nástroje.
5. Export vytvoří jednu osobní A4 pro Petra, jednu pro Viky a šest čistých A4; co největším čitelným písmem.
6. Stejná kapela a změny jsou po přihlášení vidět na webu, iOS i Androidu.
7. Současná změna z jiného zařízení vyvolá konflikt revize a klient ji nesmí ztratit.
8. Odhlášený uživatel ani člen jiné kapely se k datům nedostane.
9. Uživatel stáhne XLSX šablonu, vyplní dvě skladby a bez převodu do CSV je naimportuje.
10. Dva členové otevřou stejnou kapelu, povolí zvuk a po společném startu počítají beaty ze stejného serverového `startedAtMs`; lokální kalibrace jednoho zařízení neovlivní druhé.
11. Petr spustí set jako vedoucí a přejde na druhou skladbu; Viky do jedné sekundy uvidí tutéž skladbu, ale svoje vlastní pokyny, a sama nemůže společnou pozici změnit.
12. Uživatel zamkne první skladbu, otevře chytré řazení, uvidí náhled energetického oblouku a snížení počtu změn; první skladba zůstane na místě i po potvrzení.
13. Ke koncertu přiřadí uložený setlist, otevře jej jedním kliknutím, po koncertě upraví skutečné pořadí a v historii uvidí rozdíl oproti neměnnému původnímu plánu.
14. Honza se registrovaným e-mailem připojí ke kapele; v editaci pódiového profilu „Honza“ lze jeho e-mail vybrat, po uložení zmizí z nabídek ostatních členů a server odmítne pokus o dvojí přiřazení.
15. Vlastník připojí dva Gmaily, u každého jednou spustí plnou synchronizaci a třetí účet server odmítne; běžný člen může chat použít, ale účty spravovat nemůže.
16. Dotaz „V kolik máme přijet do Olomouce?“ najde i e-mail s textem „Příjezd kapely“, odpověď odkazuje na konkrétní zprávu a při chybějícím důkazu odmítne údaj odhadnout.
17. Člen kapely A se nesmí stavem, hledáním ani odkazem dostat ke zprávám kapely B; odpojení Gmailu odstraní jeho lokální index, ale Gmail nezmění.

18. Vlož mezi skladby dvouminutové intermezzo, přesuň jej, ulož a načti setlist. V náhledu i tisku má stejnou pozici, jeho délka vstupuje do času setu a v živé zkoušce lze přejít přímo na následující skladbu.
19. Petr má v pořadí akustickou K1, elektrickou K2 a akustickou K4. Před třetí skladbou se zobrazí ladění „Akustická kytara · K1 → K4“ v osobním pohledu, zkoušce a osobním tisku. Ruční volba vyvolá pokyn i při stejném kapu.

20. Uživatel zapne offline režim pro uložený set, přejde na druhou skladbu, odpojí síť a znovu otevře aplikaci. Set se obnoví na druhé skladbě s jeho poznámkami, fungují šipky i lokální klik. Odhlášení smaže lokální kopii.
21. Kapela přesune pozici na stageplanu a doplní dva vstupy. Zvukař otevře veřejný rider bez přihlášení, v tisku zůstane rozmístění i číslované vstupy. Po zneplatnění odkaz vrací 404.
22. Kapela přidá uloženou dodávku se spotřebou 8,5 l / 100 km, trasou 240 km a cenou 38 Kč / l. Náklad je 775,20 Kč. Jednorázové auto se 100 km, spotřebou 6 l / 100 km a cenou 40 Kč / l přidá 240 Kč. Doprava celkem stojí 1 015,20 Kč a odečte se od honoráře.
23. Hromadná úprava na telefonu otevře čitelné karty skladeb, změna BPM ve dvou kartách se uloží najednou. Na široké obrazovce stejné údaje zůstávají v tabulce.

## Aktuální omezení

- Veřejný Gmail agent vyžaduje produkční Google OAuth klient, ověření citlivého scope Googlu a nakonfigurovaný OpenAI API klíč; bez nich UI bezpečně ukáže, co provozovatel ještě musí doplnit.
- Ukládání je nyní dokumentové a konflikt načte novější serverovou verzi; jemné slučování změn ještě chybí.
- PDF na webu používá tiskový dialog prohlížeče; nativní aplikace má vytvořit skutečný PDF soubor se shodným layoutem.
- Webový metronom je limitovaný audio latencí a pravidly prohlížeče na pozadí; nativní aplikace má přesnější audio scheduler. Nezávislé reproduktory nelze garantovat jako sample-perfect.


### Přenos z původního Setlisteru a klávesy při zkoušce

- Vlastník může v nastavení kapely nahrát JSON zálohu verze 1 z původního Setlisteru. Při převodu použij stejný formát a slučovací pravidla jako ve webovém `setlister/app/legacy-import.js`. Ulož přes `PUT /api/app/band-state` s aktuální revizí. Přidej členy, skladby, osobní pokyny a setlisty. Oddělený rozpracovaný set archivuj mezi uložené. Existující propojení účtů, koncerty a úkoly ponech v cílové kapele.
- Importovaná skladba bez délky má `seconds: 0` a `durationUnknown: true`. Zobraz „Délka nezadaná“, čas připočítej až po doplnění délky. Archivované skladby vynech v nabídce pro skládání, v repertoáru je zobraz volitelně a v existujících setlistech je ponech. Příznak `includeGaps` přičítá 20 s mezi skladbami a kopíruje se při uložení či načtení.
- Při aktivní společné zkoušce má vedoucí na externí klávesnici šipku vlevo pro předchozí skladbu a šipku vpravo, mezerník i Enter pro další skladbu. Použij stejnou změnu jako přes šipky na obrazovce a zachovej psaní i ovládání formulářů.

### Režim zkoušky a hromadná úprava repertoáru

- V připravenosti přidej lokální filtry podle názvu skladby, člena a stavu (připraveno, dopilovat, nenacvičeno, bez hodnocení). Člen ve filtru omezuje zobrazené výsledky. Hodnocení se dál zapisuje za zvoleného editovatelného člena. Souhrn a návrh zkoušky používají celý zvolený rozsah.
- Ve spuštěné společné zkoušce nabídni celou obrazovku s názvem skladby, pozicí, osobními pokyny, oběma šipkami a metronomem včetně BPM, povolení zvuku, startu, stopu a kalibrace. Otevření a návrat zachovají relaci i zvuk. Obrazovku lze zavřít bez ukončení hraní. Při změně skladby posuň kartu ve směru listování a respektuj systémové nastavení omezení animací. Posouvá vedoucí stávajícím voláním `POST /api/app/live-session` s `action: "set_song"`. Přechod na skladbu s vlastním BPM připraví hodnotu do ovládání. Běžící klik změní tempo po novém startu.
- V repertoáru nabídni výběr jednotlivých skladeb, výběr zobrazených a počet vybraných. Na telefonu otevři kartu s popsanými poli pro každou vybranou skladbu. Na široké obrazovce použij tabulku s jedním řádkem na skladbu. Zpřístupni název, album, délku, BPM, energii, roli a společné štítky. Prázdné BPM vymaže uložené tempo. Validuj všechny změněné hodnoty a ulož je jedním `PUT /api/app/band-state` s aktuální revizí. Pokyny členů a hodnocení připravenosti patří ke skladbě a v této úpravě se nepřepisují. Při chybě uložení ponech rozepsané hodnoty v editoru.


### Pozvánky, obnova účtu a úpravy zkoušky

- Navigace v pořadí Setlist, Zkouška, Koncerty, Úkoly, Repertoár, Mailový agent, Kapela a účet. Přihlášení je výchozí a registrace je vedlejší záložka. Průběh přihlášení je v limetkové barvě palety, chyby červené.
- Pro pozvánku sdílej `https://app.setlister.cz/?invite=KOD`. Osmimístný kód po přihlášení nebo registraci pošli do `POST /api/app/bands/join` jako `{code}` a obnov relaci přes `GET /api/app/session`. Přihlášený uživatel se připojí rovnou. Otočení kódu zneplatňuje starý odkaz.
- Obnova hesla používá `POST /api/app/password/forgot` s `{email}`, vrací stejný výsledek pro existující i neexistující účet. Jednorázový odkaz z e-mailu platí 30 minut a token nese ve fragmentu URL `/#reset=TOKEN`. Předej `{token,password}` do `POST /api/app/password/reset`. Úspěšná změna ukončí dosavadní relace a vyžádá nové přihlášení. Obnovovací tokeny nedávej do logů ani cache.
- Volitelná cílová délka se ukládá jako `targetMinutes: null`. Celkový čas zůstává na obrazovce, srovnání s cílem a lišta se skryjí. Repertoár filtruj ihned podle názvu či alba. `song.archived` je obnovitelný příznak, který skryje skladbu z běžné nabídky, její vazby v uložených setlistech zůstanou.
- Zkouška nabízí pouze uložené setlisty (`setlistRef: "saved:<id>"`) a umisťuje společné hraní nad chytrý plán. Dokud set neběží, zobraz kartu s výzvou k výběru. Připravenost je výchozí sbalená. Následující skladbu, její osobní název a pokyn k ladění zobraz uvnitř karty aktuální skladby jako doplňující řádek oddělený linkou, také na celé obrazovce. Na konci setlistu se řádek skryje. Rychlá úprava ukládá právě otevřenou skladbu, její `bpm` a `memberDetails[memberId].note` bez přepsání ostatních údajů. Mezerník posouvá dopředu i při zaměření navigační šipky.


### Promo přístup a interní správa

- `GET /api/app/workspace` vrací v objektu `subscription` volitelné `promoStartsAt` a `promoEndsAt` v ISO 8601. Promo období náleží kapele a ukládá se odděleně od nákupů. Ukaž aktivní promo období, případně budoucí začátek a konec. Dosavadní hodnoty poskytovatele plateb mají stejný význam. Platby ani automatické odebírání přístupu po konci promo období zatím nejsou zapojené.
- Interní web `admin.setlister.cz` má vlastní aplikaci Cloudflare Access, vlastní AUD a serverový seznam správců. Mobilní klient používá běžné `/api/app` a vlastní uživatelskou relaci. Administrace ukazuje diagnostiku a pohled z perspektivy vybraného člena pouze ke čtení, bez vydávání běžné uživatelské relace.
