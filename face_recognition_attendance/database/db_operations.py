from config.db import get_connection


def insert_student(name, reg_no, image_bytes):
    conn = get_connection()
    cursor = conn.cursor()

    sql = "INSERT INTO students (name, reg_no, image) VALUES (%s, %s, %s)"
    values = (name, reg_no, image_bytes)

    cursor.execute(sql, values)
    conn.commit()

    cursor.close()
    conn.close()

    print("✅ Data inserted into MySQL")

def get_all_students():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT name, reg_no, image FROM students")
    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return data    
    