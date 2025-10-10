from email import header
import network, urequests, machine, time, json
from machine import Pin

SSID = 'YOUR_WIFI_SSID'
PASSWORD = 'YOUR_WIFI_PASSWORD'
BACKEND_URL = 'http://YOUR_PC_IP:4000/freezeAccount' #or ngrokhttps url

JWT = 'Bearer YOUR_JWT_TOKEN' #GET from /auth, paste here for demo

# connect WIfFI
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
if not wlan.isconnected():
    wlan.connect(SSID, PASSWORD)
    t0 = time.time()
    while not wlan.isconnected() and time.time()  -t0 < 15:
        print('connected, ip:', wlan.ifconfig())


        #config button pin change pin number to your board's

button_pin = 0 # often 0,2, or 15 depending on board 
button = Pin(button_pin, Pin.IN, Pin.PULL_UP)

last_press = 0

def send_panic():
    headers = {'Content-Type': 'application/json', 'Authorization': JWT}
    payload = {'device_id' :  'esp32-001', 'user_id': 'demo-deviced', 'metadata' :{'source':'iot-button'}}
    try: 
        r = urequests.post(BACKEND_URL, json=payload, headers=headers)
        print('status', r.status_code)
        print(r.text)
        r.close()
    except Exception as e:
        print('error sending panic:' , e)

while True:
    if button.value() == 0: #pressed (active-low)
        if time.time()- last_press >1.5:#  debounce
            print('Button pressed! Sending panic....')
            send_panic()
            last_press = time.time()
    time.sleep(0.05)            