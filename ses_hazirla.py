import os
import re
import json
import time
import math
import array
import shutil
import base64
import tempfile
import subprocess
import requests
import yt_dlp

# 46 Ezgi — Düzenlenmiş liste, özel YouTube bağlantıları ve en belirgin nakarat başlangıç saniyeleri
# Alanlar:
#   grup    : Filtre çipi ve sanatçı başlığı
#   sanatci : Parça kartında ve YouTube aramasında görünen sanatçı adı
#   baslik  : Parça başlığı
#   arama   : Apple / YouTube arama metni
#   yt_url  : (Opsiyonel) Doğrudan kullanılacak YouTube bağlantısı
#   yt_basla: (Opsiyonel) YouTube kesit başlangıç saniyesi
EZGILER = [
    # Ömer Karaoğlu (14)
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Şehit Tahtında",
        "arama": "Ömer Karaoğlu Şehit Tahtında",
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Adı İçin Yaşamak",
        "arama": "Ömer Karaoğlu Adı İçin Yaşamak",
        "yt_url": "https://www.youtube.com/watch?v=M3-j-qJEODA",
        "yt_basla": 58,  # 0:58 — Ömer Karaoğlu solo: "Yaşamak, adı için yaşamak..."
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Kuşlar",
        "arama": "Ömer Karaoğlu Kuşlar",
        "yt_url": "https://www.youtube.com/watch?v=oMTTUgMYq0k",
        "yt_basla": 95,  # 1:35 — "Güneşin doğduğu yerden... Kaf dağının arkasında... Kuşlar"
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "La İlahe İllallah",
        "arama": "Ömer Karaoğlu La İlahe İllallah",
        "yt_url": "https://www.youtube.com/watch?v=2UbiEn3pFVc",
        "yt_basla": 96,  # 1:36 — "Bir avuçtuk biz... Düşmez dilimizden... La İlahe İllallah"
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Mekke",
        "arama": "Ömer Karaoğlu Mekke",
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Çağlara",
        "arama": "Ömer Karaoğlu Çağlara",
        "yt_url": "https://www.youtube.com/watch?v=Yyc1pVBYt1g",
        "yt_basla": 105,  # 1:45 — Solo + "Bedendeki bu canı satıverdik Allah'a... Uzandı çağlara"
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Gül Bahçesinde İbrahim",
        "arama": "Ömer Karaoğlu Gül Bahçesinde İbrahim",
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Arzuhal",
        "arama": "Ömer Karaoğlu Arzuhal",
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Özlem (Hasret Kafesi)",
        "arama": "Ömer Karaoğlu Özlem Hasret Kafesi",
        "yt_url": "https://youtu.be/z5dE9TkjPpo",
        "yt_basla": 45,  # 0:45
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Doğ Ey Güneş",
        "arama": "Ömer Karaoğlu Doğ Ey Güneş",
        "yt_url": "https://youtu.be/jsX_mu8IOhY",
        "yt_basla": 30,  # 0:30 (İzler albümü)
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Toprak",
        "arama": "Ömer Karaoğlu Toprak",
        "yt_url": "https://youtu.be/BcM4qiNvuxc",
        "yt_basla": 74,  # 1:14
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Meryem Gibi",
        "arama": "Ömer Karaoğlu Meryem Gibi",
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Yol mu Dayanır",
        "arama": "Ömer Karaoğlu Yol mu Dayanır",
    },
    {
        "grup": "Ömer Karaoğlu",
        "sanatci": "Ömer Karaoğlu",
        "baslik": "Kurşun Gazeli",
        "arama": "Ömer Karaoğlu Kurşun Gazeli",
        "yt_url": "https://youtu.be/En-Iz8jCweY",
        "yt_basla": 75,  # 1:15
    },

    # Eşref Ziya (10)
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Kalksam ve Dirilsem",
        "arama": "Eşref Ziya Kalksam ve Dirilsem",
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Bir Güneş Doğuyor",
        "arama": "Eşref Ziya Bir Güneş Doğuyor",
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Söyle İstanbul",
        "arama": "Eşref Ziya Söyle İstanbul",
        "yt_url": "https://youtu.be/U1MUDLcMhJI",
        "yt_basla": 102,  # 1:42
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Ağlama Karanfil",
        "arama": "Eşref Ziya Ağlama Karanfil",
        "yt_url": "https://youtu.be/YtFz8o0opCo",
        "yt_basla": 38,  # 0:38
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Sensin Gülüm",
        "arama": "Eşref Ziya Sensin Gülüm",
        "yt_url": "https://youtu.be/Jxr4Pw_MjkI",
        "yt_basla": 64,  # 1:04
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Zaman",
        "arama": "Eşref Ziya Zaman",
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Bir Garip Sevda",
        "arama": "Eşref Ziya Bir Garip Sevda",
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Ne Hallerdeyim",
        "arama": "Eşref Ziya Ne Hallerdeyim",
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Sensiz",
        "arama": "Eşref Ziya Sensiz",
    },
    {
        "grup": "Eşref Ziya",
        "sanatci": "Eşref Ziya",
        "baslik": "Adını Anıyorum",
        "arama": "Eşref Ziya Adını Anıyorum",
    },

    # Mustafa Cihat (8) — Gülmeyenler Bahçesi 2., Seni Anlatamam 3. sırada
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Amenna",
        "arama": "Mustafa Cihat Amenna",
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Gülmeyenler Bahçesi",
        "arama": "Mustafa Cihat Gülmeyenler Bahçesi",
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Seni Anlatamam",
        "arama": "Mustafa Cihat Seni Anlatamam",
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Suskunluğun Bedeli",
        "arama": "Mustafa Cihat Suskunluğun Bedeli",
        "yt_url": "https://youtu.be/o0_BX-eBlTE",
        "yt_basla": 60,  # 1:00
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Dünya",
        "arama": "Mustafa Cihat Dünya",
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Affet Beni",
        "arama": "Mustafa Cihat Affet Beni",
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Can Dedim",
        "arama": "Mustafa Cihat Can Dedim",
    },
    {
        "grup": "Mustafa Cihat",
        "sanatci": "Mustafa Cihat",
        "baslik": "Hamza Yürekliler",
        "arama": "Mustafa Cihat Hamza Yürekliler",
    },

    # Mustafa Demirci & Mehmet Emin Ay (4) — Aynı başlık altında, ayrı kategorilere bölünmeden
    {
        "grup": "Mustafa Demirci & Mehmet Emin Ay",
        "sanatci": "Mustafa Demirci",
        "baslik": "Sultanım",
        "arama": "Mustafa Demirci Sultanım",
        "yt_url": "https://youtu.be/khVGRNjtEQE",
        "yt_basla": 66,  # 1:06
    },
    {
        "grup": "Mustafa Demirci & Mehmet Emin Ay",
        "sanatci": "Mustafa Demirci",
        "baslik": "Güllere Vurgunum",
        "arama": "Mustafa Demirci Güllere Vurgunum",
    },
    {
        "grup": "Mustafa Demirci & Mehmet Emin Ay",
        "sanatci": "Mustafa Demirci & Mehmet Emin Ay",
        "baslik": "Dem Bu Dem",
        "arama": "Mehmet Emin Ay Mustafa Demirci Dem Bu Dem",
        "yt_url": "https://youtu.be/damEewdfEGE",
        "yt_basla": 120,  # 2:00
    },
    {
        "grup": "Mustafa Demirci & Mehmet Emin Ay",
        "sanatci": "Mustafa Demirci & Mehmet Emin Ay",
        "baslik": "Allah Hu Allah",
        "arama": "Mehmet Emin Ay Mustafa Demirci Allah Hu Allah",
        "yt_url": "https://youtu.be/nf3_J18YXes",
        "yt_basla": 42,  # 0:42
    },

    # Grup Genç (2)
    {
        "grup": "Grup Genç",
        "sanatci": "Grup Genç",
        "baslik": "Toprağa Düşünce",
        "arama": "Grup Genç Toprağa Düşünce",
    },
    {
        "grup": "Grup Genç",
        "sanatci": "Grup Genç",
        "baslik": "Bilal",
        "arama": "Grup Genç Bilal",
        "yt_url": "https://youtu.be/BOIzsxD7NDE",
        "yt_basla": 108,  # 1:48
    },

    # Grup Yürüyüş (2)
    {
        "grup": "Grup Yürüyüş",
        "sanatci": "Grup Yürüyüş",
        "baslik": "Ey Şehit",
        "arama": "Grup Yürüyüş Ey Şehit",
    },
    {
        "grup": "Grup Yürüyüş",
        "sanatci": "Grup Yürüyüş",
        "baslik": "Kardan Aydınlık",
        "arama": "Grup Yürüyüş Kardan Aydınlık",
    },

    # Grup Yeniçağ (2)
    {
        "grup": "Grup Yeniçağ",
        "sanatci": "Grup Yeniçağ",
        "baslik": "Ya Hayy",
        "arama": "Grup Yeniçağ Ya Hayy",
    },
    {
        "grup": "Grup Yeniçağ",
        "sanatci": "Grup Yeniçağ",
        "baslik": "Şahit Olsun",
        "arama": "Grup Yeniçağ Şahit Olsun",
    },

    # Diğer Sanatçılar (4)
    {
        "grup": "Umut Mürare",
        "sanatci": "Umut Mürare",
        "baslik": "Güller Açmasa da",
        "arama": "Umut Mürare Güller Açmasa da",
    },
    {
        "grup": "Alper Kış",
        "sanatci": "Alper Kış",
        "baslik": "Onlar Öndeler",
        "arama": "Alper Kış Onlar Öndeler",
        "yt_url": "https://youtu.be/i_hyzr8AHT8",
        "yt_basla": 44,  # 0:44
    },
    {
        "grup": "Taner Yüncüoğlu",
        "sanatci": "Taner Yüncüoğlu",
        "baslik": "Hindikuştur Dağları (O Dağlarda)",
        "arama": "Taner Yüncüoğlu Hindikuştur Dağları",
        "yt_url": "https://youtu.be/pmVExiNlGjk",
        "yt_basla": 15,  # 0:15
    },
    {
        "grup": "Grup Selika",
        "sanatci": "Grup Selika",
        "baslik": "Zaferin Sıcak Muştusu",
        "arama": "Grup Selika Zaferin Sıcak Muştusu",
        "yt_url": "https://youtu.be/o7rAEPoYFAQ",
        "yt_basla": 0,  # 0:00 (başlangıçtan)
    },
]

SES_KLASORU = "sesler"
os.makedirs(SES_KLASORU, exist_ok=True)


def normalize_tr(metin: str) -> str:
    cevir = str.maketrans({
        "İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s",
        "Ğ": "g", "ğ": "g", "Ü": "u", "ü": "u", "Ö": "o", "ö": "o",
        "Ç": "c", "ç": "c", "â": "a", "î": "i", "û": "u",
    })
    metin = metin.translate(cevir).lower()
    metin = re.sub(r"\(.*?\)", " ", metin)
    metin = re.sub(r"[^a-z0-9\s]", " ", metin)
    return re.sub(r"\s+", " ", metin).strip()


def slugify(metin: str) -> str:
    return normalize_tr(metin).replace(" ", "_")[:45]


def ffmpeg_yolu_bul() -> str:
    sistem = shutil.which("ffmpeg")
    if sistem:
        return sistem
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise RuntimeError("ffmpeg bulunamadi. 'pip install imageio-ffmpeg' calistirin.")


def ses_dalga_profili_cikar(dosya_yolu: str, ffmpeg_exe: str, dilim_sayisi: int = 90):
    """Gerçek ses dosyasından 0-99 arası normalize edilmiş enerji/dalga profili çıkarır.
    Böylece tarayıcı file:// veya iOS kısıtlaması altında bile sesle %100 uyumlu dalga oynatılır."""
    try:
        cmd = [
            ffmpeg_exe, "-i", dosya_yolu,
            "-ac", "1", "-ar", "4000", "-f", "s16le", "-"
        ]
        res = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        pcm = array.array("h")
        pcm.frombytes(res.stdout)
        n = len(pcm)
        if n < dilim_sayisi:
            return [35] * dilim_sayisi
        adim = n / dilim_sayisi
        rms_list = []
        for i in range(dilim_sayisi):
            b = int(i * adim)
            e = min(n, int((i + 1) * adim))
            if e <= b:
                rms_list.append(0.0)
                continue
            kare_toplam = 0.0
            for s in pcm[b:e]:
                kare_toplam += s * s
            rms_list.append(math.sqrt(kare_toplam / (e - b)))
        en_yuksek = max(rms_list) or 1.0
        return [min(99, max(8, int((v / en_yuksek) * 95))) for v in rms_list]
    except Exception:
        return [40] * dilim_sayisi


def apple_ara_ve_indir(sanatci: str, baslik: str, arama: str, hedef_yol: str):
    url = "https://itunes.apple.com/search"
    params = {"term": arama, "country": "TR", "media": "music", "entity": "song", "limit": 12}
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    sonuclar = r.json().get("results", [])

    hedef_sanatci = set(w for w in normalize_tr(sanatci).split() if len(w) >= 2 and w != "grup")
    hedef_baslik = set(w for w in normalize_tr(baslik).split() if len(w) >= 2)
    yasakli = {"enstrumantal", "instrumental", "karaoke", "playback", "altyapi"}

    en_iyi = None
    en_iyi_puan = 0

    for item in sonuclar:
        preview = item.get("previewUrl")
        if not preview:
            continue

        item_sanatci = normalize_tr(item.get("artistName", ""))
        item_baslik = normalize_tr(item.get("trackName", ""))

        if any(y in item_baslik for y in yasakli):
            continue

        sanatci_eslesme = sum(1 for w in hedef_sanatci if w in item_sanatci)
        baslik_eslesme = sum(1 for w in hedef_baslik if w in item_baslik)

        if sanatci_eslesme == 0 or baslik_eslesme == 0:
            continue

        puan = (sanatci_eslesme / max(len(hedef_sanatci), 1)) * 50 + \
               (baslik_eslesme / max(len(hedef_baslik), 1)) * 50

        if puan > en_iyi_puan:
            en_iyi_puan = puan
            en_iyi = item

    if en_iyi and en_iyi_puan >= 70:
        ses_r = requests.get(en_iyi["previewUrl"], timeout=20)
        ses_r.raise_for_status()
        with open(hedef_yol, "wb") as f:
            f.write(ses_r.content)
        detay = f"Apple ({en_iyi.get('artistName')} - {en_iyi.get('trackName')})"
        return True, detay

    return False, None


def youtube_url_kes(yt_url: str, baslangic: int, hedef_mp3: str, ffmpeg_exe: str):
    """Belirtilen YouTube bağlantısından yüksek kaliteli (192kbps) 30 saniyelik kesit alır."""
    deneme_profilleri = [
        {"format": "bestaudio[ext=m4a]/bestaudio/best"},
        {"format": "bestaudio/best", "extractor_args": {"youtube": {"player_client": ["android_vr", "android", "web"]}}},
        {"format": "18/best", "extractor_args": {"youtube": {"player_client": ["tv", "ios", "web"]}}},
    ]
    son_hata = None
    info = None

    with tempfile.TemporaryDirectory() as tmpdir:
        ham_dosya = None
        for idx_p, profil in enumerate(deneme_profilleri):
            for f in os.listdir(tmpdir):
                try:
                    os.remove(os.path.join(tmpdir, f))
                except OSError:
                    pass
            tmp_sablon = os.path.join(tmpdir, f"indirilen_{idx_p}.%(ext)s")
            indir_opts = {
                "quiet": True,
                "no_warnings": True,
                "outtmpl": tmp_sablon,
                **profil,
            }
            try:
                with yt_dlp.YoutubeDL(indir_opts) as ydl:
                    info = ydl.extract_info(yt_url, download=True)
                indirilenler = [f for f in os.listdir(tmpdir) if not f.endswith(".part")]
                if indirilenler:
                    ham_dosya = os.path.join(tmpdir, indirilenler[0])
                    break
            except Exception as e:
                son_hata = e
                time.sleep(1.0)

        if not ham_dosya:
            return False, f"YouTube ses indirilemedi ({son_hata})"

        fade_in = "0.25" if baslangic == 0 else "0.5"
        cmd = [
            ffmpeg_exe, "-y",
            "-ss", str(baslangic),
            "-i", ham_dosya,
            "-t", "30",
            "-vn",
            "-ar", "44100",
            "-ac", "2",
            "-b:a", "192k",
            "-af", f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:st=0:d={fade_in},afade=t=out:st=28:d=2",
            hedef_mp3,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    baslik = (info or {}).get("title", yt_url)
    dk, sn = divmod(baslangic, 60)
    return True, f"YouTube [{dk}:{sn:02d}] - {baslik}"


def youtube_nakarat_kes(arama: str, hedef_mp3: str, ffmpeg_exe: str):
    arama_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "default_search": "ytsearch3",
    }
    with yt_dlp.YoutubeDL(arama_opts) as ydl:
        info = ydl.extract_info(f"{arama} ezgi", download=False)
        entries = info.get("entries", []) if info else []

    if not entries:
        return False, "YouTube sonucu bulunamadı"

    secilen = None
    for e in entries:
        if not e:
            continue
        sure = e.get("duration") or 0
        ad = normalize_tr(e.get("title", ""))
        if 90 <= sure <= 600 and "enstrumantal" not in ad and "karaoke" not in ad:
            secilen = e
            break
    if not secilen:
        secilen = entries[0]

    sure = int(secilen.get("duration") or 180)
    heatmap = secilen.get("heatmap") or []

    baslangic = max(15, int(sure * 0.35))
    yontem = "%35 kuralı"
    if heatmap:
        uygun_noktalar = [
            h for h in heatmap
            if 15 <= h.get("start_time", 0) <= max(20, sure - 35)
        ]
        if uygun_noktalar:
            zirve = max(uygun_noktalar, key=lambda x: x.get("value", 0))
            baslangic = int(zirve["start_time"])
            yontem = f"Heatmap ({baslangic}. sn)"

    ok, detay = youtube_url_kes(secilen["webpage_url"], baslangic, hedef_mp3, ffmpeg_exe)
    if ok:
        return True, f"YouTube [{yontem}] - {secilen.get('title')}"
    return False, detay


def eski_mevcut_dosya_bul(sanatci: str, baslik: str, uzanti: str):
    """Önceki indirmede numarası farklılaşmış mevcut dosyaları (örn. sıralama değişince) yeniden kullanır."""
    hedef_ek = f"_{slugify(sanatci)}_{slugify(baslik)}.{uzanti}"
    for fname in os.listdir(SES_KLASORU):
        if fname.endswith(hedef_ek):
            return os.path.join(SES_KLASORU, fname)
    return None


def main():
    ffmpeg_exe = ffmpeg_yolu_bul()
    veri_listesi = []
    rapor_satirlari = []
    gecerli_dosyalar = set()

    print(f"Toplam {len(EZGILER)} ezgi işleniyor...\n")

    for idx, ezgi in enumerate(EZGILER, start=1):
        grup = ezgi["grup"]
        sanatci = ezgi["sanatci"]
        baslik = ezgi["baslik"]
        arama = ezgi["arama"]
        yt_url = ezgi.get("yt_url")
        yt_basla = ezgi.get("yt_basla")

        dosya_koku = f"{idx:02d}_{slugify(sanatci)}_{slugify(baslik)}"
        m4a_yol = os.path.join(SES_KLASORU, f"{dosya_koku}.m4a")
        mp3_yol = os.path.join(SES_KLASORU, f"{dosya_koku}.mp3")

        basarili = False
        dosya_rel = ""
        dosya_tam = ""
        kaynak_adi = ""
        detay = ""

        # Özel YouTube bağlantısı verilmişse: zaten kesilmişse yeniden kullan, yoksa yüksek kalitede kes
        if yt_url is not None:
            if os.path.exists(mp3_yol) and os.path.getsize(mp3_yol) > 100_000:
                dk, sn = divmod(int(yt_basla or 0), 60)
                basarili = True
                dosya_rel = f"{SES_KLASORU}/{dosya_koku}.mp3"
                dosya_tam = mp3_yol
                kaynak_adi = "YouTube"
                detay = f"Mevcut YouTube [{dk}:{sn:02d}] (192kbps)"
            else:
                try:
                    ok, d = youtube_url_kes(yt_url, int(yt_basla or 0), mp3_yol, ffmpeg_exe)
                    if ok:
                        basarili = True
                        dosya_rel = f"{SES_KLASORU}/{dosya_koku}.mp3"
                        dosya_tam = mp3_yol
                        kaynak_adi = "YouTube"
                        detay = d
                    else:
                        detay = d
                except Exception as e:
                    detay = f"YouTube hatası: {e}"
        else:
            # Daha önce indirilmiş (sıra numarası değişmiş olsa bile) geçerli Apple/YT dosyası var mı?
            mevcut_m4a = m4a_yol if os.path.exists(m4a_yol) else eski_mevcut_dosya_bul(sanatci, baslik, "m4a")
            mevcut_mp3 = mp3_yol if os.path.exists(mp3_yol) else eski_mevcut_dosya_bul(sanatci, baslik, "mp3")

            if mevcut_m4a:
                if os.path.abspath(mevcut_m4a) != os.path.abspath(m4a_yol):
                    shutil.copy2(mevcut_m4a, m4a_yol)
                basarili = True
                dosya_rel = f"{SES_KLASORU}/{dosya_koku}.m4a"
                dosya_tam = m4a_yol
                kaynak_adi = "Apple"
                detay = "Mevcut Apple (256kbps)"
            elif mevcut_mp3:
                if os.path.abspath(mevcut_mp3) != os.path.abspath(mp3_yol):
                    shutil.copy2(mevcut_mp3, mp3_yol)
                basarili = True
                dosya_rel = f"{SES_KLASORU}/{dosya_koku}.mp3"
                dosya_tam = mp3_yol
                kaynak_adi = "YouTube"
                detay = "Mevcut YouTube"
            else:
                # 1. Aşama: Apple Önizleme
                try:
                    ok, d = apple_ara_ve_indir(sanatci, baslik, arama, m4a_yol)
                    if ok:
                        basarili = True
                        dosya_rel = f"{SES_KLASORU}/{dosya_koku}.m4a"
                        dosya_tam = m4a_yol
                        kaynak_adi = "Apple"
                        detay = d
                    time.sleep(1.0)
                except Exception as e:
                    detay = f"Apple hatası: {e}"

                # 2. Aşama: Apple'da yoksa YouTube'dan otomatik 30 sn nakarat kes
                if not basarili:
                    try:
                        ok, d = youtube_nakarat_kes(arama, mp3_yol, ffmpeg_exe)
                        if ok:
                            basarili = True
                            dosya_rel = f"{SES_KLASORU}/{dosya_koku}.mp3"
                            dosya_tam = mp3_yol
                            kaynak_adi = "YouTube"
                            detay = d
                        else:
                            detay = d
                    except Exception as e:
                        detay = f"YouTube hatası: {e}"

        dalga = []
        if basarili and dosya_tam and os.path.exists(dosya_tam):
            gecerli_dosyalar.add(os.path.basename(dosya_tam))
            dalga = ses_dalga_profili_cikar(dosya_tam, ffmpeg_exe, dilim_sayisi=90)

        durum = f"[{kaynak_adi.upper()}]" if basarili else "[HATA]"
        print(f"[{idx:02d}/{len(EZGILER)}] {durum} {sanatci} - {baslik} -> {detay}")
        rapor_satirlari.append(f"{idx:02d}. {durum} {sanatci} - {baslik} | {detay}")

        veri_listesi.append({
            "id": idx,
            "grup": grup,
            "sanatci": sanatci,
            "baslik": baslik,
            "dosya": dosya_rel,
            "kaynak": kaynak_adi if basarili else "Eksik",
            "dalga": dalga,
        })

    # Eski / kullanılmayan ses dosyalarını temizle
    for fname in os.listdir(SES_KLASORU):
        if fname not in gecerli_dosyalar:
            try:
                os.remove(os.path.join(SES_KLASORU, fname))
            except OSError:
                pass

    # Eğer logo.png klasörde varsa file:// uyumlu canvas çizimi için base64 göm
    logo_data_url = ""
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as lf:
            logo_data_url = "data:image/png;base64," + base64.b64encode(lf.read()).decode("ascii")

    with open("ezgiler_veri.js", "w", encoding="utf-8") as f:
        f.write("window.EZGILER_DATA = ")
        json.dump(veri_listesi, f, ensure_ascii=False, indent=2)
        f.write(";\n")
        if logo_data_url:
            f.write(f"window.LOGO_DATA_URL = {json.dumps(logo_data_url)};\n")

    with open("kontrol_raporu.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(rapor_satirlari))

    apple_say = sum(1 for x in veri_listesi if x["kaynak"] == "Apple")
    yt_say = sum(1 for x in veri_listesi if x["kaynak"] == "YouTube")
    eksik_say = sum(1 for x in veri_listesi if x["kaynak"] == "Eksik")

    print("\n--- TAMAMLANDI ---")
    print(f"Toplam: {len(veri_listesi)} | Apple: {apple_say} | YouTube Kesit: {yt_say} | Eksik: {eksik_say}")
    print("Detaylar 'kontrol_raporu.txt' dosyasına yazıldı.")
    print("Şimdi 'index.html' dosyasını tarayıcıda açabilirsiniz.")


if __name__ == "__main__":
    main()
