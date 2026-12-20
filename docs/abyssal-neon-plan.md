# Plan motywu: Abyssal Neon (Bioluminescencyjna Głębia)

Plan utworzenia i zapakowania niestandardowego motywu UI dla Antigravity jako globalnej wtyczki w katalogu `~/.gemini/config/plugins/abyssal-neon/`.

## Podsumowanie ustaleń projektowych

| Obszar | Wybrany kierunek |
| :--- | :--- |
| **Nazwa motywu (preset)** | `Abyssal Neon` (tryb `dark`) |
| **Powierzchnie tapet** | `home` + `chat` + `chatColumn` (pełniejsza scena na ekranie głównym, spokojniejsze i odsunięte ku krawędziom tło w czacie) |
| **Paleta bazowa** | Bioluminescencyjna Głębia — ciemny granatowo-morski `#07111a` + stonowane neony: cyjan, morska mięta, delikatny fiolet/magenta |
| **Styl kształtów** | Proste sylwetki z wyraźnym neonowym konturem, miękką poświatą (`feGaussianBlur`) i subtelnym półprzezroczystym wypełnieniem |
| **Tempo animacji** | Powolny, hipnotyczny dryf (pętle `18–45 s`) + pełne wsparcie `@media (prefers-reduced-motion: reduce)` |
| **Podświetlanie składni** | Zharmonizowane, stonowane neony spełniające wymogi czytelności WCAG AA |

---

## 1. Struktura wtyczki

```text
~/.gemini/config/plugins/abyssal-neon/
├── plugin.json               # Metadane wtyczki (name: "abyssal-neon")
├── themes/
│   └── abyssal-neon.json     # Definicja palety seeds, syntax oraz tapet (<= 64 KiB)
└── assets/
    ├── home.svg              # Animowana scena główna (meduzy, ławica ryb, rośliny, plankton)
    ├── chat.svg              # Spokojne, przygaszone tło głębinowe dla okna rozmowy
    └── chat-column.svg       # Elementy zakotwiczone po bokach kolumny tekstu (bez rozciągania)
```

> [!NOTE]
> Katalog `abyssal-neon` nie koliduje z żadną istniejącą wtyczką w `~/.gemini/config/plugins/`, a nazwa `Abyssal Neon` nie koliduje z wbudowanymi presetami.

---

## 2. Paleta kolorów UI i kontrast (WCAG AA)

Wszystkie kolory akcentowe są lekko zmiękczone (bez rażącego `#00ffff` / `#ff00ff`), aby neonowe akcenty wyraźnie odcinały się od ciemnej głębi, ale nie męczyły wzroku podczas długiej pracy.

### Główne i rozszerzone tokeny (`seeds`)

| Token | Kolor | Rola | Zweryfikowany kontrast |
| :--- | :--- | :--- | :--- |
| `background` | `#07111a` | Głębokie granatowo-morskie tło główne | — |
| `foreground` | `#dbeaf2` | Główny tekst (chłodna złamana biel) | **15.45:1** (na `background`), **14.17:1** (na `card`) |
| `primary` | `#38d9d9` | Główny akcent bioluminescencyjny (cyjan) | — |
| `primaryForeground` | `#05141a` | Tekst na przyciskach `primary` | **10.79:1** (na `primary`) |
| `codeForeground` | `#7ae7e5` | Kod inline | **13.03:1** (na `background`), **11.95:1** (na `card`) |
| `sidebar` / `sidebarStrong` | `#050c13` / `#040a10` | Pasek boczny | — |
| `card` / `cardStrong` | `#0d1b28` / `#112334` | Karty, pole wpisywania, prompty użytkownika | — |
| `homeGlow` | `#38d9d922` | Subtelna poświata na ekranie głównym | — |
| `border` / `borderStrong` | `#38d9d924` / `#5eead444` | Delikatne świetliste krawędzie | — |
| `cardBorder` / `cardBorderStrong` | `#38d9d92e` / `#5eead452` | Obramowanie kart | — |
| `link` | `#5eead4` | Linki (morska mięta) | **12.86:1** (na `background`), **11.79:1** (na `card`) |
| `success` | `#5ee8a7` | Status sukcesu | **11.27:1** (na `card`) |
| `warning` | `#f2c66d` | Status ostrzeżenia | **10.85:1** (na `card`) |
| `error` | `#f7768e` | Status błędu (koralowy róż) | **6.59:1** (na `card`) |

### Podświetlanie składni (`syntax`)

- `comment`: `#6c8ea4` (kontrast **5.02:1** na `card`)
- `keyword` / `operator`: `#c084fc` (miękki neonowy fiolet) / `#7dd3fc`
- `function` / `className`: `#38d9d9` (cyjan) / `#67e8f9`
- `string` / `inserted`: `#5ee8a7` (bioluminescencyjna mięta)
- `number` / `constant` / `regex`: `#f2c66d` (ciepły bursztyn) / `#e879f9` (stonowana magenta)
- `tag` / `deleted`: `#f7768e` (koralowy róż)
- `property` / `attrName` / `variable`: `#93c5fd` / `#a5f3fc` / `#dbeaf2`

---

## 3. Architektura animowanych tapet SVG

Wszystkie tapety będą czystym, poprawnym XML SVG (`<= 512 KiB`, bez skryptów i zasobów zewnętrznych), animowanym wyłącznie przez natywny CSS `@keyframes` oraz zatrzymującym ruch przy `@media (prefers-reduced-motion: reduce)`.

### A. `assets/home.svg` (`wallpapers.home`, `opacity: 0.95`)
Uwzględnia wbudowaną maskę zanikania Antigravity dla ekranu Home (100% widoczności w górnych 0–12%, 60% przy 35%, 25% przy 55%, zanik w 85–100%):
- **Meduzy (3 sztuki, różne skale i głębia):** proste kopuły z delikatnymi falującymi mackami; kontur w cyjanie (`#4deeea`) i miękkim fiolecie (`#c084fc`), bardzo delikatne półprzezroczyste wnętrze i filtr `feGaussianBlur` (miękka poświata, bez efektu „oślepiania”). Powolne pulsowanie kopuły i unoszenie się w cyklach `22–34 s`.
- **Proste neonowe rybki (2 małe ławice):** minimalistyczne opływowe kształty z rozwidlonym ogonem, przesuwające się leniwie w przeciwnych kierunkach na górnej i środkowej wysokości (`28–45 s`).
- **Rośliny morskie / wodorosty:** smukłe, uproszczone łodygi i listki po lewej i prawej krawędzi ekranu, delikatnie kołyszące się w prądzie (`18–26 s`), tak aby górne końcówki były dobrze widoczne przed maską zanikania.
- **Plankton / świetliste bąbelki:** drobne punkty w kolorze mięty i fioletu o powolnym migotaniu (`opacity` 0.15 ↔ 0.55).

### B. `assets/chat.svg` (`wallpapers.chat`, `opacity: 0.55`)
- Bardzo spokojny, ciemny gradient głębinowy z subtelnymi, rozproszonymi świetlistymi drobinami planktonu i dwiema dalekimi, bardzo przygaszonymi sylwetkami rybek przepływających powoli przez tło (`38–45 s`).
- Brak jasnych obiektów w centrum, dzięki czemu odpowiedzi asystenta (renderowane bez nieprzezroczystej bańki) zachowują pełną czytelność.

### C. `assets/chat-column.svg` (`wallpapers.chatColumn`, `opacity: 0.72`)
- Używa `preserveAspectRatio="none"` na głównym `<svg>` oraz **zagnieżdżonych `<svg>` zakotwiczonych osobno do lewej (`x="0"`) i prawej (`x="100%"` / `xMaxYMid`) krawędzi** kolumny czytania, dzięki czemu kształty nigdy nie ulegają rozciągnięciu przy zmianie szerokości okna.
- Po lewej i prawej stronie kolumny umieszcza delikatne, kołyszące się neonowe wodorosty oraz po jednej małej, spokojnie dryfującej meduzie przy zewnętrznym marginesie — środek kolumny pozostaje całkowicie czysty dla tekstu i bloków kodu.

---

## 4. Plan weryfikacji

Po utworzeniu plików wtyczki przeprowadzimy automatyczną weryfikację:
1. Walidacja składni `plugin.json` i `themes/abyssal-neon.json` (poprawny JSON, zgodność ze schematem, limit `<= 64 KiB`).
2. Walidacja wszystkich plików `.svg` parserem XML (`xml.etree.ElementTree` — brak błędów XML, poprawny namespace `http://www.w3.org/2000/svg`, brak DTD, rozmiar `<= 512 KiB`, obecność `prefers-reduced-motion`).
3. Weryfikacja ścieżek względnych i uprawnień plików w `~/.gemini/config/plugins/abyssal-neon/`.
4. Przekazanie klikalnego linku do wtyczki `[Abyssal Neon](customization://abyssal-neon)` wraz z instrukcją włączenia i podglądu ekranu Home oraz czatu.
