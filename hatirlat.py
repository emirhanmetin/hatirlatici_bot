"""Bugün açıklanacak program sonuçlarını Telegram'dan bildirir.

hatirlaticilar.txt içindeki "GG.AA.YYYY | Program adı" satırlarını okur; tarihi
bugüne (Türkiye saati) eşit olanlar için mesaj gönderir.

Ortam değişkenleri: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
  --test   : tarih bakmadan deneme mesajı gönderir
  --kuru   : göndermeden ne gönderileceğini yazdırır
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DOSYA = Path(__file__).with_name("hatirlaticilar.txt")
TR = timezone(timedelta(hours=3))  # Türkiye: yaz/kış saati yok, sabit UTC+3


def oku(dosya: Path):
    hatirlaticilar, hatalar = [], []
    for no, satir in enumerate(dosya.read_text(encoding="utf-8").splitlines(), 1):
        satir = satir.strip()
        if not satir or satir.startswith("#"):
            continue
        parcalar = [p.strip() for p in satir.split("|")]
        try:
            if len(parcalar) not in (2, 3) or not parcalar[1]:
                raise ValueError
            tarih = datetime.strptime(parcalar[0], "%d.%m.%Y").date()
            tur = _tur(parcalar[2] if len(parcalar) == 3 else "sonuç")
        except ValueError:
            hatalar.append(f"{no}. satır anlaşılamadı: {satir}")
            continue
        hatirlaticilar.append((tarih, parcalar[1], tur))
    return hatirlaticilar, hatalar


def _tur(metin: str) -> str:
    m = metin.casefold().replace("ı", "i")
    if m.startswith("sonu") or not m:
        return "sonuç"
    if "basvuru" in m or "başvuru" in m:
        return "son başvuru"
    raise ValueError


def mesajlar_bugun(hatirlaticilar, bugun):
    yarin = bugun + timedelta(days=1)
    for tarih, ad, tur in hatirlaticilar:
        if tur == "sonuç" and tarih == bugun:
            yield f"📢 {ad} sonuçları bugün açıklanıyor! ({bugun:%d.%m.%Y})"
        elif tur == "son başvuru" and tarih == yarin:
            yield f"⏳ Yarın {ad} için son başvuru günü! ({tarih:%d.%m.%Y})"
        elif tur == "son başvuru" and tarih == bugun:
            yield f"⏰ Bugün {ad} için SON BAŞVURU günü! Başvurmadıysan unutma. ({bugun:%d.%m.%Y})"


def gonder(metin: str) -> None:
    # Sık yapılan yapıştırma hatalarını temizle: boşluk, tırnak, başta "bot"
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip().strip("'\"").strip()
    if token.lower().startswith("bot") and ":" in token:
        token = token[3:]
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip().strip("'\"").strip()
    if not token or not chat_id:
        raise SystemExit("HATA: TELEGRAM_BOT_TOKEN veya TELEGRAM_CHAT_ID secret'ı boş/eksik.")
    if ":" not in token:
        raise SystemExit("HATA: TELEGRAM_BOT_TOKEN '123456789:ABC...' biçiminde olmalı "
                         "(içinde ':' yok — yanlış değer girilmiş olabilir, ör. chat ID).")
    veri = urllib.parse.urlencode({"chat_id": chat_id, "text": metin}).encode()
    istek = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=veri)
    try:
        with urllib.request.urlopen(istek, timeout=20) as yanit:
            sonuc = json.load(yanit)
    except urllib.error.HTTPError as e:
        aciklama = e.read().decode("utf-8", "replace")[:200]
        ipucu = {
            401: "Token geçersiz — BotFather'dan token'ı yeniden kopyala.",
            404: "Token geçersiz — BotFather'dan token'ı yeniden kopyala.",
            400: "Chat ID yanlış ya da bota /start yazılmamış.",
            403: "Bot engellenmiş veya bota hiç /start yazılmamış.",
        }.get(e.code, "")
        raise SystemExit(f"HATA: Telegram {e.code}: {aciklama}\n→ {ipucu}") from None
    if not sonuc.get("ok"):
        raise RuntimeError(f"Telegram hatası: {sonuc}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolunda emoji hatası olmasın
    kuru = "--kuru" in sys.argv
    if "--test" in sys.argv:
        mesajlar = ["✅ Hatırlatıcı çalışıyor. Sonuç günü gelince buradan haber vereceğim."]
    else:
        bugun = datetime.now(TR).date()
        hatirlaticilar, hatalar = oku(DOSYA)
        mesajlar = list(mesajlar_bugun(hatirlaticilar, bugun))
        if hatalar:
            mesajlar.append("⚠️ hatirlaticilar.txt içinde okunamayan satır var:\n" + "\n".join(hatalar))

    if not mesajlar:
        print("Bugün için hatırlatıcı yok.")
        return 0
    for m in mesajlar:
        print(("[kuru] " if kuru else "Gönderiliyor: ") + m)
        if not kuru:
            gonder(m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
