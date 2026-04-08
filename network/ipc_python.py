import socket
import threading
import json

IPC_PORT_C = 4000
IPC_PORT_PYTHON = 4001
sock = None
listen_thread = None
received_actions = []

def init_ipc(start_port=4000):
    global IPC_PORT_C, IPC_PORT_PYTHON, sock, listen_thread
    IPC_PORT_C = start_port
    IPC_PORT_PYTHON = start_port + 1
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind(('127.0.0.1', IPC_PORT_PYTHON))
        print(f"[IPC Python] Listening on 127.0.0.1:{IPC_PORT_PYTHON}")
    except Exception as e:
        print(f"[IPC Python] Bind Error: {e}")
        return
        
    listen_thread = threading.Thread(target=_listen_loop, daemon=True)
    listen_thread.start()

def _listen_loop():
    global sock, received_actions
    while True:
        try:
            data, addr = sock.recvfrom(4096)
            if data:
                try:
                    action = json.loads(data.decode('utf-8'))
                    received_actions.append(action)
                    # Affichage clair du réseau distant pour prouver que ça marche
                    print(f"[RESEAU DISTANT] J'ai reçu l'action : {action['type']} pour l'unité {action.get('uid', action.get('att_uid'))}")
                except Exception as e:
                    print(f"[IPC Python] invalid payload: {e}")
        except Exception as e:
            print(f"[IPC Python] socket error: {e}")
            break

def send_action(action_dict):
    if sock is None:
        return
    try:
        payload = json.dumps(action_dict).encode('utf-8')
        sock.sendto(payload, ('127.0.0.1', IPC_PORT_C))
    except Exception as e:
        print(f"[IPC Python] send error {e}")

def pop_actions():
    global received_actions
    res = received_actions[:]
    received_actions.clear()
    return res
