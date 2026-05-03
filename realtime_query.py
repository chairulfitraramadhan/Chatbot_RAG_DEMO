import mysql.connector
from config import settings

class RealTimeDB:
    def __init__(self):
        self.config = {
            'host': settings.DB_HOST,
            'user': settings.DB_USER,
            'password': settings.DB_PASS,
            'database': settings.DB_NAME
        }

    def get_db_connection(self):
        return mysql.connector.connect(**self.config)

    def fetch_sensor_data(self, sensor_type):
        """
        Mengambil data sensor terbaru berdasarkan tipe.
        Whitelist sensor_type: 'suhu', 'tekanan', 'flow', 'ampere', 'status'
        """
        query_map = {
            "suhu": "SELECT sensor_name, value, unit, timestamp FROM live_sensors WHERE type='temperature' ORDER BY timestamp DESC LIMIT 5",
            "tekanan": "SELECT sensor_name, value, unit, timestamp FROM live_sensors WHERE type='pressure' ORDER BY timestamp DESC LIMIT 5",
            "flow": "SELECT sensor_name, value, unit, timestamp FROM live_sensors WHERE type='flow' ORDER BY timestamp DESC LIMIT 5",
            "status": "SELECT machine_name, status, last_run FROM machine_status",
            "alarm": "SELECT message, severity, timestamp FROM system_alarms ORDER BY timestamp DESC LIMIT 3"
        }

        if sensor_type not in query_map:
            return None

        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query_map[sensor_type])
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return results
        except Exception as e:
            print(f"Database Error: {e}")
            return []

db_tool = RealTimeDB()
