import yt_dlp
import os
from pathlib import Path

# --- SABİT AYARLAR ---
# Dosyalar Bilgisayarım > İndirilenler > Müziklerim klasörüne gidecek
ANA_KLASOR = Path.home() / "Downloads" / "Müziklerim"
# Hangi dosyaların indiğini hatırlayan hafıza dosyası
ARSIV_DOSYASI = ANA_KLASOR / "indirme_gecmisi.txt"

def analiz_et(linkler, format_tipi):
    """
    İndirmeye başlamadan önce kaç dosya olduğunu ve tahmini boyutu hesaplar.
    """
    print("\n⏳ LİNKLER ANALİZ EDİLİYOR... (Lütfen bekleyin)")
    
    toplam_sayi = 0
    
    ydl_opts = {
        'extract_flat': True, # Videoları indirme, sadece bilgi çek
        'quiet': True,
        'ignoreerrors': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            for url in linkler:
                if not url.strip(): continue
                bilgi = ydl.extract_info(url.strip(), download=False)
                
                if 'entries' in bilgi: # Bu bir playlist
                    toplam_sayi += len(list(bilgi['entries']))
                else: # Bu tek bir video
                    toplam_sayi += 1
        
        # Ortalama Boyut Hesabı (Tahmini)
        # Müzik: ortalama 5 MB, Video: ortalama 40 MB
        mb_katsayi = 5 if format_tipi == '1' else 40
        tahmini_boyut = toplam_sayi * mb_katsayi
        
        print("\n📊 ÖN ANALİZ RAPORU")
        print(f"   • Toplam İçerik Sayısı : {toplam_sayi} adet")
        print(f"   • Tahmini Toplam Boyut : {tahmini_boyut} MB (Yaklaşık)")
        print(f"   • Kayıt Yeri           : {ANA_KLASOR}")
        
        onay = input("\n👉 İndirmeyi başlatayım mı? (e=Evet / h=Hayır): ").lower()
        return onay == 'e'

    except Exception as e:
        print(f"Analiz sırasında ufak bir hata oldu ama devam edilebilir: {e}")
        return True

def indirme_motoru(url_listesi, format_tipi, arsiv_kullan, arama_modu=False):
    """
    Asıl indirme işlemini yapan motor.
    """
    # 1. Klasör Şablonu (Otomatik Düzen)
    if arama_modu:
        # Arama modunda "Karışık Liste" klasörüne atalım
        cikti_sablonu = str(ANA_KLASOR / "Spotify_Ve_Aramalar" / "%(title)s.%(ext)s")
    else:
        # YouTube modunda Playlist adına göre klasör aç
        cikti_sablonu = str(ANA_KLASOR / "%(playlist_title|uploader)s" / "%(title)s.%(ext)s")

    # 2. İndirme Ayarları
    ayarlar = {
        'outtmpl': cikti_sablonu,
        'download_archive': str(ARSIV_DOSYASI) if arsiv_kullan else None,
        'noplaylist': False,       # Playlistleri her zaman kabul et
        'restrictfilenames': True, # Dosya adındaki garip karakterleri düzelt
        'ignoreerrors': True,      # Hatalı video varsa durma, geç
        'nocheckcertificate': True,
        'quiet': False
    }

    # 3. Format Seçimi
    if format_tipi == '1': # Müzik
        ayarlar['format'] = 'bestaudio[ext=m4a]/best'
    else: # Video
        ayarlar['format'] = 'best[ext=mp4]/best'

    # 4. Arama Modu Ayarı (Eğer Spotify/İsim listesiyse)
    if arama_modu:
        ayarlar['default_search'] = 'ytsearch1' # İlk sonucu bul ve indir
        ayarlar['noplaylist'] = True # Aramalarda playlist indirme

    print("\n🚀 İndirme Başlıyor...")

    with yt_dlp.YoutubeDL(ayarlar) as ydl:
        for link in url_listesi:
            if not link.strip(): continue
            try:
                print(f"\nİşleniyor: {link}")
                ydl.download([link.strip()])
            except Exception as e:
                print(f"Hata: {link} indirilemedi. Sebep: {e}")

def main():
    if not os.path.exists(ANA_KLASOR):
        os.makedirs(ANA_KLASOR)

    print("==================================================")
    print("      ULTIMATE MEDYA İNDİRİCİ (SÜRÜM V8)          ")
    print("==================================================")
    print(f"📂 Hedef Klasör: {ANA_KLASOR}")
    print("--------------------------------------------------")
    print("1. 🔴 YouTube Linki İle İndir (Çoklu Link Destekler)")
    print("2. 🟢 İsim Listesinden Bul & İndir (Spotify Tarzı)")
    
    mod = input("Mod Seçimi (1 veya 2): ")

    print("\nFormat Ne Olsun?")
    print("1. 🎵 Sadece Ses (Müzik - M4A)")
    print("2. 🎬 Video (Görüntü - MP4)")
    format_tipi = input("Seçim: ")

    # Arşiv Sorusu
    print("\n--------------------------------------------------")
    print("Daha önce indirdiğin dosyalar varsa ne yapayım?")
    print("   [e] = Evet, onları ATLA (Hızlı geçer)")
    print("   [h] = Hayır, tekrar indir")
    arsiv_cevap = input("Seçim (e/h): ").lower()
    arsiv_kullan = (arsiv_cevap == 'e')

    # --- MOD 1: YOUTUBE LİNKLERİ ---
    if mod == '1':
        print("\n📝 Linkleri yapıştır (Birden fazlaysa aralarına VİRGÜL koy)")
        print("Örnek: link1, link2, link3")
        ham_veri = input("Linkler: ")
        linkler = ham_veri.split(',')
        
        # Önce Analiz Yap
        if analiz_et(linkler, format_tipi):
            indirme_motoru(linkler, format_tipi, arsiv_kullan, arama_modu=False)
        else:
            print("İşlem iptal edildi.")

    # --- MOD 2: İSİMDEN ARAMA ---
    elif mod == '2':
        print("\nŞarkı isimlerini nasıl vereceksin?")
        print("   [e] = Elle tek tek yazacağım")
        print("   [d] = Bir metin dosyasından (txt) oku")
        giris_tipi = input("Seçim (e/d): ").lower()
        
        aranacaklar = []
        if giris_tipi == 'e':
            print("Şarkı isimlerini gir (Bitince 'bitti' yaz):")
            while True:
                isim = input("> ")
                if isim.lower() == 'bitti': break
                aranacaklar.append(isim)
        else:
            dosya_yolu = input("Txt dosyasını sürükle bırak: ").replace('"', '')
            try:
                with open(dosya_yolu, 'r', encoding='utf-8') as f:
                    aranacaklar = [s.strip() for s in f.readlines() if s.strip()]
            except:
                print("Dosya okunamadı!")
                return

        print(f"\nToplam {len(aranacaklar)} şarkı aranacak.")
        # Aramada analiz yapılmaz, direkt indirilir
        indirme_motoru(aranacaklar, format_tipi, arsiv_kullan, arama_modu=True)

    print("\n✅ TÜM İŞLEMLER TAMAMLANDI.")
    input("Çıkış için Enter...")

if __name__ == "__main__":
    main()