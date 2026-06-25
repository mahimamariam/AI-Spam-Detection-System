import mysql.connector

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mysql@123",
    database="spam_detector"
)

print("Database Connected Successfully!")