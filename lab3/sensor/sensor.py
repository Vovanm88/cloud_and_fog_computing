#!/usr/bin/env python3
"""
Симулятор датчика температуры для умной фабрики.
Генерирует случайную температуру и публикует в MQTT топик.
"""
import paho.mqtt.client as mqtt
import time
import random
import os

MQTT_BROKER = os.environ.get('MQTT_BROKER', 'mosquitto')
MQTT_PORT = int(os.environ.get('MQTT_PORT', 1883))
MQTT_TOPIC = 'factory/sensor/temperature'
SENSOR_ID = os.environ.get('SENSOR_ID', 'sensor-1')

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[{SENSOR_ID}] Подключен к MQTT брокеру {MQTT_BROKER}:{MQTT_PORT}")
    else:
        print(f"[{SENSOR_ID}] Ошибка подключения, код: {rc}")

def generate_temperature():
    """Генерирует температуру с вероятностью аномалии"""
    if random.random() < 0.15:  # 15% вероятность высокой температуры
        return round(random.uniform(80, 95), 1)
    else:
        return round(random.uniform(20, 75), 1)

def main():
    client = mqtt.Client(client_id=SENSOR_ID)
    client.on_connect = on_connect
    
    print(f"[{SENSOR_ID}] Подключение к MQTT брокеру...")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()
    
    try:
        while True:
            temp = generate_temperature()
            payload = f'{{"sensor_id": "{SENSOR_ID}", "temperature": {temp}}}'
            client.publish(MQTT_TOPIC, payload)
            print(f"[{SENSOR_ID}] Отправлено: {temp}°C")
            time.sleep(2)
    except KeyboardInterrupt:
        print(f"\n[{SENSOR_ID}] Остановка...")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == '__main__':
    main()
