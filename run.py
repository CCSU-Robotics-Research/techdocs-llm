import subprocess, time, sys
from pathlib import Path


root = Path(__file__).resolve().parent
servers = []


try: 
    #Starts FastAPI Server
    servers.append(subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.main:app", "--reload"], cwd = root, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,))


    #Starts React Frontend server
    servers.append(subprocess.Popen("npm run dev", cwd=root / "frontend", shell=True, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,))

    print("Servers started successfully. Press CTRL+C to stop the servers.")

    while all(server.poll() is None for server in servers):
        time.sleep(1)

except KeyboardInterrupt:
    print("Stopping Servers...")


finally:
    #Stop each server and all of its child processes
    for server in servers:
        
        if server.poll() is None:
            result = subprocess.run(
                ["taskkill", "/PID", str(server.pid), "/T", "/F"], capture_output=True, text=True,)
            
            if result.returncode != 0:                
                print(result.stderr.strip())
            server.wait()


        