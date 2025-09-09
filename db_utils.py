import jaydebeapi
import config

def get_db_connection():
    return jaydebeapi.connect(
        config.DB_DRIVER,
        config.DB_URL,
        [config.DB_USER, config.DB_PASSWORD],
        config.DB_JAR
    )

def insert_upload_record(email, filename, file_url, uploaded_at):
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Check for duplicates
        cur.execute(
            f"SELECT COUNT(*) FROM {config.UPLOADS_TABLE_NAME} WHERE email = ? AND file_name = ?",
            (email, filename)
        )
        if cur.fetchone()[0] > 0:
            print("Duplicate file upload attempt blocked.")
            return "duplicate"

        # Insert new record
        cur.execute(
            f"INSERT INTO {config.UPLOADS_TABLE_NAME} (email, file_name, file_url, uploaded_at) VALUES (?, ?, ?, ?)",
            (email, filename, file_url, uploaded_at)
        )
        conn.commit()
        return "success"

    except Exception as e:
        print("Insert Error:", e)
        return "error"

    finally:
        if conn:
            conn.close()

def delete_upload_record(email, filename):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            f"DELETE FROM {config.UPLOADS_TABLE_NAME} WHERE email = ? AND file_name = ?",
            (email, filename)
        )
        conn.commit()
        return cur.rowcount > 0
    except Exception as e:
        print("Delete Error:", e)
        return False
    finally:
        if conn:
            conn.close()

# def get_uploads_by_email(email):
#     try:
#         conn = get_db_connection()
#         cur = conn.cursor()
#         cur.execute(
#             f"SELECT email, file_name, file_url, uploaded_at FROM {config.UPLOADS_TABLE_NAME} WHERE email = ? AND file_url IS NOT NULL",
#             (email,)
#         )
#         rows = cur.fetchall()
#         uploads = [{
#             'email': row[0],
#             'file_name': row[1],
#             'file_url': row[2],
#             'uploaded_at': row[3]
#         } for row in rows]
#         return uploads
#     except Exception as e:
#         print("Fetch Error:", e)
#         return []
#     finally:
#         if conn:
#             conn.close()

def get_uploads_by_email(email):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        # Add 'ORDER BY uploaded_at DESC' to the query
        cur.execute(
            f"SELECT email, file_name, file_url, uploaded_at FROM {config.UPLOADS_TABLE_NAME} WHERE email = ? AND file_url IS NOT NULL ORDER BY uploaded_at DESC",
            (email,)
        )
        rows = cur.fetchall()
        uploads = [{
            'email': row[0],
            'file_name': row[1],
            'file_url': row[2],
            'uploaded_at': row[3]
        } for row in rows]
        return uploads
    except Exception as e:
        print("Fetch Error:", e)
        return []
    finally:
        if conn:
            conn.close()

