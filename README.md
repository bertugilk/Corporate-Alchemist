# Kurumsal Simyacı

Bu proje, Büyük Dil Modellerinin (LLM) sadece API olarak kullanılmasını değil, mutfağını öğrenmek amacıyla geliştirilmiş bir Kavram Kanıtı (Proof of Concept - PoC) çalışmasıdır.

Amaç; gündelik, argo veya bozuk Türkçe ile yazılmış metinleri (e-posta, Slack mesajı vb.), kurumsal ve profesyonel bir dile çeviren bir sistem geliştirmektir. Ancak projenin asıl odak noktası, sınırlı donanım kaynaklarıyla (Consumer Hardware) bir LLM'in nasıl eğitileceği, optimize edileceği ve son kullanıcıya sunulacağı sürecini belgelemektir.

⚠️ Not: Bu proje eğitim amaçlıdır ve küçük bir veri setiyle (Toy Dataset) eğitilmiştir. Modelin çıktıları demo niteliğindedir.

## İçerik
1. [Proje Özeti](#proje-özeti)
2. [Özellikler](#özellikler)
3. [Teknoloji Yığını](#teknoloji-yığını)
4. [Mimari](#mimari)
5. [Klasör Yapısı](#klasör-yapısı)
6. [Gereksinimler](#gereksinimler)
7. [Kurulum ve Çalıştırma](#kurulum-ve-çalıştırma)
8. [API Kullanımı](#api-kullanımı)
9. [Model ve Eğitim Notları](#model-ve-eğitim-notları)
10. [Referanslar](#referanslar)

## Proje Özeti
Bu proje, gayriresmî Türkçe metinleri kurumsal bir ifade biçimine çevirmek için geliştirilmiş uçtan uca bir uygulamadır.

## ⚙️ Teknik Mimari ve Süreç (Pipeline)
Bu proje, bir LLM'in yaşam döngüsündeki 5 ana aşamayı kapsar:

1- Veri Mühendisliği: Ham verinin instruction/input/output formatında hazırlanması.

2- Fine-Tuning (QLoRA): Google Colab (T4 GPU - 16GB VRAM) üzerinde Unsloth kütüphanesi ile Llama-3-8B modelinin eğitilmesi.

3- Quantization: Eğitilen modelin 16GB'lık boyutunun, son kullanıcı bilgisayarlarında çalışabilmesi için 4-bit (GGUF) formatına sıkıştırılması (5GB).

4- Inference Engine: Windows ortamında C++ derleme sorunlarını aşmak için llama-server.exe kullanılarak modelin servis edilmesi.

5- Full-Stack Uygulama: Flask (Backend) ve HTML/JS (Frontend) ile dosya yükleme (PDF/DOCX) özellikli bir arayüz geliştirilmesi.


İş akışında:
- `llama.cpp` tabanlı yerel model sunucusu (`llama-server.exe`) çıktı üretir.
- Flask uygulaması (`app.py`) API ve web arayüzü katmanını sağlar.
- Kullanıcı hem metin girerek hem de dosya yükleyerek çeviri alabilir.

## Özellikler
- Metin modu: Serbest metni anlık olarak kurumsal dile çevirir.
- Dosya modu: `.txt`, `.pdf`, `.docx` dosyalarını okuyup paragraf bazlı çeviri yapar.
- REST API: `/predict` ve `/upload` endpoint'leri ile dış sistem entegrasyonu sağlar.
- İndirme: Çeviri sonucunu `.txt` olarak dışa aktarır.

## Teknoloji Yığını
| Katman | Teknoloji | Amaç |
|---|---|---|
| Temel Model | Meta Llama 3 8B Instruct | Dil modeli tabanı |
| Fine-tuning | Unsloth + QLoRA (PEFT/LoRA) | Düşük VRAM ile eğitim |
| Inference | llama.cpp (GGUF) | Yerel CPU/GPU üzerinde çalışma |
| Backend | Flask | API ve sunucu katmanı |
| Frontend | HTML | Kullanıcı arayüzü |
| Veri | JSONL (`train.jsonl`) | Örnek girdi-çıktı çiftleri |

## Mimari
1. Veri hazırlama (`train.jsonl`)
2. Fine-tuning (`train.ipynb`, Colab T4 + QLoRA)
3. Model export ve quantization (GGUF, `q4_k_m`)
4. Model sunumu (`Llama_Server/llama-server.exe`, port `8080`)
5. Uygulama katmanı (`app.py`, port `5000`)

## Klasör Yapısı
```text
Fine_Tune_llama_use_lora_and_rag/
|-- app.py
|-- readme.md
|-- roadmap.txt
|-- train.ipynb
|-- train.jsonl
|-- templates/
|   `-- index.html
|-- Llama_Server/
|   |-- llama-server.exe
|   `-- kurumsal_simyaci_q4_k_m.gguf
`-- output/
    `-- kurumsal_simyaci_q4_k_m.gguf
```

## Gereksinimler
- Windows 10/11 (mevcut kurulum bu ortama göre yapılandırılmıştır)
- Python 3.10+
- `llama-server.exe` ve GGUF model dosyası
- Python paketleri:
  - `flask`
  - `requests`
  - `pypdf`
  - `python-docx`

## Kurulum ve Çalıştırma

### 1. Python bağımlılıklarını kur
```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install flask requests pypdf python-docx
```

### 2. Model sunucusunu başlat
```bash
cd Llama_Server
llama-server.exe -m kurumsal_simyaci_q4_k_m.gguf -c 2048 --port 8080
```

### 3. Flask uygulamasını başlat
Yeni bir terminalde proje köküne dönüp:
```bash
python app.py
```

### 4. Arayüze eriş
Tarayıcıda şu adrese git:
```text
http://127.0.0.1:5000
```

## API Kullanımı

### `POST /predict`
Tek bir metni çevirir.

Örnek istek:
```bash
curl -X POST "http://127.0.0.1:5000/predict" ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"Dosyayı atsana, acil.\"}"
```

Örnek cevap:
```json
{
  "kurumsal_cevirisi": "İlgili dosyaya acil olarak ihtiyaç duymaktayım, iletebilir misiniz?"
}
```

### `POST /upload`
Desteklenen dosya türleri: `.txt`, `.pdf`, `.docx`

Örnek istek:
```bash
curl -X POST "http://127.0.0.1:5000/upload" -F "file=@ornek.docx"
```

## Model ve Eğitim Notları
- Eğitim ortamı: Google Colab (T4 GPU)
- Yöntem: QLoRA (4-bit yükleme + LoRA adaptörleri)
- Çıkış modeli: `kurumsal_simyaci_q4_k_m.gguf`

## Referanslar
- Unsloth: https://github.com/unslothai/unsloth
- llama.cpp: https://github.com/ggerganov/llama.cpp
- Meta Llama: https://www.llama.com/
- LoRA makalesi: https://arxiv.org/abs/2106.09685
