"""Podłącza sterownik LIFAair LAM05 do Wi-Fi 2,4 GHz bez aplikacji LIFAair.

  python3 tools/lam05_wifi.py        (Windows: py tools\\lam05_wifi.py)

Wystarczy Python 3.9, bez dodatkowych bibliotek. LAM05 działa tylko w 2,4 GHz, więc komputer
też musi na ten czas być w 2,4 GHz. Skrypt sprawdza pasmo i w 5 GHz nie zaczyna nadawania.

Format transmisji odtworzono z libNetworkAPI.so (LIFAair 4.5), funkcje
networkapi_easyconfig_v1/v2/v3. Sterownik nie jest jeszcze w sieci, więc nie odczyta treści
pakietów. Widzi jednak ich długości (a w v3 także adresy multicast) i to w nich zapisane są
nazwa sieci i hasło.

UWAGA: podczas konfiguracji ktoś w zasięgu radiowym mógłby odczytać hasło. Oryginalna aplikacja
działa tak samo.
"""

from __future__ import annotations

import argparse
import getpass
import json
import random
import re
import socket
import struct
import subprocess
import sys
import time

DATA_PORT = 15000
REPLY_PORT = 15001
MULTICAST = "224.0.0.251"
BROADCAST = "255.255.255.255"
PACKET_DELAY = 0.0036
CONFIG_DONE = 0x0E


# --- kodowanie -------------------------------------------------------------

def frame(ssid: bytes, password: bytes) -> bytes:
    """Ramka v2/v3: długość, suma kontrolna, SSID, hasło."""
    body = ssid + (b"\0" if len(ssid) < 32 else b"")
    body += password + (b"\0" if len(password) < 32 else b"")
    length = len(body) + 2
    return bytes([length, (length + sum(body)) & 0xFF]) + body


def lengths_v2(data: bytes) -> list[int]:
    """Każda długość niesie 3 bity ramki oraz swój numer kolejny."""
    bits = [(byte >> i) & 1 for byte in data for i in range(8)]
    return [
        50 + 8 * n + sum(bit << i for i, bit in enumerate(bits[pos : pos + 3]))
        for n, pos in enumerate(range(0, len(bits), 3))
    ]


def address_v3(data: bytes, index: int) -> str:
    """Adres multicast v3 niosący jeden bajt ramki."""
    m = index % (len(data) + 5)
    value = {0: 5, 1: 25, 2: 5, 3: 25, 4: len(data)}.get(m)
    if value is None:
        value = data[m - 5]
    mask = (((value >> 5) + (m << 3)) & 0x1F) + 0x1F + ((m >> 2) & 0x1F)
    check = value & mask & 0x1F
    return socket.inet_ntoa(
        struct.pack(">I", 0xE0000000 | check << 15 | m << 8 | value)
    )


def _nibbles_v1(data: bytes) -> list[int]:
    out, prev, seq = [], 0, 0
    for byte in data:
        high, low = byte >> 4, byte & 0xF
        out.append(0x251 + (high | (prev ^ seq) << 4))
        out.append(0x251 + (low | (high ^ (seq + 1)) << 4))
        prev, seq = low, (seq + 2) & 0xF
    return out


def lengths_v1(ssid: bytes, password: bytes) -> list[int]:
    return (
        [0x577, len(ssid) + 0x1C]
        + _nibbles_v1(ssid)
        + [0x5B3, len(password) + 0x1D]
        + _nibbles_v1((password + b"\0")[:32])
    )


# --- wysyłanie -------------------------------------------------------------

def local_ip() -> str:
    """Adres karty z trasą domyślną (connect na UDP niczego nie wysyła)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("192.0.2.1", 9))
        return s.getsockname()[0]


class Sender:
    def __init__(self, ip: str):
        self.out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.out.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.out.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 7)
        self.out.setsockopt(
            socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip)
        )
        self.out.bind((ip, 0))
        self.reply = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.reply.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.reply.bind(("", REPLY_PORT))
        self.reply.setblocking(False)

    def close(self) -> None:
        self.out.close()
        self.reply.close()

    def send(self, host: str, size: int) -> None:
        self.out.sendto(bytes(size), (host, DATA_PORT))
        time.sleep(PACKET_DELAY)

    def poll(self):
        """Zwraca (ip, mac, typ), gdy sterownik potwierdzi połączenie."""
        while True:
            try:
                data, source = self.reply.recvfrom(2048)
            except (BlockingIOError, ConnectionResetError):
                return None
            if len(data) < 0x30:
                continue
            error, dev_type, message = struct.unpack_from("<hHH", data, 0x22)
            if error == 0 and message == CONFIG_DONE:
                self.out.sendto(data, source)  # potwierdzenie, jak w aplikacji
                return source[0], data[0x2A:0x30], dev_type


def round_v2_v3(tx: Sender, data: bytes, second: int, version: int):
    if version == 2:
        multicast = second % 23 < 8
    else:
        multicast = second % 25 < 15
    host = MULTICAST if multicast else BROADCAST
    for _ in range(2):
        tx.send(host, 5)
        tx.send(host, 25)
    sizes = list(enumerate(lengths_v2(data)))
    random.shuffle(sizes)
    for index, size in sizes:
        target = address_v3(data, index) if version == 3 and multicast else host
        tx.send(target, size)
        if found := tx.poll():
            return found
    return None


def round_v1(tx: Sender, ssid: bytes, password: bytes, gateway: str):
    for _ in range(5):
        tx.send(gateway, 3)
        tx.send(gateway, 23)
    for _ in range(2):
        for size in lengths_v1(ssid, password):
            tx.send(gateway, size)
    return tx.poll()


def configure(tx: Sender, ssid: bytes, password: bytes, gateway: str, seconds: int):
    data = frame(ssid, password)
    for version in (2, 3, 1):
        print(f"Nadaję, wariant v{version} (do {seconds} s)...", flush=True)
        start = time.monotonic()
        while (elapsed := time.monotonic() - start) < seconds:
            if version == 1:
                found = round_v1(tx, ssid, password, gateway)
            else:
                found = round_v2_v3(tx, data, int(elapsed), version)
            if found:
                return found
    return None


# --- pasmo Wi-Fi -----------------------------------------------------------

def _output(*command: str) -> str:
    try:
        result = subprocess.run(command, capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.decode("utf-8", "replace")


def band_macos(report: str, interface: str) -> str | None:
    """Pasmo z "system_profiler SPAirPortDataType -json"."""
    try:
        sections = json.loads(report)["SPAirPortDataType"]
    except (ValueError, KeyError):
        return None
    for section in sections:
        for card in section.get("spairport_airport_interfaces", []):
            if card.get("_name") == interface:
                network = card.get("spairport_current_network_information", {})
                channel = str(network.get("spairport_network_channel", ""))
                if match := re.search(r"\b([256])GHz", channel):
                    return match[1].replace("2", "2.4")
    return None


def band_linux(report: str) -> str | None:
    """Pasmo z "iw dev KARTA link"."""
    if match := re.search(r"freq:\s*(\d)", report):
        return {"2": "2.4", "5": "5"}.get(match[1], match[1])
    return None


def band_windows(report: str) -> str | None:
    """Pasmo z "netsh wlan show interfaces" (starsze wersje podają tylko kanał)."""
    if match := re.search(r":\s*(2[.,]4|5|6)\s*GHz", report):
        return match[1].replace(",", ".")
    if match := re.search(r"^\s*(?:Channel|Kana\S*)\s*:\s*(\d+)", report, re.MULTILINE):
        return "2.4" if int(match[1]) <= 14 else "5"
    return None


def current_band(ip: str) -> str | None:
    """Pasmo karty o tym adresie albo None (kabel lub nie da się ustalić)."""
    if sys.platform == "darwin":
        for name in _output("ifconfig", "-l").split():
            if f"inet {ip} " in _output("ifconfig", name):
                return band_macos(
                    _output("system_profiler", "SPAirPortDataType", "-json"), name
                )
    elif sys.platform.startswith("linux"):
        if match := re.search(
            rf"^\d+:\s+(\S+)\s+inet {re.escape(ip)}/", _output("ip", "-o", "-4", "addr"), re.M
        ):
            return band_linux(_output("iw", "dev", match[1], "link"))
    elif sys.platform == "win32":
        return band_windows(_output("netsh", "wlan", "show", "interfaces"))
    return None


# --- polecenie -------------------------------------------------------------

BAND_HELP = """Przełącz komputer na 2,4 GHz i uruchom skrypt ponownie. Gdy oba pasma mają wspólną nazwę,
wyłącz na ten czas 5 GHz w routerze. Nie zmieniaj nazwy sieci 2,4 GHz, bo LAM05 ją zapamięta."""


def main() -> int:
    parser = argparse.ArgumentParser(description="Podłącza LAM05 do Wi-Fi 2,4 GHz")
    parser.add_argument("--ssid", help="nazwa sieci (bez tego skrypt zapyta)")
    parser.add_argument("--ip", help="adres karty sieciowej tego komputera")
    parser.add_argument("--brama", help="adres routera, domyślnie x.x.x.1")
    parser.add_argument("--sekundy", type=int, default=75, help="czas na każdy wariant")
    parser.add_argument("--mimo-pasma", action="store_true", help="nadawaj także poza 2,4 GHz")
    args = parser.parse_args()

    ip = args.ip or local_ip()
    gateway = args.brama or ip.rsplit(".", 1)[0] + ".1"
    band = current_band(ip)
    print(f"Karta sieciowa: {ip}, router: {gateway}, pasmo: {f'{band} GHz' if band else 'nieznane'}")
    if band not in (None, "2.4") and not args.mimo_pasma:
        print(f"LAM05 nie odbiera {band} GHz. {BAND_HELP}")
        return 2
    if band is None:
        print("Nie udało się ustalić pasma. Upewnij się, że komputer jest w Wi-Fi 2,4 GHz.")

    ssid = (args.ssid or input("Nazwa sieci 2,4 GHz: ")).encode()
    password = getpass.getpass("Hasło Wi-Fi (nie będzie widoczne): ").encode()
    if not 1 <= len(ssid) <= 32 or len(password) > 32:
        print("Nazwa musi mieć 1-32 bajty, a hasło najwyżej 32 (limit sterownika).")
        return 2
    input("Na LAM05 wybierz Settings -> Wi-Fi connection, potwierdź i naciśnij Enter. ")

    tx = Sender(ip)
    try:
        found = configure(tx, ssid, password, gateway, args.sekundy)
    finally:
        tx.close()
    if not found:
        print("Brak potwierdzenia. Sprawdź hasło, a w routerze, czy LAM05 mimo to się połączył")
        print("(zapora komputera mogła zablokować samo potwierdzenie).")
        # Przy wspólnej nazwie pasm komputer potrafi zmienić pasmo w trakcie nadawania.
        if (band := current_band(ip)) not in (None, "2.4"):
            print(f"Komputer jest teraz w {band} GHz. {BAND_HELP}")
        return 1
    address, mac, _ = found
    # Kolejność bajtów MAC w tym pakiecie jest odwrócona, jak w całym Broadlink.
    print(f"Połączony! IP: {address}, MAC: {mac[::-1].hex(':')}")
    print("Zarezerwuj ten adres w routerze i podaj go w Home Assistant.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("\nPrzerwano.")
