import os
import uuid # Benzersiz session ID'leri için
from flask import Flask, request, jsonify
import firebase_admin
from flask_cors import CORS
from firebase_admin import credentials, firestore
# from pyngrok import conf, ngrok # ngrok'u Python üzerinden yönetmek için (opsiyonel)

# Dialogflow için gerekli importlar
from google.cloud import dialogflow

# Firebase Admin SDK'nın başlatılması
SERVICE_ACCOUNT_KEY_PATH = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")

try:
    cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Firebase Admin SDK başarıyla başlatıldı.")
    # GOOGLE_APPLICATION_CREDENTIALS ortam değişkenini ayarla (Dialogflow client için)
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = SERVICE_ACCOUNT_KEY_PATH
except Exception as e:
    print(f"Firebase Admin SDK başlatılırken hata oluştu: {e}")
    db = None

app = Flask(__name__)
CORS(app)
# Dialogflow ayarları
DIALOGFLOW_PROJECT_ID = "chatbot-demo-460412" # Dialogflow Agent Project ID'niz
DIALOGFLOW_LANGUAGE_CODE = "tr" # Dialogflow Agent diliniz

@app.route('/')
def home():
    return "Chatbot backend çalışıyor!"

def detect_intent_texts(project_id, session_id, text, language_code):
    """Dialogflow API'sine metin göndererek intent'i tespit eder ve yanıtı alır."""
    session_client = dialogflow.SessionsClient()
    session = session_client.session_path(project_id, session_id)
    # print(f"Session path: {session}") # Debug için

    text_input = dialogflow.TextInput(text=text, language_code=language_code)
    query_input = dialogflow.QueryInput(text=text_input)

    try:
        response = session_client.detect_intent(
            request={"session": session, "query_input": query_input}
        )
    except Exception as e:
        print(f"Dialogflow detect_intent hatası: {e}")
        return {"fulfillmentText": "Dialogflow ile iletişim kurarken bir sorun oluştu."}

    # print("Dialogflow'dan gelen tam yanıt:", response) # Debug için

    # Yanıtı alalım
    # fulfillment_text doğrudan webhook'tan gelen yanıtı içerir.
    # Eğer webhook'tan yanıt gelmezse, Dialogflow'un kendi yanıtını (response.query_result.fulfillment_text) kullanır.
    return {"fulfillmentText": response.query_result.fulfillment_text}

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    """Frontend'den gelen mesajı alır, Dialogflow'a gönderir ve yanıtı döndürür."""
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    data = request.get_json()
    user_message = data.get('message')
    session_id = data.get('session_id') # Frontend'den gelen session_id

    if not user_message:
        return jsonify({"error": "Mesaj boş olamaz"}), 400
    
    if not session_id: # Eğer frontend session_id göndermezse, burada oluşturabiliriz.
        session_id = str(uuid.uuid4())
        print(f"Frontend session_id göndermedi, yeni oluşturuldu: {session_id}")

    print(f"Kullanıcı ({session_id}): {user_message}")

    # Dialogflow'a mesajı gönder ve yanıtı al
    # Dikkat: detect_intent_texts fonksiyonu DIALOGFLOW_PROJECT_ID ve DIALOGFLOW_LANGUAGE_CODE'u global olarak kullanıyor.
    # Eğer bu değişkenler fonksiyon içinde tanımlanmadıysa, globalden alacaktır.
    # Daha iyi bir pratik, bu değerleri fonksiyona parametre olarak geçmektir.
    # Ancak mevcut DIALOGFLOW_PROJECT_ID ve DIALOGFLOW_LANGUAGE_CODE global tanımları iş görecektir.
    
    bot_response = detect_intent_texts(DIALOGFLOW_PROJECT_ID, session_id, user_message, DIALOGFLOW_LANGUAGE_CODE)
    
    print(f"Bot: {bot_response.get('fulfillmentText')}")
    
    return jsonify(bot_response)

# backend/app.py
# ... (önceki importlarınız ve Firebase başlatma kodunuz aynı kalacak)
# ... (DIALOGFLOW_PROJECT_ID ve DIALOGFLOW_LANGUAGE_CODE tanımlarınız aynı kalacak)
# ... (home, detect_intent_texts, chat_endpoint fonksiyonlarınız aynı kalacak)

@app.route('/webhook', methods=['POST'])
def webhook():
    if db is None:
        return jsonify({"fulfillmentText": "Veritabanı bağlantısında bir sorun var. Lütfen daha sonra tekrar deneyin."})

    req = request.get_json(silent=True, force=True)
    # print("Dialogflow'dan gelen /webhook isteği:", req) # Gelen isteği loglamak için

    try:
        intent_name = req.get('queryResult').get('intent').get('displayName')
        parameters = req.get('queryResult').get('parameters')
        
        order_id = parameters.get('order_id') # Bu, tüm intent'lerimiz için ortak olacak şekilde ayarlandı.

        # Eğer order_id parametresi boşsa (bu normalde Dialogflow'un slot filling'i veya context'ten değer alamaması durumunda olabilir)
        # Dialogflow'un kendi fulfillmentText'ini döndürelim (örn: order_id için prompt)
        if not order_id:
            default_response = req.get('queryResult').get('fulfillmentText')
            if default_response:
                return jsonify({"fulfillmentText": default_response})
            # Fallback, eğer Dialogflow'dan da bir metin gelmezse
            return jsonify({"fulfillmentText": "Sipariş numarasını alamadım. Lütfen Dialogflow ayarlarınızı ve intent yapılandırmanızı kontrol edin."})

        order_ref = db.collection('orders').document(order_id)
        order_doc = order_ref.get()

        if not order_doc.exists:
            # Kullanıcıya sipariş numarasını kontrol etmesini söyleyen bir mesaj ve context'i temizleme seçeneği eklenebilir.
            # Şimdilik sadece sipariş bulunamadı mesajı veriyoruz.
            # İsteğe bağlı olarak, burada outputContexts göndererek order_active_context'i sıfırlayabilirsiniz:
            # return jsonify({
            #     "fulfillmentText": f"{order_id} numaralı sipariş bulunamadı. Lütfen sipariş numaranızı kontrol edin.",
            #     "outputContexts": [{
            #         "name": f"projects/{DIALOGFLOW_PROJECT_ID}/agent/sessions/{req.get('session').split('/')[-1]}/contexts/order_active_context",
            #         "lifespanCount": 0
            #     }]
            # })
            return jsonify({"fulfillmentText": f"{order_id} numaralı sipariş bulunamadı. Lütfen sipariş numaranızı kontrol edin."})
        
        order_data = order_doc.to_dict()
        customer_name = order_data.get('customer_name', 'Değerli Müşterimiz')
        status = order_data.get('status', 'Bilinmiyor')
        address = order_data.get('address', 'Bilinmiyor')
        carrier = order_data.get('carrier', 'Bilinmiyor')
        
        fulfillment_text = ""
        follow_up_prompt = "\nBu siparişle ilgili başka ne öğrenmek istersiniz? (Örneğin: ürünleri, adresi, kargo firması, durumu)"

        if intent_name == 'TrackOrder':
            fulfillment_text = (
                f"Merhaba {customer_name},\n"
                f"{order_id} numaralı siparişinizin durumu: {status}."
                f"{follow_up_prompt}"
            )
        elif intent_name == 'GetOrderDetails_Items':
            items_list_str = "Ürünler:\n"
            if order_data.get('items') and isinstance(order_data['items'], list) and order_data['items']:
                for item in order_data['items']:
                    items_list_str += f"- {item.get('name', 'Bilinmeyen Ürün')} ({item.get('quantity', 'Bilinmeyen Miktar')} adet)\n"
            else:
                items_list_str = "Bu siparişe ait ürün bilgisi bulunamadı.\n"
            fulfillment_text = f"{order_id} numaralı siparişinizdeki {items_list_str.strip()}{follow_up_prompt}"
        elif intent_name == 'GetOrderDetails_Status_Followup':
            fulfillment_text = f"{order_id} numaralı siparişinizin güncel durumu: {status}.{follow_up_prompt}"
        elif intent_name == 'GetOrderDetails_Address':
            fulfillment_text = f"{order_id} numaralı siparişinizin teslimat adresi: {address}.{follow_up_prompt}"
        elif intent_name == 'GetOrderDetails_Carrier':
            fulfillment_text = f"{order_id} numaralı siparişinizin kargo firması: {carrier}.{follow_up_prompt}"
        else:
            # Bilinmeyen bir intent (ama order_id var ve context aktif olabilir)
            # Dialogflow'un kendi yanıtını kullanmayı deneyebiliriz ya da genel bir mesaj verebiliriz.
            unhandled_intent_response = req.get('queryResult').get('fulfillmentText')
            if unhandled_intent_response:
                return jsonify({"fulfillmentText": unhandled_intent_response})
            fulfillment_text = f"'{intent_name}' adlı isteğinizle ilgili olarak {order_id} için özel bir işlem tanımlanmadı, ancak isteğiniz alındı.{follow_up_prompt}"

        # print(f"/webhook'tan gönderilen yanıt: {fulfillment_text}")
        return jsonify({"fulfillmentText": fulfillment_text})

    except Exception as e:
        print(f"/webhook işlenirken hata: {e}")
        # import traceback
        # print(traceback.format_exc())
        return jsonify({"fulfillmentText": "İsteğiniz işlenirken bir iç hata oluştu. Lütfen daha sonra tekrar deneyin."})

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True) # Bu satır zaten var olmalı
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
