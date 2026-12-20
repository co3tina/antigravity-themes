# Historia początków projektu: Abyssal Neon

Zapis kluczowych decyzji projektowych, założeń oraz przebiegu powstania motywu **Abyssal Neon** i repozytorium `antigravity-themes`.

- **Data utworzenia:** 2026-12-20
- **Pierwotna rozmowa (poza projektem):** `cc1a81a7-b668-4d0e-8965-bba1df06e323` (*„Animated Neon Ocean Theme Creation”*)
- **Pełny plan techniczny:** [abyssal-neon-plan.md](./abyssal-neon-plan.md)
- **Repozytorium GitHub:** https://github.com/co3tina/antigravity-themes (commit początkowy: `e4b2be9`)

---

## 1. Pierwotny prompt

> `/theme /plan /grill-me` Proszę o pomoc w zaplanowaniu i utworzeniu theme dla mnie. Chciałabym mieć tam animowane meduzy, ryby, rośliny itp. (proste kształty). Żeby ich kształty odznaczały się neonowo na tle, ale żeby też nie oślepiały użytkownika.

---

## 2. Decyzje projektowe (`/grill-me`)

| # | Pytanie | Wybrana odpowiedź |
| :--- | :--- | :--- |
| 1 | Na których ekranach wyświetlać animowaną scenę? | **Home + Chat** — pełniejsza scena u góry na ekranie głównym; spokojniejsze, przygaszone tło w czacie z elementami odsuniętymi bliżej krawędzi dla czytelności tekstu. |
| 2 | Kierunek kolorystyczny tła i neonów? | **Bioluminescencyjna Głębia** — ciemny granatowo-morski (`#07111a`) + przygaszone neony: cyjan, morska mięta i delikatny fiolet/magenta. |
| 3 | Styl prostych kształtów (meduz, ryb, roślin)? | **Neonowy kontur + miękka poświata** — czyste kształty z wyraźną świetlistą obwódką, lekkim rozmytym blaskiem (`glow`) i subtelnym półprzezroczystym wnętrzem. |
| 4 | Tempo i intensywność animacji? | **Powolny, hipnotyczny dryf (18–45 s)** — wolne pulsowanie meduz, leniwe przepływanie rybek, delikatne kołysanie roślin i migotanie planktonu. |
| 5 | Tryby kolorów i podświetlanie składni? | **Tylko tryb Dark** + pasujące stonowane neonowe podświetlanie składni zgodne z WCAG AA. |
| 6 | Nazwa motywu na liście presetów? | **Abyssal Neon** |

---

## 3. Przebieg wdrożenia

1. **Zatwierdzenie planu** (`plan.md`) — 2026-12-20 21:05 CET.
2. **Utworzenie wtyczki** w `~/.gemini/config/plugins/abyssal-neon/`:
   - `plugin.json` — manifest wtyczki
   - `themes/abyssal-neon.json` — paleta UI, podświetlanie składni (WCAG AA) i konfiguracja tapet
   - `assets/home.svg` — animowana scena na ekran główny (3 meduzy, 2 ławice rybek, wodorosty, plankton)
   - `assets/chat.svg` — spokojne, przygaszone tło głębinowe dla okna rozmowy
   - `assets/chat-column.svg` — wodorosty i małe meduzy zakotwiczone po bokach kolumny czytania
3. **Publikacja repozytorium** `/home/user/workspace/antigravity-themes` (2026-12-20 21:14 CET):
   - Publiczne repozytorium na GitHubie (`origin`: `git@github.com:co3tina/antigravity-themes.git`, gałąź `main`, commit `e4b2be9`)
   - Dodano `README.md` (z instrukcją instalacji pod `fish`), `LICENSE` (MIT), `.gitignore` oraz katalog `abyssal-neon/`.
