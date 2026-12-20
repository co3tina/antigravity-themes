# Antigravity Themes

Kolekcja niestandardowych motywów UI dla Google Antigravity (palety kolorów, podświetlanie składni oraz animowane tapety SVG).

## Dostępne motywy

### Abyssal Neon (`abyssal-neon`)
Ciemny motyw w klimacie bioluminescencyjnej głębi oceanu (`#07111a`) ze stonowanymi akcentami cyjanu, morskiej mięty i delikatnego fioletu.
- **Kontrast:** wszystkie główne pary kolorów i podświetlanie składni zweryfikowane pod kątem WCAG AA.
- **Animowane tapety SVG:**
  - `assets/home.svg` — pulsujące meduzy, ławice prostych rybek, kołyszące się wodorosty i migoczący plankton na ekranie głównym.
  - `assets/chat.svg` — spokojne, przygaszone tło głębinowe dla okna rozmowy.
  - `assets/chat-column.svg` — delikatne wodorosty i małe meduzy zakotwiczone na krawędziach kolumny czytania (bez rozciągania i bez zakłócania tekstu).
- **Dostępność:** pełne wsparcie `@media (prefers-reduced-motion: reduce)`.

## Instalacja

Skopiuj katalog wybranego motywu do katalogu wtyczek Antigravity (`~/.gemini/config/plugins/`).

Przykład (powłoka `fish` / Linux):

```fish
git clone https://github.com/co3tina/antigravity-themes.git
cp -r antigravity-themes/abyssal-neon ~/.gemini/config/plugins/abyssal-neon
```

Następnie w Antigravity:
1. Otwórz sekcję **Plugins / Customizations** i upewnij się, że wtyczka `abyssal-neon` jest włączona.
2. Kliknij **Apply** na karcie motywu **Abyssal Neon** lub wybierz go w **Settings > Appearance > Preset**.

## Licencja

MIT — szczegóły w pliku [LICENSE](./LICENSE).
