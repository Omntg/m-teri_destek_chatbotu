# backend/populate_firestore.py

import os
import firebase_admin
from firebase_admin import credentials, firestore

SERVICE_ACCOUNT_KEY_PATH = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")

try:
    cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)
  
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    else:
        # Zaten başlatılmışsa, mevcut uygulamayı kullan
        firebase_admin.get_app()
        
    db = firestore.client()
    print("Firebase Admin SDK başarıyla bağlandı/kullanıldı.")
except Exception as e:
    print(f"Firebase Admin SDK başlatılırken/kullanılırken hata oluştu: {e}")
    db = None

def add_sample_orders():
    if not db:
        print("Firestore bağlantısı yok. Veri eklenemiyor.")
        return

    orders_collection = db.collection('orders')

    sample_orders_data = [
        {
            "order_id": "ORD123456",
            "customer_name": "Osman Yılmaz",
            "status": "Teslim edildi",
            "address": "Atatürk Cad. No:10, Beşiktaş, İstanbul",
            "carrier": "Aras Kargo",
            "items": [
                {"sku": "SKU001", "name": "Kablosuz Klavye", "quantity": 1},
                {"sku": "SKU002", "name": "Gaming Mouse", "quantity": 1}
            ]
        },
        {
            "order_id": "ORD789012",
            "customer_name": "Ayşe Kaya",
            "status": "Yolda",
            "address": "Menekşe Sok. Zambak Apt. No:5 Daire:3, Çankaya, Ankara",
            "carrier": "Yurtiçi Kargo",
            "items": [
                {"sku": "SKU003", "name": "Bluetooth Kulaklık", "quantity": 1}
            ]
        },
        {
            "order_id": "ORD345678",
            "customer_name": "Mehmet Demir",
            "status": "Hazırlanıyor",
            "address": "İnönü Bulvarı No:150, Konak, İzmir",
            "carrier": "MNG Kargo",
            "items": [
                {"sku": "SKU004", "name": "Webcam Full HD", "quantity": 1},
                {"sku": "SKU005", "name": "Mikrofon Standı", "quantity": 1},
                {"sku": "SKU006", "name": "Yeşil Ekran Perdesi", "quantity": 1}
            ]
        },
        {
            "order_id": "ORD654321",
            "customer_name": "Zeynep Çelik",
            "status": "İptal Edildi", # Farklı bir durum
            "address": "Cumhuriyet Mah. Lale Cad. No:22, Odunpazarı, Eskişehir",
            "carrier": "Sürat Kargo",
            "items": [
                {"sku": "SKU007", "name": "Laptop Çantası", "quantity": 1}
            ]
        }
    ]

    for order_data in sample_orders_data:
        try:
            doc_ref = orders_collection.document(order_data["order_id"])
            doc_ref.set(order_data) 
            print(f"Sipariş {order_data['order_id']} başarıyla Firestore'a eklendi/güncellendi.")
        except Exception as e:
            print(f"Sipariş {order_data['order_id']} eklenirken hata oluştu: {e}")

if __name__ == '__main__':
    print("Firestore'a örnek sipariş verileri ekleniyor...")
    add_sample_orders()
    print("Veri ekleme işlemi tamamlandı.")

