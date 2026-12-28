# LIFAair LAM05 Home Assistant

[English version](README.md)

Lokalne odczyty jakości powietrza i sterowanie oczyszczaczem przez sterownik LIFAair LAM05. Bez
chmury i bez konta, a aplikacja LIFAair nie jest konieczna.

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=remeyes&repository=LIFAair-LAM05-Home-Assistant&category=integration)
[![Config flow](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=lam05)

To integracja niestandardowa, a nie dodatek (add-on) do Home Assistant OS. Działa na każdym typie
instalacji, także na Home Assistant OS.

## Co umożliwia

- Podgląd CO₂, pyłów, TVOC i formaldehydu na pulpitach, z historią i statystykami długoterminowymi.
- Włączanie i wyłączanie oczyszczacza oraz zmianę trybu i prędkości.
- Automatyzacje, np. Turbo przy wzroście PM2,5 albo tryb nocny przed snem.
- Kontrolę stanu filtrów.

### Encje

| Encja | Szczegóły | Wymaga oczyszczacza |
|---|---|---|
| CO2 | ppm | nie |
| PM1 | µg/m³ | nie |
| PM2,5 | µg/m³ | nie |
| PM10 | µg/m³ | nie |
| TVOC | µg/m³ | nie |
| Formaldehyd | mg/m³ | nie |
| Temperatura | °C | tak |
| Wilgotność | % | tak |
| Filtr wstępny | % | tak |
| Filtr HEPA | % | tak |
| Filtr węglowy | % | tak |
| Oczyszczacz (wentylator) | włącz/wyłącz, prędkość w %, Smart / Noc / Turbo | tak |
| Tryb | Wyłączony, Smart, Noc, Turbo, Ręczny | tak |
| Moc | 0-121 w skali sterownika; przełącza w tryb ręczny | tak |
| Norma | norma jakości powietrza US albo CN | nie |
| Oczyszczacz połączony, App Control | diagnostyka | nie |

LAM05 działa też samodzielnie. Encje wymagające oczyszczacza są wtedy niedostępne albo nieznane i to
normalne. Dane odświeżają się co 10 sekund.

## Wymagania

- LIFAair LAM05 (typ Broadlink `0x4ec2`). Inne modele LIFAair nie są obsługiwane.
- Home Assistant 2025.3 lub nowszy.
- Sieć Wi-Fi **2,4 GHz** z WPA2. LAM05 nie obsługuje 5 GHz.
- Włączone **App Control** w menu sterownika, inaczej odrzuca on komendy. Odczyty działają bez tego.

## 1. Podłącz LAM05 do Wi-Fi

Pomiń, jeśli sterownik jest już w sieci. W przeciwnym razie wybierz jeden z dwóch sposobów:

| | A. Aplikacja LIFAair | B. Skrypt z tego repo |
|---|---|---|
| Potrzebujesz | telefonu z aplikacją | komputera z Pythonem 3.9 lub nowszym |
| Adres MAC | 6 ostatnich znaków, z odwrotu LAM05 | niepotrzebny |
| Adres IP sterownika | sprawdzasz w routerze | podaje go skrypt |

### Sposób A: aplikacja LIFAair

1. Połącz telefon z siecią 2,4 GHz.
2. Dodaj LAM05 w aplikacji LIFAair zgodnie z jej instrukcjami. Aplikacja wymaga podania **6 ostatnich
   znaków adresu MAC**, które są na odwrocie LAM05.
3. Znajdź LAM05 po adresie MAC na liście urządzeń w routerze i zarezerwuj jego adres IP.
4. Przejdź do [kroku 2](#2-zainstaluj-integrację), a przy dodawaniu integracji podaj ten adres IP.

### Sposób B: skrypt, bez aplikacji

Adres MAC nie jest potrzebny ani tutaj, ani w integracji.

Sterownik odczytuje nazwę sieci i hasło z pakietów w eterze, więc komputer musi być przez kilka minut
w 2,4 GHz. Skrypt uruchom na zwykłym komputerze, nie na Home Assistant OS. Wymaga Pythona 3.9 lub
nowszego, bez dodatkowych bibliotek.

1. Połącz komputer z 2,4 GHz. Gdy oba pasma mają wspólną nazwę, wyłącz na ten czas 5 GHz w routerze.
   Nazwy sieci 2,4 GHz nie zmieniaj, bo LAM05 ją zapamięta.
2. Pobierz [lam05_wifi.py](https://raw.githubusercontent.com/remeyes/LIFAair-LAM05-Home-Assistant/main/tools/lam05_wifi.py) i uruchom:

   ```bash
   python3 lam05_wifi.py
   ```

   Na Windows użyj `py lam05_wifi.py`. Skrypt sprawdza pasmo i w 5 GHz nie zacznie nadawania.
3. Podaj nazwę sieci i hasło. Hasło może mieć najwyżej 32 znaki (polskie litery liczą się podwójnie)
   i nie jest widoczne podczas wpisywania.
4. Na LAM05 wybierz Settings → Wi-Fi connection i potwierdź, a potem naciśnij Enter w skrypcie. Nie
   przerywaj: trzy warianty transmisji trwają razem do 4 minut.
5. `Połączony! IP: ...` oznacza sukces. Zarezerwuj ten adres IP w routerze i włącz z powrotem 5 GHz.

> Podczas tego kroku ktoś w zasięgu radiowym mógłby odczytać hasło Wi-Fi. Oryginalna aplikacja
> LIFAair działa tak samo.

## 2. Zainstaluj integrację

**HACS (zalecane)**

1. Użyj przycisku HACS powyżej albo w HACS otwórz ⋮ → Niestandardowe repozytoria, dodaj
   `https://github.com/remeyes/LIFAair-LAM05-Home-Assistant` i wybierz typ Integracja.
2. Pobierz **LIFAair LAM05** i zrestartuj Home Assistant.

**Ręcznie:** skopiuj `custom_components/lam05` do `config/custom_components/` i zrestartuj Home
Assistant.

## 3. Dodaj sterownik

Otwórz Ustawienia → Urządzenia i usługi → Dodaj integrację → **LIFAair LAM05** i podaj adres IP
sterownika. Jeśli adres się później zmieni, dodaj integrację ponownie z nowym: istniejący wpis
zostanie zaktualizowany, bez duplikatu.

## Historia i wykresy

Home Assistant sam zapisuje wszystkie czujniki LAM05, nie trzeba niczego włączać. Przechowuje dwa
rodzaje danych:

- **Szczegółowa historia:** każda zmiana, domyślnie z ostatnich 10 dni.
- **Statystyki długoterminowe:** średnia, minimum i maksimum z każdej godziny, bez limitu czasu.

Historia zaczyna się od dodania integracji. Okresy, gdy LAM05 był niedostępny, pozostają puste.

### Wykresy na pulpicie

Identyfikatory encji zależą od języka i obszaru, więc zamień poniższe na swoje.

Dodaj kartę, wybierz Ręcznie i wklej jedną z poniższych. Pierwsza pokazuje CO₂ z tygodnia, druga pyły
z ostatniej doby.

```yaml
type: statistics-graph
title: CO2, ostatnie 7 dni
entities:
  - sensor.lam05_co2
period: hour
days_to_show: 7
stat_types:
  - mean
  - min
  - max
chart_type: line
```

```yaml
type: history-graph
title: Pyły, ostatnie 24 godziny
hours_to_show: 24
entities:
  - sensor.lam05_pm1
  - sensor.lam05_pm2_5
  - sensor.lam05_pm10
```

### Dane dla innych integracji i własnych interfejsów

Dane są w standardowym rejestratorze Home Assistant, więc może z nich korzystać wszystko, co czyta
historię lub statystyki, także niestandardowe karty wykresów.

W skryptach i automatyzacjach (Home Assistant 2025.6 lub nowszy):

```yaml
action: recorder.get_statistics
data:
  statistic_ids:
    - sensor.lam05_co2
  start_time: "{{ now() - timedelta(days=7) }}"
  period: hour
  types:
    - mean
    - min
    - max
response_variable: lam05_history
```

We własnej karcie lub panelu:

```js
const stats = await hass.callWS({
  type: "recorder/statistics_during_period",
  start_time: new Date(Date.now() - 7 * 24 * 3600 * 1000).toISOString(),
  statistic_ids: ["sensor.lam05_co2"],
  period: "hour",
  types: ["mean", "min", "max"],
});
// stats["sensor.lam05_co2"] = [{ start, end, mean, min, max }, ...]
```

Spoza Home Assistant użyj [REST API](https://developers.home-assistant.io/docs/api/rest/)
(`/api/history/period`) z tokenem dostępu długoterminowego.

## Przykłady automatyzacji

Identyfikatory encji zależą od języka i obszaru, więc zamień poniższe na swoje.

```yaml
alias: Turbo przy wysokim PM2,5
triggers:
  - trigger: numeric_state
    entity_id: sensor.lam05_pm2_5
    above: 35
    for: "00:05:00"
actions:
  - action: fan.set_preset_mode
    target:
      entity_id: fan.lam05_oczyszczacz
    data:
      preset_mode: turbo
```

```yaml
alias: Wietrzenie przy wysokim CO2
triggers:
  - trigger: numeric_state
    entity_id: sensor.lam05_co2
    above: 1200
    for: "00:10:00"
actions:
  - action: persistent_notification.create
    data:
      message: "CO2: {{ states('sensor.lam05_co2') }} ppm. Pora przewietrzyć."
```

Tryby w automatyzacjach: `auto` (Smart), `night` (Noc), `turbo`.

## Rozwiązywanie problemów

**Home Assistant nie może się połączyć, choć router pokazuje LAM05.** Home Assistant nie musi być
w 2,4 GHz, ale router musi przekazywać ruch między nim a LAM05. Niektóre routery nie robią tego dla
urządzeń w 5 GHz.

- Sprawdzaj z Home Assistant, a nie z laptopa. Laptop w 5 GHz może nie dostać odpowiedzi, choć Home
  Assistant działa poprawnie.
- Podłącz serwer Home Assistant kablem albo przez 2,4 GHz.
- W routerze wyłącz izolację klientów (AP isolation), a potem łączenie pasm (Band Steering, Smart
  Connect).
- Po zmianach w Wi-Fi odłącz LAM05 od prądu na 10 sekund.

**Skrypt Wi-Fi nie dostaje potwierdzenia.** Sprawdź, czy komputer nadal jest w 2,4 GHz i czy hasło
jest poprawne. Poszukaj też LAM05 w routerze: zapora może blokować samo potwierdzenie.

**Oczyszczacz jest niedostępny.** Sprawdź, czy jest włączony i sparowany z LAM05. Stan pokazuje encja
Oczyszczacz połączony.

**Komendy są odrzucane.** Włącz App Control w menu sterownika.

Nadal nie działa? [Zgłoś problem](https://github.com/remeyes/LIFAair-LAM05-Home-Assistant/issues), podając wersję Home
Assistant i wpisy z logu dotyczące `lam05`. Usuń z nich hasła i inne prywatne dane.

## Stan

| Część | Sprawdzone |
|---|---|
| Odczyty | tak, firmware 10026, Home Assistant 2026.12 |
| Sterowanie oczyszczaczem | jeszcze nie w działającym Home Assistant |
| Podłączanie do Wi-Fi | transmisja tak, z macOS; skryptu nie próbowano na Windows ani Linuksie |

To nieoficjalny projekt społeczności, niezwiązany z LIFAair ani Broadlink. Używa biblioteki
[broadlink-async](https://github.com/DAB-LABS/broadlink-async).

Kod na licencji [MIT](LICENSE).
