# Procedurální dřevo

Addon do Blenderu, který vytváří procedurální materiál dřeva: letokruhy, suky, vlákna
a presety pro několik dřevin. Semestrální práce 3D-T (Procedurální dřevo) z předmětu BI-PGA na FIT ČVUT.

Materiál je 3D solid textura. Počítá se z polohy bodu uvnitř objektu, takže kresba navazuje
přes hrany a každá stěna ukazuje řez, jaký by měla ve skutečném kusu dřeva: na čele letokruhy,
na bocích pruhy a „katedrály“.

Dokumentace má tři části:

1. [Uživatelská dokumentace](#uživatelská-dokumentace): instalace a používání addonu
2. [Teoretická dokumentace](#teoretická-dokumentace): jak roste skutečné dřevo a algoritmy, ze kterých materiál vychází
3. Programátorská dokumentace: struktura kódu *(bude doplněno)*

![Procedurální dřevo na výchozí krychli](docs/default_wood.png)

*Výchozí hodnoty addonu, stylizované. Neodpovídají žádné konkrétní dřevině.*

---

## Uživatelská dokumentace

### Požadavky

- Blender 5.2 (jediná verze, ve které byl addon testovaný). Addon používá jen shader uzly,
  takže funguje v Cycles i EEVEE.
- Objekt typu mesh. UV mapa není potřeba.

### Instalace

1. Zabalte do zipu složku `procedural_wood` z tohoto repozitáře (celou složku, se souborem `__init__.py` uvnitř).
   Zbytek repozitáře (README, `docs/`) do zipu nepatří.
2. V Blenderu otevřete **Edit → Preferences**.

   ![Menu Edit s položkou Preferences](docs/preferences.png)

3. Přejděte na **Get Extensions**, klikněte na šipku v pravém horním rohu a zvolte **Install from Disk…**.
   Vyberte zip.

   ![Install from Disk v Get Extensions](docs/install_addon.png)

4. Addon se objeví v seznamu **Installed**. Zkontrolujte, že je zapnutý.

Addon přidá záložku **Wood** do N panelu (boční panel 3D Viewportu, zobrazí a skryje se klávesou **N**).

### Rychlý start

1. Vyberte objekt typu mesh, například výchozí krychli.
2. Přepněte viewport na **Material Preview** nebo **Rendered**, aby byl materiál vidět.
3. Stiskněte **N** ve 3D Viewportu, v N panelu otevřete záložku **Wood**, zadejte název materiálu (výchozí `ProcWood`) a klikněte na **Create Wood**.
4. Otevřete panel **Create Wood** v levém dolním rohu viewportu (nebo stiskněte **F9**).
   Jsou v něm všechny parametry. Každá změna materiál hned přestaví.
5. V **Preset** vyberte dřevinu a pak upravte, co potřebujete.

![Panel Create Wood](docs/ui_panel.png)

### Pozdější úpravy materiálu

Panel s parametry zmizí po jakékoli další akci v Blenderu (tak funguje panel „Adjust Last Operation“).
Nastavení se tím neztratí, je uložené v materiálu.

Pro další úpravy vyberte objekt, v záložce Wood zadejte **stejný název materiálu** a znovu klikněte
na **Create Wood**. Panel se otevře s uloženým nastavením a můžete pokračovat, kde jste skončili.

Stejně lze jeden materiál dřeva dát na více objektů: vytvořte ho jednou, pak vyberte další objekt
a klikněte na Create Wood se stejným názvem. Objekty materiál sdílejí, takže se změna parametrů
projeví na všech.

### Jak se dřevo umístí na objekt

Dřevo je v lokálních souřadnicích objektu. Nejlépe si to představíte tak, že je objekt vyřezaný z kmene.

- **Osa kmene je lokální osa Z** objektu a prochází počátkem objektu.
  Na výchozí krychli jsou na horní a spodní stěně letokruhy s dření uprostřed a na bocích pruhy.
- **Object Mode:** posunutí, otočení nebo změna měřítka celého objektu pohne i dřevem.
  Kresba na objektu zůstane stejná, objekt se jen přesune i se svým dřevem.
- **Edit Mode:** posunutí, otočení nebo změna měřítka vrcholů (meshe) dřevem nepohne.
  Mesh se posune uvnitř dřeva, takže kresba na něm se změní, jako by byl objekt vyřezaný z jiné části kmene.
- **Apply (Ctrl+A)** na měřítko nebo rotaci přepíše transformaci objektu do vrcholů meshe.
  Kresba se tedy změní stejně jako po úpravě v Edit Mode.
- Pokud je objekt dlouhý podél X nebo Y (například ležící prkno), nastavte **Axis Tilt Y** (nebo X) na 90°.
  Kmen pak leží podél objektu.
- Pro prkno řezané z boku kmene posuňte dřeň mimo objekt pomocí **Center Location**.
  Na širokých plochách se pak objeví typické oblouky.

**Density** je počet letokruhů na jednotku lokálních souřadnic objektu. Na výchozí krychli
(široké 2 jednotky) znamená Density 30 zhruba 30 letokruhů mezi dření a okrajem.
Jeden letokruh je široký 1 / Density jednotek, takže malý objekt potřebuje nižší Density a velký vyšší.

### Parametry

Panel je rozdělený do stejných skupin jako v addonu.

#### Obecné

| Parametr | Co dělá |
| --- | --- |
| Name | Název materiálu. Existující materiál s tímto názvem se přestaví, nevznikne duplikát. |
| Preset | Nastaví všechny parametry pro dřevinu (viz [Presety](#presety)). |
| Finish | Povrchová úprava: Raw, Aged, Oiled, Lacquered (viz [Povrchové úpravy](#povrchové-úpravy)). |

#### Colors

| Parametr | Co dělá |
| --- | --- |
| Light | Barva jarního dřeva, světlé části letokruhu, která roste na jaře. |
| Mid | Barva přechodu mezi jarním a letním dřevem. |
| Dark | Barva letního dřeva, tmavé části letokruhu, která roste v létě. |

#### Annual Rings

| Parametr | Co dělá |
| --- | --- |
| Profile | Jak rychle letokruh přechází ze světlé do tmavé: **Gradual**, **Medium** nebo **Abrupt** (ostrá tmavá čára, typická pro borovici a modřín). |
| Latewood | Podíl tmavé části v jednom letokruhu (0,25 = poslední čtvrtina letokruhu je tmavá). |
| Seed | Jiné náhodné rozložení širokých a úzkých letokruhů. |
| Density | Letokruhy na jednotku, viz výše. |
| Spacing Scale | Jak často se střídají období rychlého a pomalého růstu. Vyšší = častější změny. |
| Irregularity | Jak moc se liší šířky letokruhů. 0 = všechny letokruhy stejně široké. |
| Year Variation | Náhodně ztmaví celé letokruhy. 0,25 = letokruh může být až o 25 % tmavší. |

Pokud je Irregularity vzhledem k Density příliš vysoká, sousední letokruhy se slévají nebo mizí.
Držte zhruba Irregularity × Spacing Scale pod hodnotou Density.

#### Knots

Suky jsou zbytky větví. Každá větev začíná u dřeně a roste ven z kmene.
Větev, která odumřela, zatímco strom rostl dál, zanechá **mrtvý suk**: tmavší, s tmavým obrysem.

| Parametr | Co dělá |
| --- | --- |
| Count | Počet suků (0–20). 0 suky vypne. |
| Seed | Jiné náhodné rozmístění suků. |
| Height | Rozsah podél osy kmene, ve kterém jsou suky (v jednotkách objektu). Suky jsou rovnoměrně rozložené po rozsahu a obcházejí kmen jako větve skutečného stromu. |
| Tilt | Úhel větve nahoru od vodorovné roviny, ve stupních. |
| Length | Jak daleko od dřeně větev sahá (v jednotkách objektu). Suk se na stěně objeví, jen když k ní větev dosáhne. |
| Death Year | Číslo letokruhu (počítáno od dřeně), kdy větev odumřela. Od tohoto letokruhu je suk mrtvý. Vysoká hodnota dává jen živé suky. |
| Ring Ratio | O kolik pomaleji rostla větev než kmen. Vyšší = tenčí suk. |

Každý suk dostane vlastní náhodné hodnoty z rozsahů Min–Max.

#### Trunk Shape

| Parametr | Co dělá |
| --- | --- |
| Seed | Jiný náhodný tvar letokruhů. |
| Lobe Strength | Jak moc se letokruhy odchylují od kružnic. 0 = kružnice. |
| Lobe Scale | Velikost vyboulení. Vyšší = víc menších vyboulení. |
| Lobe Roughness | Množství drobných detailů na vyboulení. |
| Center Location X, Y | Posune dřeň (střed letokruhů). |
| Axis Tilt X, Y | Nakloní osu kmene ve stupních. Malý náklon vytvoří oblouky („katedrály“) na stěnách rovnoběžných s osou, 90° položí kmen na bok. |

#### Fibers

Dřevo se skládá z dlouhých buněk podél kmene. Na bocích jsou vidět jako jemné proužky, na čele jako tečky.

| Parametr | Co dělá |
| --- | --- |
| Seed | Jiný náhodný vzor vláken. |
| Scale | Velikost vláken. Vyšší = jemnější. |
| Strength | Jak výrazná jsou vlákna. |

#### Surface

| Parametr | Co dělá |
| --- | --- |
| Roughness Light, Dark | Drsnost jarního a letního dřeva. Husté letní dřevo bývá trochu lesklejší. |
| Bump Distance | Hloubka reliéfu letokruhů. 0 = dokonale rovný povrch. |

### Presety

Preset nejdřív vrátí všechny parametry na výchozí hodnoty a pak nastaví hodnoty dřeviny.
**Seedy** a **Finish** zůstanou, jak byly, takže lze zkoušet různé dřeviny na stejném náhodném rozložení.
Po výběru presetu lze změnit jakýkoli parametr, preset je jen výchozí bod.

Barvy presetů jsou kalibrované podle změřených barev hoblovaného, neošetřeného a suchého dřeva.
Šířka letokruhu a podíl letního dřeva u variant podle stanoviště vycházejí z publikovaných měření.

| Preset | Popis |
| --- | --- |
| Spruce | Smrk: světlý, málo kontrastní, pozvolné letokruhy. |
| Fir | Jedle: podobná smrku, o něco světlejší, s výraznější tmavou částí letokruhu. |
| Pine Sap | Běl borovice: velmi světlá, ostré tmavé čáry letního dřeva. |
| Pine Heart | Jádro borovice: o něco tmavší a žlutější než běl. |
| Larch | Modřín: tmavší červenohnědý, silný kontrast mezi jarním a letním dřevem. |
| Maple | Javor: světlý, letokruhy skoro nejsou vidět. |
| Beech | Buk: narůžovělý hnědý, slabé letokruhy. |
| Birch | Bříza: velmi světlá, téměř jednolitá. |
| Spruce Resonance | Rezonanční smrk z horských lesů: velmi úzké a pravidelné letokruhy. |
| Spruce Mountain | Smrk z horských porostů: úzké letokruhy. |
| Spruce Lowland | Smrk z nížin: širší letokruhy. |
| Spruce Fertilized | Smrk z hnojené plantáže: velmi široké letokruhy s malým podílem letního dřeva. |
| Pine Lapland | Borovice ze severního Švédska: úzké letokruhy. |
| Pine Dominant | Velká borovice s dostatkem světla: široké letokruhy. |
| Pine Suppressed | Zastíněná borovice ze stejného porostu: úzké letokruhy s velkým podílem letního dřeva. |

Javor, buk a bříza jsou listnáče a addon je jen napodobuje. Nemá póry ani dřeňové paprsky
(lesklé skvrny typické pro buk), takže z dálky vypadají správně, zblízka jednodušeji.

Všechny presety mají suky vypnuté. Přidáte je nastavením **Knot Count**.

### Povrchové úpravy

Povrchová úprava posune všechny barvy o změřenou průměrnou změnu a upraví povrch.

| Úprava | Změna |
| --- | --- |
| Raw | Čerstvě ohoblované, suché, neošetřené dřevo. Časem žloutne a tmavne (viz Aged). |
| Aged | Žlutější a o něco tmavší, jako dřevo po měsících na světle v interiéru. |
| Oiled | Tmavší a teplejší, méně drsné (trochu lesklejší). |
| Lacquered | Tmavší a teplejší, s tenkou lesklou průhlednou vrstvou navrchu. |

### Dobré vědět

- **Create Wood nahradí první materiál** objektu. Pokud objekt žádný materiál nemá, přidá se nový slot.
- **Ruční změny ve stromu uzlů se ztratí**, když se materiál přestaví. Addon při každé změně staví celý strom znovu.
- Každý suk je skupina uzlů s názvem `<název materiálu> Knot <číslo>`. Hodně suků zpomalí kompilaci shaderu.
- Velmi husté letokruhy z dálky můžou blikat nebo tvořit moaré. Snižte Density nebo renderujte s více vzorky.
- Materiál je procedurální, takže pro herní enginy nebo jiný software ho je potřeba nejdřív zapéct do textur.

---

## Teoretická dokumentace

### Princip a zdroje

Addon vytváří **3D solid texturu**: barva každého bodu je funkcí jeho polohy uvnitř objektu.
Objekt se chová, jako by byl vyřezaný z jednoho kusu dřeva. Kresba navazuje přes hrany a každá stěna
ukazuje přesně ten vzor, který by dal její řez kmenem.

Materiál je postavený ze **shader uzlů**. Shader se vyhodnocuje pro každý vzorek obrazu,
takže detail kresby nezávisí na hustotě sítě. Každý krok modelu vznikl nejdřív ručně v editoru uzlů
a pak byl přepsán do Pythonu, který strom uzlů staví.

Model vychází z těchto zdrojů:

- **Peachey (1985)**: letokruhy jako funkce vzdálenosti od osy kmene. Základ celého modelu.
- **Larsson a kol. (2022)**: suky jako vlastní časové pole větve, které se s polem kmene spojí
  hladkým minimem, včetně mrtvých suků.
- **[Procedural Wood Material in Blender](https://www.youtube.com/watch?v=NPiK25I07TE)** (Wayward Art Company, YouTube):
  způsob míchání vláken do letokruhů a nápad tmavé linky kolem mrtvého suku, která naznačuje mezeru mezi sukem
  a okolním dřevem.

### Pojmy

- **Letokruh**: dřevo, které strom přidá za jeden rok. Skládá se ze světlého **jarního dřeva** (rychlý růst na jaře,
  velké buňky) a tmavého **letního dřeva** (pomalý růst v létě, husté buňky). Uvnitř roku přechází jarní dřevo
  v letní plynule. Hranice mezi dvěma roky je ostrá, protože v zimě strom neroste.
- **Dřeň**: střed kmene, osa, kolem které letokruhy rostou.
- **Laloky**: zvlnění letokruhů. Kmen roste nerovnoměrně, takže letokruhy na čele netvoří přesné kružnice.
- **Suk**: část větve zarostlá v kmeni. **Živý suk** je srostlý s okolním dřevem. **Mrtvý suk** pochází z větve,
  která odumřela: kmen ji jen obrůstá a suk je tmavší s tmavým obrysem.
- **Čelo a bok**: řez napříč osou kmene ukazuje kružnice letokruhů, řez podél osy pruhy.
  Šikmý řez ukazuje oblouky, tzv. **katedrály**.

![Dřeň uvnitř prkna a mimo prkno](docs/center_location.png)

*Vlevo dřeň uvnitř prkna (rovné pruhy), vpravo dřeň daleko mimo prkno (katedrály).
Stylizované vlastní hodnoty, neodpovídají žádné konkrétní dřevině.*
- **Časové pole** $`t`$: číslo, které pro každý bod říká, kdy v něm dřevo narostlo. Celá část $`t`$ je
  číslo roku, desetinná část říká, kde uvnitř roku bod leží.

### Model krok za krokem

Jádrem modelu je časové pole $`t`$. Z něj se počítají letokruhy, barva i povrch.
Suky mění $`t`$ ještě před rozdělením na jednotlivé roky, takže se letokruhy kolem suků ohýbají
stejně jako ve skutečném dřevě.

#### 1. Souřadnice a laloky

Vstupem je poloha bodu $`P`$ v souřadnicích objektu. Bod se nejdřív posune 3D šumem,
který vytváří laloky. Šum je podél osy kmene roztažený (jeho vstup Z se násobí 0,25),
takže se laloky s výškou mění jen pomalu. **Lobe Strength** určuje, jak daleko se bod posune.
Uzel Mapping potom nakloní osu kmene (**Axis Tilt**) a posune dřeň (**Center Location**).

#### 2. Časové pole (Peachey)

Pro vzdálenost od osy kmene jsou důležité jen X a Y: poloha se rozdělí na složky a znovu spojí
bez Z a její délka je poloměr $`r`$. Protože se $`r`$ měří z posunutého bodu, jsou v něm
už započítané laloky, náklon i posunutá dřeň.

Rok růstu roste s poloměrem:

```math
t_{kmen} = d \cdot r + s\,\big(n(r) - 0{,}5\big)
```

První člen dává pravidelné letokruhy: $`d`$ je hustota letokruhů (**Density**), počet letokruhů na jednotku poloměru.
Druhý člen přidává 1D šum $`n`$ se silou $`s`$ (**Irregularity**). Mění rychlost růstu,
takže vznikají skupiny širších a užších let. Odečtení 0,5 vycentruje šum kolem nuly.
Aby $`t`$ s poloměrem stále rostlo, musí platit přibližně $`s \cdot \text{Scale} < d`$.
Jinak se sousední letokruhy slévají.

Výsledné číslo $`t`$ se rozdělí na dvě části. Například $`t = 12{,}85`$ znamená **12. rok**
a místo, které leží v **85 % tohoto roku**. Celá část určuje, o který letokruh jde (používá ji náhodný odstín roku),
desetinná část 0–1 určuje, kde uvnitř roku bod leží (z ní vzniká profil letokruhu). Při Latewood 0,2 je
fáze 0–0,8 jarní dřevo a 0,8–1 letní dřevo. Jak ostrý je přechod mezi nimi, určuje profil (viz další krok).

![Fáze roku](docs/peachey_steps.png)

*Fáze roku (desetinná část $`t`$) zobrazená v odstínech šedi, pohled na čelo. Každý roční skok z bílé do černé je hranice mezi dvěma roky.*

#### 3. Profil letokruhu

Desetinná část $`t`$ je **fáze roku**: 0 je začátek roku (jarní dřevo), 1 jeho konec (letní dřevo).
**Profil letokruhu** je šedá Color Ramp nad fází, která popisuje, jak rychle jarní dřevo přechází v letní.
Addon má tři profily: Gradual (pozvolný přechod, např. smrk), Medium a Abrupt (náhlý přechod, např. borovice
a modřín). Každý profil začíná rok jarním dřevem, takže hranice mezi dvěma roky zůstává ostrá.

**Latewood** určuje, jakou část roku tvoří letní dřevo. Při stavbě materiálu Python posune body rampy:
jarní část profilu roztáhne nebo stlačí na délku $`1 - L`$ a letní část na délku $`L`$.
Tvar přechodu zůstane stejný.

#### 4. Vlákna

Vlákna jsou jemný 3D šum silně roztažený podél osy kmene (jeho vstup Z se násobí 0,02).
Na bocích tvoří tenké proužky, na čele tečky. Do profilu se míchají režimem Linear Light,
ještě než se použije barva. Tím se posune hodnota profilu, takže vlákno převezme barvu sousední části roku.

![Detail vláken](docs/fibers_detail.png)

*Detail vláken na boku prkna.*

#### 5. Barva

Profil s vlákny vstupuje do barevné rampy **Light → Mid → Dark**. Každý rok má navíc vlastní odstín:
číslo roku $`\lfloor t \rfloor`$ vstupuje do uzlu White Noise, který vrátí jedno náhodné číslo pro celý rok,
a barva se ztmaví až o **Year Variation**.

Povrchová úprava posune všechny barvy v barevném prostoru CIELAB (viz [Data povrchových úprav](#data-povrchových-úprav)).

#### 6. Povrch

Drsnost se počítá ze stejného profilu jako barva. Jarní dřevo je pórovitější, a tedy drsnější
než husté letní dřevo. Suk je hladší, protože je řezaný napříč větví a obsahuje pryskyřici.
Reliéf (bump) také vychází z profilu, takže jarní a letní dřevo leží v trochu jiné výšce.
Lak je tenká lesklá vrstva Coat s hladkou normálou.

#### 7. Suky (Larsson a kol.)

Každý suk má vlastní časové pole $`t_{suk}`$: vzdálenost bodu od osy větve vynásobenou hustotou letokruhů
větve $`\rho`$ (**Ring Ratio**). Větev roste pomaleji než kmen, takže $`\rho`$ je mnohem větší než $`d`$.
Uzel Mapping přesune prostor do výšky, kde větev začíná, a natočí ho podle sklonu a směru větve.
Větev je úsečka délky $`L`$, takže její konec je zaoblený.

**Mrtvý suk.** Po roce smrti $`t_d`$ větev přestane tloustnout, zatímco kmen kolem ní roste dál.
K poli suku se proto přičítá počet let od odumření $`\tau = \max(t_{kmen} - t_d,\, 0)`$.

**Spojení kmene a větve.** Bod patří tomu, co u něj narostlo dřív, tedy minimu obou polí.
Pro plynulý přechod mezi kmenem a větví model používá power smooth minimum podle Larssonové a kol.:

```math
\operatorname{smin}(a, b, k) = \left(\frac{a^k\, b^k}{a^k + b^k}\right)^{1/k}
```

Ostrost spoje je $`k = 4{,}5 + 0{,}2\,\tau`$, takže se spoj mrtvého suku časem zostřuje.
Smooth minimum se počítá na $`t / d`$, aby vysoké mocniny nepřetekly a zaoblení nezáviselo
na hustotě letokruhů. Rozdíl mezi hladkým a ostrým minimem je zaoblení, které se přičte s vahou $`f`$.
U živého suku je $`f = 1`$. U mrtvého suku $`f`$ klesne pod nulu, ohyb letokruhů se obrátí
a vznikne typický „motýlí“ vzor.

**Více suků** se spojí tak, aby výsledek nezávisel na jejich pořadí:

```math
t = \min(t_{kmen}, t_{suk,1}, \dots, t_{suk,n}) + \sum_i f_i\,\big(\operatorname{smin}_i - \min_i\big)
```

Barvu suku řídí tři masky: celý suk, mrtvý suk a tmavý obrys mrtvého suku. Obrys naznačuje mezeru
(kůru) mezi mrtvým sukem a dřevem kmene, které suk jen obrostlo.
U více suků se masky spojí maximem.

**Rozmístění suků** generuje Python ze seedu, takže stejný seed dává stejné suky.
Rozsah výšek se rozdělí na stejné úseky a každý suk dostane náhodnou polohu ve svém úseku.
Směr se mění o zlatý úhel 137,5° s malým náhodným rozptylem, takže suky míří do různých stran
jako větve skutečného stromu.

![Stejný suk ve třech vzdálenostech od dřeně](docs/knot_distance.png)

*Stejný suk řezaný ve třech vzdálenostech od dřeně, od nejbližší (vlevo) po nejvzdálenější (vpravo):
suk řezaný podél větve, živý suk srostlý s letokruhy a mrtvý suk s tmavým obrysem.
Preset Fir, úprava Aged.*

**Vlastní úpravy oproti článku:** konec větve jako kapsle, osa větve přes uzel Mapping,
smooth minimum počítané na $`t / d`$, váha $`f`$ přes uzel Map Range a vlastní masky a barvy suků.

### Návrh presetů

Preset je jen sada hodnot parametrů, model zůstává stejný. Parametry se dělí na dvě skupiny:

- **Druhové parametry** (barvy, profil letokruhu, podíl letního dřeva, drsnost, rozsahy suků) popisují, čím se dřeviny liší.
- **Stanovištní parametry** (hustota a nepravidelnost letokruhů, laloky) závisí hlavně na podmínkách, ve kterých strom rostl.

Šířka letokruhu patří víc ke stanovišti než k dřevině. Ve stejném porostu měl smrk průměrný letokruh 1,12 mm,
borovice 1,52 mm a modřín 1,53 mm, přitom samotný modřín se pohyboval od 0,35 do 8,65 mm [Czajka a Fabisiak 2016].
Presety dřevin proto nesou hlavně druhové parametry a stanoviště mají vlastní presety.

#### Kalibrace barev

Barvy jsou kalibrované podle změřených hodnot v CIELAB. Cílem je, aby průměrná barva materiálu
přes několik letokruhů odpovídala změřenému průměru hoblovaného, neošetřeného a suchého dřeva.
Změřené jsou jen průměry, kontrast mezi jarním a letním dřevem a střední barva rampy jsou odhad.

Kalibraci barev všech presetů provedl AI asistent Claude: skripty pro výpočet i rendery psal a spouštěl
ve svém prostředí přímo v chatu a výsledné barvy zapsal do presetů.

Kalibrace má dva kroky:

1. Rychlý odhad barev v Python kopii shaderu.
2. Korekce skutečnými rendery: Blender spuštěný jako Python modul vyrenderuje rovinu s materiálem,
   průměrná barva pixelů se převede do L\*a\*b\* a barvy se posunou o rozdíl.
   Tento krok se opakuje třikrát.

Zbývající odchylka od změřeného průměru je nejvýš zhruba $`\Delta E \approx 3`$, což je kolem hranice,
kterou oko při přímém srovnání rozliší. Menší chyba jde jen za cenu slabšího kontrastu:
světlá dřeva jako borovice mají průměrnou světlost L\* ≈ 86 a jarní dřevo nemůže být světlejší než bílá.
Presety drží čitelný kontrast mezi jarním a letním dřevem výměnou za tuto malou barevnou odchylku.

**Příklad: smrk, borovice a modřín**

| | Smrk | Borovice (jádro) | Modřín |
| --- | --- | --- | --- |
| Změřená barva L\* · a\* · b\* | 80,75 · 2,93 · 21,14 | 84,3 · 3,7 · 22,9 | 76,8 · 7,6 · 24,9 |
| Zdroj barvy | J. Wood Sci. 2021 | Grekin 2007 | Gierlinger a kol. 2004 |
| Profil | Gradual | Abrupt | Abrupt |
| Latewood | 0,25 | 0,33 | 0,281 |
| Density | 36 | 30 | 26 |
| Drsnost jarní / letní | 0,60 / 0,45 | 0,65 / 0,40 | 0,70 / 0,35 |

- **Smrk** přechází z jarního do letního dřeva pomalu, takže má profil Gradual. Je světlý a málo kontrastní.
- **Borovice a modřín** mají náhlý přechod, takže mají profil Abrupt. Jejich letní dřevo tvoří výrazné tmavé čáry.
- **Modřín** je z těch tří nejtmavší a nejčervenější (nejnižší L\*, nejvyšší a\*) a má největší rozdíl
  drsnosti mezi jarním a letním dřevem, protože jeho letní dřevo je velmi husté.

![Presety dřevin z boku](docs/presets_species_side_view.png)

![Presety dřevin shora](docs/presets_species_top_view.png)

*Zleva Spruce, Fir, Pine Sap a Larch, úprava Raw. Shora ve stejném pořadí (po řádcích).*

Barvy jsou změřené, profil, hustota a drsnost vycházejí z anatomie dřevin a z fotografií.
Ostatní dřeviny jsou nastavené stejným postupem.

#### Stejný druh z různých stanovišť

Presety stanovišť přebírají barvy, profil a drsnost ze základního presetu dřeviny.
Mění šířku letokruhu, podíl letního dřeva a pravidelnost podle měření ze studií.
Základní presety smrku ($`d = 36`$) a borovice ($`d = 30`$) odpovídají průměrnému letokruhu 2,5 mm
a hustota presetu stanoviště se přepočítá podle změřené šířky letokruhu $`w`$: $`d = d_{druh} \cdot 2{,}5\ \text{mm} / w`$.
Například horský smrk s letokruhem 2,0 mm dostane $`d = 36 \cdot 2{,}5 / 2{,}0 = 45`$.
Poměry mezi presety odpovídají skutečnosti, i když jsou letokruhy kvůli čitelnosti zobrazené asi desetkrát širší.

| Preset | Šířka letokruhu | Latewood | Density | Další změny | Zdroj |
| --- | --- | --- | --- | --- | --- |
| Spruce Resonance | 1,25 mm | 26 % | 72 | velmi pravidelné letokruhy, slabé laloky, rovná osa | Dinulică a kol. 2015 |
| Spruce Mountain | 2,0 mm | 25 % | 45 | | Michalec a kol. 2020 |
| Spruce Lowland | 2,7 mm | 23,6 % | 33 | | Michalec a kol. 2020 |
| Spruce Fertilized | více než 2× širší | 15 % (odhad) | 16 | méně pravidelné | Silva Fennica 439 |
| Pine Lapland | 1,45 mm | ~25 % | 52 | méně pravidelné | Prietzkof a kol. 2014 |
| Pine Dominant | 3,44 mm | 30 % | 22 | méně pravidelné | Fabisiak a kol. 2021 |
| Pine Suppressed | 1,54 mm | 44,5 % | 49 | | Fabisiak a kol. 2021 |

![Presety stanovišť z boku](docs/presets_sites_side_view.png)

![Presety stanovišť shora](docs/presets_sites_top_view.png)

*Zleva Spruce Resonance, Spruce Mountain, Spruce Lowland a Spruce Fertilized, úprava Raw. Shora ve stejném pořadí (po řádcích).*

Nejzajímavější je dvojice borovic ze stejného porostu. Potlačený strom roste pomalu,
má úzké letokruhy a téměř polovinu každého letokruhu tvoří letní dřevo. Ve vyrenderovaném materiálu vyšel
znatelně tmavší než dominantní strom (průměrná světlost L\* 82,9 proti 85,6), i když oba mají stejné barvy.
Rozdíl vzniká jen z podílu letního dřeva, stejně jako ve skutečném dřevě.

#### Data povrchových úprav

Povrchová úprava posune všechny barvy materiálu o změřený rozdíl v CIELAB a změní povrch.

| Úprava | Posun ΔL\* · Δa\* · Δb\* | Povrch | Zdroj |
| --- | --- | --- | --- |
| Aged | −4,0 · +2,0 · +11,5 | beze změny | dýha olše, 5 měsíců v interiéru za sklem (Univ. Brașov) |
| Oiled | −7,7 · +4,2 · +7,1 | drsnost × 0,6 | světlé dřevo (guatambú), průměr 4 rostlinných olejů |
| Lacquered | −7,1 · +5,5 · +8,1 | lesklá vrstva Coat | smrk s 2K polyuretanovým lakem (Polymers 2023) proti neošetřenému smrku (J. Wood Sci. 2021) |

Posuny byly změřené na světlých dřevech, což odpovídá všem presetům (L\* 74–87). Posun je stejný
pro všechny dřeviny, protože data pro každou kombinaci dřeviny a úpravy nejsou k dispozici.
Hodnoty laku pocházejí ze dvou různých studií, takže jsou jen přibližné.

![Povrchové úpravy](docs/finishes.png)

*Preset Spruce, zleva Raw, Aged, Oiled a Lacquered.*

### Limitace

**Dřeviny.** Model byl navržený podle borovice, takže nejlépe odpovídá jehličnanům s výraznými letokruhy
(borovice, smrk, modřín, jedle). Roztroušeně pórovité listnáče (javor, buk, bříza) jen napodobuje nízkým kontrastem
a odpovídající barvou. Kruhovitě pórovité dřeviny (dub, jasan, jilm) potřebují póry a dřeňové paprsky, které model nemá.

**Měřítko.** Density počítá letokruhy na jednotku souřadnic objektu, presety jsou ale kvůli čitelnosti zvětšené
asi desetkrát (u smrku asi 11×, u borovice 13×). Hodnoty 26–36 dávají na objektu modelovaném v metrech letokruhy
široké asi 3 cm, skutečné dřevo má 1–5 mm. Realistické hodnoty (300–600) by vyžadovaly přeladit vlákna,
laloky a suky a ve viewportu by blikaly.

**Stáří stromu.** Stáří v bodě je přibližně Density × vzdálenost od dřeně v souřadnicích objektu.
Stáří se tedy nastavuje nepřímo, přes Density a Center Location, a závisí na velikosti objektu.

**Tvar kmene.** Kmen je válec kolem osy Z s náklonem a laloky. Model nezahrnuje sbíhavost kmene,
excentrický růst nakloněných stromů (tlakové dřevo) ani širší juvenilní letokruhy u dřeně.
Šířka roku je stejná po celém obvodu kmene, mění ji jen laloky.

**Suky.** Větve jsou rovné a rozmístěné podle zlatého úhlu, skutečné jehličnany mají větve v přeslenech.
Velikost suku vzniká z Death Year a Ring Ratio zároveň, takže se hůř předvídá.
Každý suk je skupina uzlů, takže desítky suků zpomalí kompilaci shaderu.

**Barvy a úpravy.** Barvy pocházejí z různých studií a přístrojů, změřené jsou jen průměry
a kontrast mezi jarním a letním dřevem je odhad. Posun povrchové úpravy je stejný pro všechny dřeviny
a byl změřený na jiných dřevinách (olše, guatambú). Vzhled závisí na view transform,
presety jsou kalibrované ve Standard.

**Povrch.** Vlákna mění jen barvu a reliéf. Materiál nemá anizotropní lesk podél vláken.


### Zdroje

- Peachey, D. R. (1985). Solid texturing of complex surfaces. *Computer Graphics (SIGGRAPH '85)*, 19(3).
- Larsson, M., Ijiri, T., Yoshida, H., Huber, J. A. J., Fredriksson, M., Broman, O., Igarashi, T. (2022).
  Procedural texturing of solid wood with knots. *ACM Transactions on Graphics*, 41(4).
- Wayward Art Company. *Procedural Wood Material in Blender*. YouTube. https://www.youtube.com/watch?v=NPiK25I07TE
- Czajka, Fabisiak (2016). Šířka letokruhů smrku, borovice a modřínu ve stejném porostu.
- J. Wood Sci. (2021). Barva smrkové dýhy (kontrolní vzorky, tabulka 3).
- Dinulică a kol. (2026). *Forests* 17:472. Barva jedle.
- Grekin, M. (2007). *Wood and Fiber Science* 39(2). Barva běli a jádra borovice.
- Gierlinger, N. a kol. (2004). *Trees* 18:102. Barva jádra modřínu opadavého.
- Dzurenda, L. (2018). *Drewno* 61(202). Barva javoru mléče.
- Dinulică a kol. (2015). Rezonanční smrk.
- Michalec a kol. (2020). Smrk z horských a nížinných porostů.
- Silva Fennica 439. Smrk na hnojených plantážích.
- Prietzkof a kol. (2014). Borovice ze severního Švédska.
- Fabisiak a kol. (2021). Dominantní a potlačená borovice.
- Polymers (2023), 15, 747. Smrk s 2K polyuretanovým lakem.
- Univ. Brașov. Změna barvy olšové dýhy za okenním sklem.
- agro.icm.edu.pl. Změna barvy dřeva guatambú po rostlinných olejích.
<!-- TODO: doplnit plné názvy a autory u zkrácených položek -->
