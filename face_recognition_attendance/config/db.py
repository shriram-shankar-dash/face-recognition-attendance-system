import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root",   # 👈 put your MySQL password
        database="face_recognition"
    )