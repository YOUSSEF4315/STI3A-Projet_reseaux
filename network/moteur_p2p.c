#include <winsock2.h>
#include <ws2tcpip.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#pragma comment(lib, "Ws2_32.lib")

#define MAX_BUFFER 4096

// Global peers list
struct sockaddr_in peers[10];
int peer_count = 0;

void add_peer(const char* ip, int port) {
    if (peer_count >= 10) return;
    memset(&peers[peer_count], 0, sizeof(peers[peer_count]));
    peers[peer_count].sin_family = AF_INET;
    peers[peer_count].sin_port = htons(port);
    peers[peer_count].sin_addr.s_addr = inet_addr(ip);
    peer_count++;
}

int main(int argc, char *argv[]) {
    if (argc < 3) {
        printf("Usage: moteur_p2p.exe <IPC_PORT> <P2P_PORT> [PEER_IP:PEER_PORT...]\n");
        return 1;
    }

    int ipc_port = atoi(argv[1]);
    int p2p_port = atoi(argv[2]);

    for (int i = 3; i < argc; i++) {
        char ip[32];
        int port;
        if (sscanf(argv[i], "%[^:]:%d", ip, &port) == 2) {
            add_peer(ip, port);
            printf("Added peer %s:%d\n", ip, port);
        }
    }

    // If no peers are provided, add a dummy or rely on Python to tell us later (future feature)

    WSADATA wsa;
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0) {
        printf("WSAStartup failed.\n");
        return 1;
    }

    // UDP P2P Socket
    SOCKET sock_p2p = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    struct sockaddr_in server_p2p;
    server_p2p.sin_family = AF_INET;
    server_p2p.sin_addr.s_addr = INADDR_ANY;
    server_p2p.sin_port = htons(p2p_port);
    if (bind(sock_p2p, (struct sockaddr *)&server_p2p, sizeof(server_p2p)) == SOCKET_ERROR) {
        printf("P2P bind failed: %d\n", WSAGetLastError());
        return 1;
    }

    // UDP IPC Socket
    SOCKET sock_ipc = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    struct sockaddr_in server_ipc;
    server_ipc.sin_family = AF_INET;
    server_ipc.sin_addr.s_addr = inet_addr("127.0.0.1");
    server_ipc.sin_port = htons(ipc_port);
    if (bind(sock_ipc, (struct sockaddr *)&server_ipc, sizeof(server_ipc)) == SOCKET_ERROR) {
        printf("IPC bind failed: %d\n", WSAGetLastError());
        return 1;
    }

    printf("moteur_p2p running.\n");
    printf("Listening IPC on 127.0.0.1:%d. Python must listen on 127.0.0.1:%d.\n", ipc_port, ipc_port + 1);
    printf("Listening P2P on 0.0.0.0:%d.\n", p2p_port);
    fflush(stdout);

    fd_set readfds;
    char buffer[MAX_BUFFER];

    while (1) {
        FD_ZERO(&readfds);
        FD_SET(sock_p2p, &readfds);
        FD_SET(sock_ipc, &readfds);

        int activity = select(0, &readfds, NULL, NULL, NULL);

        if (activity == SOCKET_ERROR) {
            printf("select error %d\n", WSAGetLastError());
            break;
        }

        // Message from P2P network
        if (FD_ISSET(sock_p2p, &readfds)) {
            struct sockaddr_in sender;
            int sender_len = sizeof(sender);
            int bytes = recvfrom(sock_p2p, buffer, MAX_BUFFER, 0, (struct sockaddr *)&sender, &sender_len);
            if (bytes > 0) {
                // Forward to Python IPC
                struct sockaddr_in ipc_target;
                ipc_target.sin_family = AF_INET;
                ipc_target.sin_addr.s_addr = inet_addr("127.0.0.1");
                ipc_target.sin_port = htons(ipc_port + 1); // Python IPC listens on ipc_port + 1
                sendto(sock_ipc, buffer, bytes, 0, (struct sockaddr *)&ipc_target, sizeof(ipc_target));
            }
        }

        // Message from Python IPC
        if (FD_ISSET(sock_ipc, &readfds)) {
            struct sockaddr_in sender;
            int sender_len = sizeof(sender);
            int bytes = recvfrom(sock_ipc, buffer, MAX_BUFFER, 0, (struct sockaddr *)&sender, &sender_len);
            if (bytes > 0) {
                // Forward to all peers
                for (int i = 0; i < peer_count; i++) {
                    sendto(sock_p2p, buffer, bytes, 0, (struct sockaddr *)&peers[i], sizeof(peers[i]));
                }
            }
        }
    }

    closesocket(sock_p2p);
    closesocket(sock_ipc);
    WSACleanup();
    return 0;
}
