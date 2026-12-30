"""Browser acceptance against disposable synthetic accounts and a loopback server."""
import json
import os
import secrets
import subprocess
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from nexus.farm_app import demo_workspace, local_accounts, product_gateway


def main():
    with tempfile.TemporaryDirectory(prefix='nexus-product-browser-') as directory:
        password=secrets.token_urlsafe(24)
        state=demo_workspace.create(Path(directory)/'demo',password)
        server=ThreadingHTTPServer(('127.0.0.1',0),product_gateway.make_handler(state['database']))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        env=dict(os.environ,NEXUS_BROWSER_FIXTURE=json.dumps({'base':f'http://127.0.0.1:{server.server_port}','password':password}))
        try:
            subprocess.run(['node',str(Path(__file__).with_name('smoke_product_browser.cjs'))],env=env,check=True)
        finally:server.shutdown();server.server_close()

if __name__=='__main__':main()
