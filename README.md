# Müşteri Destek Chatbotu

Sipariş durumu, ürünler ve teslimat bilgileri için Türkçe müşteri destek prototipi. Kullanıcı yazıyla veya tarayıcının konuşma tanıma özelliğiyle soru sorar, yanıtı aynı sohbet oturumunda görür.

**Teknolojiler** · Flask · Dialogflow ES · Cloud Firestore · JavaScript · Web Speech API

<img src="docs/images/chatbot_frontend.png" alt="Sipariş takibi, genel yardım ve sipariş detayları seçenekleri olan sohbet arayüzü" width="560">

## Mimari

```mermaid
sequenceDiagram
    participant W as Tarayıcı
    participant F as Flask
    participant D as Dialogflow ES
    participant S as Firestore
    W->>F: Mesaj ve oturum kimliği
    F->>D: Kullanıcı amacını belirle
    opt Sipariş bilgisi gerektiğinde
        D->>F: Fulfillment webhook çağrısı
        F->>S: Sipariş kaydını getir
        S-->>F: Sipariş alanları
        F-->>D: Fulfillment yanıtı
    end
    D-->>F: Yanıt metni
    F-->>W: Sohbet mesajı
```

Dialogflow konuşmanın bağlamını taşır. Flask, hem tarayıcıya sunulan sohbet API’sini hem de Firestore sipariş sorgusunu yapan fulfillment webhook’unu çalıştırır.

## Sipariş sorgusu ne zaman çalışır?

Uygulamanın amacı, müşterinin bir sipariş kaydını sohbetten sorgulayabilmesidir. Tarayıcı, her mesaj gönderildiğinde metni ve oturum kimliğini Flask’a iletir. Genel yardım gibi mesajları Dialogflow karşılayabilir. Sipariş durumu, ürünler, teslimat adresi veya taşıyıcı bilgisi gerektiğinde Dialogflow, Flask webhook’unu çağırır ve Firestore kaydı o anda okunur.

### Arayüz ve yanıt

Yukarıdaki ekran görüntüsü uygulamanın açılış ekranını gösterir. Sohbetten bir sipariş sorgusu gönderildiğinde arayüz, Flask API’sinin döndürdüğü `fulfillmentText` alanını bot mesajı olarak gösterir. Sesli sorgu seçeneği konuşmayı metne dönüştürerek aynı akışı kullanır.

## API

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
