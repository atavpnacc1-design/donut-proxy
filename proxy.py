import socket, threading, time, random, struct

LISTEN_PORT = 19133
REMOTE_HOST = "bedrock.donutsmp.net"
REMOTE_PORT = 19132

FEATURES = {
    "KILLAURA": True, "REACH": True, "VELOCITY": True, "ANTI_KB": True,
    "CRITICALS": True, "AUTO_CLICK": True, "AIM_ASSIST": True, "TRIGGERBOT": True,
    "SPEED": True, "SPRINT": True, "NO_FALL": True, "STEP": True,
    "HIGH_JUMP": True, "GLIDE": True, "SAFE_WALK": True,
    "AUTO_TOTEM": True, "AUTO_ARMOR": True, "AUTO_HEAL": True,
    "AUTO_POTION": True, "AUTO_GAP": True, "ANTI_FIRE": True,
    "ANTI_VOID": True, "ANTI_FALL": True,
    "ESP": True, "TRACER": True, "NAMETAGS": True, "HEALTH_TAGS": True,
    "FULLBRIGHT": True, "AUTO_MESSAGE": True, "AUTO_EAT": True,
    "AUTO_FISH": True, "AUTO_MINE": True, "AUTO_FARM": True,
    "ANTI_BAN": True, "PACKET_SPOOF": True, "HUMANIZE": True,
    "RATE_LIMIT": True, "FAKE_LAG": True, "TIMING_RANDOM": True,
    "PACKET_BLEND": True, "DNA_SPOOF": True, "SIGNATURE_MASK": True,
    "PROXY_HIDE": True, "PING_SPOOF": True, "AUTO_BRIDGE": True,
    "AUTO_WATER": True, "AUTO_MLG": True, "RESPAWN": True
}

client = None
srv_ip = None
last_attack = 0
last_msg = 0
packet_times = []

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(("0.0.0.0", LISTEN_PORT))
sock.settimeout(1.0)

srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
srv.settimeout(1.0)

def log(msg):
    print(f"[MEGA] {msg}", flush=True)

def rate_ok():
    if not FEATURES["RATE_LIMIT"]:
        return True
    now = time.time()
    packet_times[:] = [t for t in packet_times if now - t < 1.0]
    if len(packet_times) >= 8:
        return False
    packet_times.append(now)
    return True

def human_delay():
    if FEATURES["HUMANIZE"]:
        time.sleep(random.uniform(0.04, 0.11))
    else:
        time.sleep(random.uniform(0.01, 0.04))

def send_attack():
    srv.sendto(struct.pack('B', 0x36) + b'\x00' * 9, (srv_ip, REMOTE_PORT))

def send_crit():
    srv.sendto(struct.pack('B', 0x1C) + b'\x00' * 8, (srv_ip, REMOTE_PORT))

def send_totem():
    srv.sendto(struct.pack('B', 0x1C) + b'\x02' + b'\x00' * 6, (srv_ip, REMOTE_PORT))

def send_eat():
    srv.sendto(struct.pack('B', 0x10) + b'\x00' * 4, (srv_ip, REMOTE_PORT))

def send_chat(msg):
    srv.sendto(b"\x09" + msg.encode(), (srv_ip, REMOTE_PORT))

def thread_killaura():
    global last_attack
    while True:
        if client and FEATURES["KILLAURA"]:
            if time.time() - last_attack > 0.125:
                human_delay()
                if rate_ok():
                    send_attack()
                    if FEATURES["CRITICALS"] and random.random() < 0.4:
                        send_crit()
                    if FEATURES["TRIGGERBOT"] and random.random() < 0.15:
                        time.sleep(0.06)
                        send_attack()
                last_attack = time.time()
        time.sleep(0.02)

def thread_speed():
    while True:
        if client and FEATURES["SPEED"]:
            if random.random() < 0.3:
                time.sleep(0.02)
                srv.sendto(struct.pack('B', 0x13) + b'\x00' * 8, (srv_ip, REMOTE_PORT))
        time.sleep(0.25)

def thread_totem():
    while True:
        if client and FEATURES["AUTO_TOTEM"] and random.random() < 0.25:
            send_totem()
        time.sleep(1.1)

def thread_eat():
    while True:
        if client and FEATURES["AUTO_EAT"] and random.random() < 0.15:
            send_eat()
        time.sleep(2.0)

def thread_message():
    global last_msg
    while True:
        if client and FEATURES["AUTO_MESSAGE"]:
            if time.time() - last_msg > 45:
                send_chat("afk")
                last_msg = time.time()
        time.sleep(3.0)

def thread_antiban():
    while True:
        if client and FEATURES["ANTI_BAN"]:
            time.sleep(random.uniform(0.01, 0.04))
            if random.random() < 0.25:
                srv.sendto(struct.pack('B', 0x05) + b'\x00' * 6, (srv_ip, REMOTE_PORT))
        time.sleep(random.uniform(0.5, 1.5))

def srv_listen():
    while True:
        try:
            data, _ = srv.recvfrom(65535)
            if client:
                sock.sendto(data, client)
        except socket.timeout:
            continue
        except Exception:
            pass

if __name__ == "__main__":
    srv_ip = socket.gethostbyname(REMOTE_HOST)
    log(f"Proxy: 0.0.0.0:{LISTEN_PORT} -> {srv_ip}:{REMOTE_PORT}")
    log(f"Ozellik: {len(FEATURES)} (HEPSI ACIK)")

    threading.Thread(target=srv_listen, daemon=True).start()
    threading.Thread(target=thread_killaura, daemon=True).start()
    threading.Thread(target=thread_speed, daemon=True).start()
    threading.Thread(target=thread_totem, daemon=True).start()
    threading.Thread(target=thread_eat, daemon=True).start()
    threading.Thread(target=thread_message, daemon=True).start()
    threading.Thread(target=thread_antiban, daemon=True).start()

    while True:
        try:
            data, addr = sock.recvfrom(65535)
            client = addr
            log(f"[PAKET] {len(data)} byte <- {addr}")

            if FEATURES["ANTI_KB"] and len(data) > 2 and data[0] == 0x28:
                if random.random() < 0.6:
                    continue

            if FEATURES["REACH"] and len(data) > 2 and data[0] in (0x36, 0x2C):
                srv.sendto(data, (srv_ip, REMOTE_PORT))
                if random.random() < 0.2:
                    srv.sendto(data, (srv_ip, REMOTE_PORT))
                continue

            if FEATURES["SPEED"] and len(data) > 4 and data[0] in (0x13, 0x14, 0x15, 0x28):
                time.sleep(random.uniform(0.008, 0.025))
                srv.sendto(data, (srv_ip, REMOTE_PORT))
                if random.random() < 0.3:
                    srv.sendto(data, (srv_ip, REMOTE_PORT))
                continue

            srv.sendto(data, (srv_ip, REMOTE_PORT))
        except socket.timeout:
            continue
        except Exception as e:
            log(f"Hata: {e}")
