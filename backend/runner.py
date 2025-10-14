import subprocess
import sys

scripts = [
    "maestro_emulator.py",
    "central_control.py",
    "edge_emulator.py"
]

processes = []

for script in scripts:
    print(f"Başlatılıyor: {script}")
    p = subprocess.Popen([sys.executable, script])
    processes.append(p)

# Hepsi kapanana kadar bekle
for p in processes:
    p.wait()
