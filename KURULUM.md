# Telegram sonuç hatırlatıcısı — kurulum

Emlak Asistanı'ndan tamamen ayrıdır: kendi botu, kendi GitHub deposu var.
Her sabah 09:00 (TR) civarı GitHub çalıştırır; `hatirlaticilar.txt` içinde tarihi bugün olan
her program için Telegram'a **"📢 X sonuçları bugün açıklanıyor!"** mesajı gelir.

## 1. Telegram botu oluştur (2 dk)
1. Telegram'da **@BotFather**'ı aç → `/newbot` → bir ad ve `..._bot` ile biten bir kullanıcı adı ver.
2. Verdiği **token**'ı kopyala (ör. `123456:ABC...`). Kimseyle paylaşma.
3. Yeni botunu aç ve **Başlat**'a (/start) bas. Bu adım şart: bot, önce sen yazmadan sana mesaj atamaz.
4. Chat ID'ni öğren: tarayıcıda `https://api.telegram.org/bot<TOKEN>/getUpdates` aç →
   `"chat":{"id": 123456789 ...` içindeki sayı senin **chat ID**'n.
   (Boş gelirse bota bir mesaj daha yaz ve sayfayı yenile.)

## 2. GitHub deposu
1. github.com → **New repository** → ad: `telegram-hatirlatici`, **Private** → boş oluştur (README ekleme).
2. Bu klasörde (git hazır, ilk commit atılmış):
   ```powershell
   git remote add origin https://github.com/<kullanici-adin>/telegram-hatirlatici.git
   git push -u origin main
   ```
3. Depoda **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_BOT_TOKEN` = BotFather'ın verdiği token
   - `TELEGRAM_CHAT_ID` = 4. adımdaki sayı

## 3. Dene
Depoda **Actions → Sonuç hatırlatıcısı → Run workflow** → "Deneme mesajı gönder" kutusunu işaretle → Run.
Telefonuna "✅ Hatırlatıcı çalışıyor" mesajı gelmeli.

## Yeni program eklemek
`hatirlaticilar.txt` dosyasına satır ekle:
```
20.01.2027 | Erasmus+ değişim programı
```
Sonra GitHub'a gönder (ya da dosyayı doğrudan github.com üzerinde ✏️ ile düzenle):
```powershell
git commit -am "Hatırlatıcı eklendi"; git push
```
İstersen tarihi ve program adını bana söyle, satırı ben eklerim.

## Notlar
- GitHub zamanlanmış işleri bazen 5–30 dk geç çalıştırır; mesaj 09:00–09:30 arası gelir.
- Özel (private) depoda her ay 2.000 dk ücretsiz; bu iş günde ~15 sn kullanır.
- Satır hatalı yazılırsa bot sana bunu da Telegram'dan söyler.
