"""Run Chrome against a real loopback server and a throwaway synthetic database."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from flask_migrate import upgrade
from werkzeug.serving import make_server

from app import create_app
from app.database import db


def main():
    with TemporaryDirectory() as directory:
        os.environ["DATABASE_URL"] = f"sqlite:///{Path(directory) / 'browser.db'}"
        os.environ["WORTHWAIT_ENV"] = "development"
        app = create_app()
        with app.app_context():
            upgrade()
        with make_server("127.0.0.1", 0, app, threaded=True) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                command = ["node", "tests/web.browser.cjs", f"http://127.0.0.1:{server.server_port}",
                           *sys.argv[1:]]
                subprocess.run([*command, "--empty"], check=True)
                result = app.test_cli_runner().invoke(args=["seed-fixtures"])
                assert result.exit_code == 0, result.exception
                subprocess.run(command, check=True)
            finally:
                server.shutdown()
                thread.join()
                with app.app_context():
                    db.engine.dispose()


if __name__ == "__main__":
    main()
