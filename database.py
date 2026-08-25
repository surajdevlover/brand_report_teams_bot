import os

import psycopg2

from dotenv import load_dotenv
from sshtunnel import SSHTunnelForwarder


load_dotenv()


class DatabaseConnection:

    def __init__(self):
        self.tunnel = None
        self.connection = None

    def connect(self):

        # =========================================
        # SSH CONFIG
        # =========================================

        ssh_host = os.getenv("SSH_HOST")

        ssh_port = int(
            os.getenv("SSH_PORT", "22")
        )

        ssh_username = os.getenv(
            "SSH_USERNAME"
        )

        ssh_private_key = os.getenv(
            "SSH_PRIVATE_KEY"
        )

        ssh_private_key_passphrase = os.getenv(
            "SSH_PRIVATE_KEY_PASSPHRASE"
        )

        # =========================================
        # REMOTE POSTGRES CONFIG
        # =========================================

        remote_db_host = os.getenv(
            "REMOTE_DB_HOST"
        )

        remote_db_port = int(
            os.getenv(
                "REMOTE_DB_PORT",
                "5432"
            )
        )

        print(
            f"Connecting SSH: "
            f"{ssh_username}@{ssh_host}:{ssh_port}"
        )

        # =========================================
        # CREATE SSH TUNNEL
        # =========================================

        self.tunnel = SSHTunnelForwarder(

            (ssh_host, ssh_port),

            ssh_username=ssh_username,

            ssh_pkey=ssh_private_key,

            ssh_private_key_password=(
                ssh_private_key_passphrase
            ),

            remote_bind_address=(
                remote_db_host,
                remote_db_port
            ),

            local_bind_address=(
                "127.0.0.1",
                15432
            ),

            set_keepalive=30
        )

        self.tunnel.start()

        print(
            "SSH tunnel established."
        )

        print(
            "Local PostgreSQL endpoint: "
            f"127.0.0.1:{self.tunnel.local_bind_port}"
        )

        # =========================================
        # POSTGRES CONNECTION
        # =========================================

        self.connection = psycopg2.connect(

            host="127.0.0.1",

            port=self.tunnel.local_bind_port,

            database=os.getenv(
                "DB_NAME"
            ),

            user=os.getenv(
                "DB_USER"
            ),

            password=os.getenv(
                "DB_PASSWORD"
            ),

            connect_timeout=10,

            sslmode="disable"
        )

        print(
            "PostgreSQL connection established."
        )

        return self.connection

    def close(self):

        if self.connection:

            self.connection.close()

            self.connection = None

            print(
                "PostgreSQL connection closed."
            )

        if self.tunnel:

            self.tunnel.stop()

            self.tunnel = None

            print(
                "SSH tunnel closed."
            )


def get_connection():

    return DatabaseConnection()