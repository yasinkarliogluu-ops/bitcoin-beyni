print("BASLADI", flush=True)
import requests
import time
import os

TREND = {
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT",
    "XRPUSDT", "DOGEUSDT", "ADAUSDT", "LINKUSDT",
    "AVAXUSDT", "NEARUSDT"
}


def rsi(k):
    g = sum(max(k[i] - k[i - 1], 0)
            for i in range(len(k) - 14, len(k)))

    l = sum(max(k[i - 1] - k[i], 0)
            for i in range(len(k) - 14, len(k))) or 0.000001

    return round(100 - 100 / (1 + g / l))


def puanla(s):
    try:
        k = requests.get(
            "https://data-api.binance.vision/api/v3/klines",
            params={
                "symbol": s,
                "interval": "1h",
                "limit": 60
            },
            timeout=10
        ).json()

        if not isinstance(k, list) or len(k) < 50:
            return None

        kapanis = [float(x[4]) for x in k]
        hacim = [float(x[5]) for x in k]

        fiyat = kapanis[-1]
        r = rsi(kapanis)

        ema20 = sum(kapanis[-20:]) / 20
        ema50 = sum(kapanis[-50:]) / 50

        oran = hacim[-1] / (sum(hacim[-21:-1]) / 20 or 1)
        degisim = (kapanis[-1] / kapanis[-24] - 1) * 100

        puan = 0
        sebep = []

        if fiyat > ema20 > ema50:
            puan += 25
            sebep.append("Trend yukari")

        elif fiyat > ema20:
            puan += 15
            sebep.append("EMA20 ustu")

        if 50 <= r <= 65:
            puan += 20
            sebep.append(f"RSI iyi {r}")

        elif 40 <= r < 50:
            puan += 10
            sebep.append(f"RSI toparliyor {r}")

        elif r > 75:
            puan -= 10
            sebep.append(f"RSI sisik {r}")

        if oran >= 2:
            puan += 20
            sebep.append(f"Hacim x{oran:.1f}")

        elif oran >= 1.3:
            puan += 12
            sebep.append(f"Hacim x{oran:.1f}")

        if 0 < degisim < 8:
            puan += 15
            sebep.append(f"24s %{degisim:.1f}")

        elif degisim >= 8:
            puan += 5
            sebep.append(f"24s cok yukselmis %{degisim:.1f}")

        if fiyat >= max(kapanis[-24:-1]) * 0.995:
            puan += 10
            sebep.append("Zirveye yakin")

        base = s[:-4]

        if base.startswith("1000"):
            base = base[4:]

        try:
            fr_data = requests.get(
                "https://www.okx.com/api/v5/public/funding-rate",
                params={"instId": f"{base}-USDT-SWAP"},
                timeout=10
            ).json().get("data", [])

            fr = float(fr_data[0]["fundingRate"])

            oi = requests.get(
                "https://www.okx.com/api/v5/rubik/stat/contracts/open-interest-history",
                params={
                    "ccy": base,
                    "period": "1H"
                },
                timeout=10
            ).json().get("data", [])

            oi_artis = (
                float(oi[0][1]) / float(oi[-1][1])
                if len(oi) > 4 and float(oi[-1][1])
                else 1
            )

            if fr < -0.0001 and oi_artis > 1.01 and oran >= 1.3:
                puan += 25
                sebep.append(
                    f"SIKISMA Funding ters {fr*100:.3f} OI x{oi_artis:.2f}"
                )

        except Exception as e:
            print("OKX veri hatasi:", s, e)

        return puan, sebep, fiyat, r, oran, degisim

    except Exception as e:
        print("Coin analiz hatasi:", s, e)
        return None


def gonder(mesaj):
    token = os.environ.get("BOT_TOKEN")
    chat = os.environ.get("CHAT_ID")

    if not token or not chat:
        print("BOT_TOKEN veya CHAT_ID eksik")
        return

    try:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data={
                "chat_id": chat,
                "text": mesaj
            },
            timeout=10
        )

    except Exception as e:
        print("Telegram hatasi:", e)


gonder("Bitcoin Beyin basladi")

while True:
    try:
        for s in TREND:
            x = puanla(s)
            print(s, x[0] if x else None, flush=True)

            if x and x[0] >= 60:
                gonder(
                    f"{s} PUAN {x[0]}\n"
                    f"Fiyat {x[2]} RSI {x[3]} "
                    f"Hacim x{x[4]:.1f} 24s %{x[5]:.1f}\n"
                    + ", ".join(x[1])
                )

            time.sleep(1)

    except Exception as e:
        print("Bot dongu hatasi:", e)

    time.sleep(300)
