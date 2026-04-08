#!/usr/bin/env python3
"""
launch.py - Main launcher for MedievAIl Battle Simulator

This script provides a simple way to launch the game with the MVP architecture.
"""

import sys
import subprocess
import os
import atexit

network_process = None

def start_network():
    global network_process
    ipc_port = 4000
    p2p_port = 6000
    if len(sys.argv) >= 3:
        try:
            ipc_port = int(sys.argv[1])
            p2p_port = int(sys.argv[2])
        except:
            pass
            
    # Compile if not exists
    exe_path = os.path.join("network", "moteur_p2p.exe")
    if not os.path.exists(exe_path):
        print("Compiling network engine...")
        subprocess.run([sys.executable, "-m", "ziglang", "cc", "network/moteur_p2p.c", "-o", exe_path, "-lws2_32"])
        
    peers = sys.argv[3:]
    
    cmd = [exe_path, str(ipc_port), str(p2p_port)] + peers
    print(f"Starting P2P Engine: {' '.join(cmd)}")
    network_process = subprocess.Popen(cmd)
    
    # Init Python IPC
    sys.path.append(os.path.abspath("network"))
    import ipc_python
    ipc_python.init_ipc(ipc_port)

def cleanup_network():
    if network_process:
        network_process.terminate()

atexit.register(cleanup_network)

def show_menu():
    print("=" * 50)
    print("  MedievAIl BAIttle GenerAIl - Launcher (Network P2P)")
    print("=" * 50)
    print(f"  Network IPC Port: {sys.argv[1] if len(sys.argv) > 1 else 4000}")
    print(f"  Network P2P Port: {sys.argv[2] if len(sys.argv) > 2 else 6000}")
    print("=" * 50)
    print("\nAvailable modes:")
    print("  1. GUI Menu - Fullscreen (Recommended)")
    print("  2. GUI Menu - Windowed")
    print("  3. Visual Simulation")
    print("  4. Console Simulation")
    print("  5. Terminal View (Curses)")
    print("  6. CLI Battle (Advanced)")
    print("  7. Run Diagnostics")
    print("  0. Exit")
    print("=" * 50)

def main():
    print("Initializing Network...")
    start_network()
    while True:
        show_menu()
        choice = input("\nSelect mode (0-7): ").strip()

        if choice == "1":
            print("\nLaunching GUI Menu (Fullscreen)...")
            try:
                from view.menu import MainMenu
                menu = MainMenu()
                menu.run()
            except Exception as e:
                print(f"\nError: {e}")
                print("Try option 2 (Windowed mode) instead")
                input("\nPress Enter to continue...")

        elif choice == "2":
            print("\nLaunching GUI Menu (Windowed)...")
            try:
                from view.menu_windowed import MainMenuWindowed
                menu = MainMenuWindowed()
                menu.run()
            except Exception as e:
                print(f"\nError: {e}")
                input("\nPress Enter to continue...")

        elif choice == "3":
            print("\nLaunching Visual Simulation...")
            import visual_simulation
            visual_simulation.main()

        elif choice == "4":
            print("\nLaunching Console Simulation...")
            import main
            main.main()

        elif choice == "5":
            print("\nLaunching Terminal View...")
            import run_terminal
            run_terminal.main()

        elif choice == "6":
            print("\nCLI Battle Mode")
            print("Usage: python -m presenter.battle <command>")
            print("Commands: run, load, tourney, plot")
            print("\nExample: python -m presenter.battle run Scenario_Standard Daft Braindead")
            input("\nPress Enter to continue...")

        elif choice == "7":
            print("\nRunning Diagnostics...")
            import subprocess
            subprocess.run([sys.executable, "diagnose_menu.py"])
            input("\nPress Enter to continue...")

        elif choice == "0":
            print("\nGoodbye!")
            sys.exit(0)

        else:
            print("\nInvalid choice. Please try again.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!")
        sys.exit(0)
