import json
import os
import uuid

class DatabaseStorage:
    def __init__(self):
        self.base_dir = os.path.join(os.path.expanduser("~"), ".omnidevtool", "database")
        self._ensure_dir()
        self.connections_file = os.path.join(self.base_dir, "connections.json")
        self.connections = self._load_connections()

    def _ensure_dir(self):
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)

    def _load_connections(self):
        if not os.path.exists(self.connections_file):
            return []
        try:
            with open(self.connections_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []

    def save_connections(self):
        try:
            with open(self.connections_file, 'w', encoding='utf-8') as f:
                json.dump(self.connections, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving database connections: {e}")

    def add_connection(self, name, db_type, host, port, user, password, db_name=""):
        conn = {
            "id": str(uuid.uuid4()),
            "name": name,
            "type": db_type,
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "db_name": db_name
        }
        self.connections.append(conn)
        self.save_connections()
        return conn

    def remove_connection(self, conn_id):
        self.connections = [c for c in self.connections if c["id"] != conn_id]
        self.save_connections()

    def get_connections(self):
        return self.connections
