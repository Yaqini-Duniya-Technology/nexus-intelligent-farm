"""Exercise the production adapter with isolated synthetic browser sessions."""
import os
import subprocess
import threading
from pathlib import Path
from werkzeug.serving import make_server
from nexus.farm_app.public_demo import create_app
from nexus.farm_app.public_demo_store import DemoManager


def main():
    external=os.environ.get('NEXUS_PUBLIC_DEMO_URL')
    server=None;manager=None
    if external:base=external.rstrip('/')
    else:
        manager=DemoManager();server=make_server('127.0.0.1',0,lambda *_:None,threaded=True)
        base=f'http://localhost:{server.server_port}'
        server.app=create_app(origin=base,manager=manager,testing=True)
        threading.Thread(target=server.serve_forever,daemon=True).start()
    env=dict(os.environ,NEXUS_PUBLIC_BROWSER_URL=base)
    try:subprocess.run(['node',str(Path(__file__).with_name('smoke_public_demo.cjs'))],env=env,check=True)
    finally:
        if server:server.shutdown();server.server_close()
        if manager:manager.close()

if __name__=='__main__':main()
