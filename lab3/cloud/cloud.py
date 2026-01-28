#!/usr/bin/env python3
"""
Облачный сервис для приёма критических алертов от Fog-шлюза.
"""
import paho.mqtt.client as mqtt
import os
from datetime import datetime

MQTT_BROKER = os.environ.get('MQTT_BROKER', 'mosquitto')
MQTT_PORT = int(os.environ.get('MQTT_PORT', 1883))
MQTT_TOPIC = 'cloud/alerts'

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[CLOUD] Подключен к MQTT брокеру")
        client.subscribe(MQTT_TOPIC)
        print(f"[CLOUD] Подписан на топик: {MQTT_TOPIC}")
    else:
        print(f"[CLOUD] Ошибка подключения, код: {rc}")

def on_message(client, userdata, msg):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[CLOUD] [{timestamp}] 🚨 КРИТИЧЕСКИЙ АЛЕРТ: {msg.payload.decode()}")

def main():
    client = mqtt.Client(client_id="cloud-service")
    client.on_connect = on_connect
    client.on_message = on_message
    
    print(f"[CLOUD] Запуск облачного сервиса...")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\n[CLOUD] Остановка...")
        client.disconnect()

if __name__ == '__main__':
    main()
