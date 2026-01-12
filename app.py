import os
import uuid
from flask import Flask, request, send_file
from moviepy.editor import *
from gtts import gTTS

app = Flask(__name__)

# --- AYARLAR ---
# Dikey Video (9:16)
W, H = 1080, 1920 
BG_COLOR = (20, 20, 40) # Koyu Lacivert

@app.route('/')
def home():
    return "Video Bot Hazir!"

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        soru = data.get('soru', 'Soru Yok')
        siklar = data.get('siklar', ['A', 'B', 'C']) # Liste olarak gelir
        cevap = data.get('cevap', 'B') # Dogru cevap metni
        
        unique_id = str(uuid.uuid4())
        audio_name = f"ses_{unique_id}.mp3"
        video_name = f"video_{unique_id}.mp4"

        # 1. SESLENDIRME (Soru + Siklar)
        metin = f"{soru}... Seçenekler... {', '.join(siklar)}... Düşünelim..."
        tts = gTTS(text=metin, lang='tr')
        tts.save(audio_name)
        audio = AudioFileClip(audio_name)

        # 2. ARKA PLAN
        # Ses suresi + 3 saniye cevap gosterme suresi
        duration = audio.duration + 3
        bg = ColorClip(size=(W, H), color=BG_COLOR, duration=duration)

        # 3. YAZILAR (Basit tasarim)
        # Soru Metni (Ustte)
        txt_soru = TextClip(soru, font='Liberation-Sans-Bold', fontsize=60, color='white', 
                           method='caption', size=(900, None), align='center')
        txt_soru = txt_soru.set_position(('center', 300)).set_duration(duration)

        # Siklar (Ortada)
        sik_klipleri = []
        y_pos = 800
        for sik in siklar:
            txt = TextClip(sik, font='Liberation-Sans', fontsize=50, color='white',
                          method='caption', size=(800, None), align='West')
            txt = txt.set_position(('center', y_pos)).set_duration(duration)
            sik_klipleri.append(txt)
            y_pos += 150

        # Cevap (En sonda yesil olarak cikar)
        txt_cevap = TextClip(f"Doğru Cevap: {cevap}", font='Liberation-Sans-Bold', fontsize=70, color='green',
                            method='caption', size=(900, None), align='center')
        txt_cevap = txt_cevap.set_position(('center', 1500)).set_start(audio.duration).set_duration(3)

        # 4. BIRLESTIR
        final = CompositeVideoClip([bg, txt_soru, txt_cevap] + sik_klipleri)
        final = final.set_audio(audio)
        
        # Render (Hizli olmasi icin 'ultrafast' ayari)
        final.write_videofile(video_name, fps=15, codec="libx264", preset="ultrafast", audio_codec="aac")

        # Dosyayi gonder ve temizle
        return_data = send_file(video_name, as_attachment=True)
        
        # Not: Dosya silme islemini burada yaparsak return etmeden siler hata verir.
        # Render her yeniden basladiginda dosyalari temizler, o yuzden dert etme.
        
        return return_data

    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)