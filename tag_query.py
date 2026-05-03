import mysql.connector
from config import settings

class TagQuery:
    def __init__(self):
        self.config = {
            'host': settings.DB_HOST,
            'user': settings.DB_USER,
            'password': settings.DB_PASS,
            'database': settings.DB_NAME
        }

    def get_conn(self):
        return mysql.connector.connect(**self.config)

    def search_by_tag_name(self, tag_name):
        """Mencari data berdasarkan nama tag (exact match)"""
        query = "SELECT tag, `values`, comment FROM tag WHERE tag = %s"
        return self._execute(query, (tag_name,))

    def search_by_comment(self, keyword):
        """Mencari data berdasarkan deskripsi/comment (partial match)"""
        query = "SELECT tag, `values`, comment FROM tag WHERE comment LIKE %s"
        return self._execute(query, (f"%{keyword}%",))

    def search_by_value(self, value):
        """Mencari data berdasarkan nilai angka"""
        query = "SELECT tag, `values`, comment FROM tag WHERE `values` = %s"
        return self._execute(query, (value,))

    def _execute(self, query, params):
        try:
            conn = self.get_conn()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return results
        except Exception as e:
            print(f"Tag Database Error: {e}")
            return []

tag_tool = TagQuery()
