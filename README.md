# Müşteri Destek Chatbotu

| Başlık | Açıklama |
| --- | --- |
| **Projenin amacı** | Sipariş takibi ve teslimat sorularını Türkçe, tek bir sohbet arayüzünde yanıtlamak. |
| **Ne yapar?** | Yazılı ve sesli sorguları alır. Sipariş durumu, ürünler, adres ve taşıyıcı bilgilerini getirir. |
| **Kullanılan teknolojiler** | Python, Flask, Dialogflow ES, Cloud Firestore, HTML, CSS, JavaScript, Web Speech API |

<img src="docs/images/chatbot_frontend.png" alt="Sipariş takibi, genel yardım ve sipariş detayları seçenekleri olan sohbet arayüzü" width="560">

## Mimari

Tarayıcı → Flask sohbet API’si → Dialogflow oturumu. Sipariş sorgularında Dialogflow, Flask webhook’unu çağırır. Webhook, Firestore’dan ilgili siparişi okuyup yanıtı sohbete döndürür.

## Arayüz ve yanıt

Yukarıdaki ekran görüntüsü uygulamanın açılış ekranını gösterir. Sohbetten bir sipariş sorgusu gönderildiğinde arayüz, Flask API’sinin döndürdüğü `fulfillmentText` alanını bot mesajı olarak gösterir. Sesli sorgu seçeneği konuşmayı metne dönüştürerek aynı akışı kullanır.

## Nasıl çalışıyor?

1. [Web arayüzü](index.html) yazılı mesajı veya tarayıcının konuşma tanıma özelliğinden gelen metni oturum kimliğiyle birlikte Flask’a gönderir.
2. Flask, mesajı Dialogflow oturumuna iletir. Dialogflow kullanıcının amacını belirler ve yapılandırılan sipariş sorgularında fulfillment webhook’unu çağırır.
3. Webhook, sipariş numarasıyla Firestore’daki `orders` koleksiyonunu sorgular. Yanıtı ilgili sipariş alanından oluşturur ve aynı sohbet oturumuna geri döndürür.

| Uç nokta | İşlev |
| --- | --- |
| `GET /` | Flask sunucusunun çalıştığını gösterir. |
| `POST /chat` | `message` ve isteğe bağlı `session_id` alır, Dialogflow yanıtını döndürür. |
| `POST /webhook` | Dialogflow fulfillment isteğini işleyerek `fulfillmentText` döndürür. |

## Klasör yapısı

`app.py` Flask API’sini, `index.html` tarayıcı arayüzünü, `populate_firestore.py` geliştirme verisi betiğini içerir. Arayüz görselleri ve akış diyagramı `docs/images/` dizinindedir.

## Yerel çalıştırma

1. Dialogflow ES ajanını Türkçe olarak yapılandırın. Sipariş takibi ve detay intent’leri için `order_id` parametresini ve Flask webhook’unu bağlayın. Kodun beklediği intent adları [app.py](app.py) içinde yer alır.
2. Firestore projesi oluşturun. Kendi geliştirme hizmet hesabı dosyanızı uygulamanın beklediği `serviceAccountKey.json` yoluna yerelde koyun ve [app.py](app.py) dosyasındaki Dialogflow proje kimliğini kendi projenize ayarlayın. Kimlik bilgilerini Git dışında tutun.
3. Arka ucu başlatın ve [index.html](index.html) dosyasını tarayıcıda açın. Arayüz varsayılan olarak `http://localhost:5000` adresine bağlanır.

```bash
python -m pip install -r requirements.txt
python -m flask --app app run
```

[populate_firestore.py](populate_firestore.py) geliştirme için Firestore’a deneme siparişleri ekler. Dialogflow’un sipariş sorgularını işleyebilmesi için webhook adresinin Dialogflow tarafından erişilebilir olması gerekir. Prototip deneme siparişleriyle çalışmak üzere hazırlanmıştır. Gerçek siparişlere açılmadan önce müşteri kimliğinin ve sipariş sahipliğinin doğrulanması gerekir.
