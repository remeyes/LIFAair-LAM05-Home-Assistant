# LIFAair LAM05 dla Home Assistant

Lokalne odczyty i sterowanie oczyszczaczem przez sterownik LAM05 (Broadlink `0x4ec2`), bez chmury.

## Co udostępnia

- wentylator: włącz/wyłącz, Smart, Noc, Turbo, prędkość,
- lista trybów (wyłączony, Smart, Noc, Turbo, ręczny) i suwak mocy 0-121,
- czujniki: CO₂, TVOC, formaldehyd, PM1, PM2,5, PM10, temperatura, wilgotność,
- filtry (%): wstępny, HEPA, węglowy,
- stan: oczyszczacz połączony, App Control,
- wybór normy US/CN.

## Instalacja

Skopiuj `custom_components/lam05` do `config/custom_components/`, zrestartuj Home Assistant,
potem Ustawienia → Urządzenia i usługi → Dodaj integrację → **LIFAair LAM05** i podaj adres IP
sterownika. Adres najlepiej zarezerwować w routerze.

App Control w menu sterownika musi być włączone, inaczej komendy są odrzucane.

## Stan

Sprawdzone na firmware 10026 poza Home Assistant (dekodowanie i odczyt).
W działającym Home Assistant jeszcze nie.
