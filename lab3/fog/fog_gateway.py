#!/usr/bin/env python3
"""
Fog Gateway - фильтрует данные датчиков и отправляет критические алерты в облако.
"""
import paho.mqtt.client as mqtt
import json
import os

MQTT_BROKER = os.environ.get('MQTT_BROKER', 'mosquitto')
MQTT_PORT = int(os.environ.get('MQTT_PORT', 1883))
SENSOR_TOPIC = 'factory/sensor/temperature'
CLOUD_TOPIC = 'cloud/alerts'
TEMP_THRESHOLD = 80

stats = {'total': 0, 'alerts': 0, 'filtered': 0}

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[FOG] Подключен к MQTT брокеру {MQTT_BROKER}:{MQTT_PORT}")
        client.subscribe(SENSOR_TOPIC)
        print(f"[FOG] Подписан на топик: {SENSOR_TOPIC}")
    else:
        print(f"[FOG] Ошибка подключения, код: {rc}")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        sensor_id = data.get('sensor_id', 'unknown')
        temperature = data.get('temperature', 0)
        
        stats['total'] += 1
        
        print(f"[FOG] Получено: {sensor_id} = {temperature}°C", end='')
        
        if temperature > TEMP_THRESHOLD:
            alert = f"ALERT: Sensor {sensor_id} temperature {temperature}°C exceeds threshold!"
            client.publish(CLOUD_TOPIC, alert, qos=1)
            stats['alerts'] += 1
            print(f" → 🚨 АЛЕРТ отправлен в облако!")
        else:
            stats['filtered'] += 1
            print(f" → ✓ Нормально (фильтровано)")
        
        if stats['total'] % 10 == 0:
            print(f"[FOG] Статистика: всего={stats['total']}, алертов={stats['alerts']}, фильтровано={stats['filtered']} ({stats['filtered']/stats['total']*100:.1f}%)")
    
    except Exception as e:
        print(f"[FOG] Ошибка обработки сообщения: {e}")

def main():
    client = mqtt.Client(client_id="fog-gateway")
    client.on_connect = on_connect
    client.on_message = on_message
    
    print(f"[FOG] Запуск Fog Gateway (порог: {TEMP_THRESHOLD}°C)...")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print(f"\n[FOG] Остановка...")
        print(f"[FOG] Финальная статистика:")
        print(f"  Всего сообщений: {stats['total']}")
        print(f"  Отправлено алертов: {stats['alerts']}")
        print(f"  Отфильтровано: {stats['filtered']} ({stats['filtered']/stats['total']*100:.1f}%)")
        client.disconnect()

if __name__ == '__main__':
    main()
