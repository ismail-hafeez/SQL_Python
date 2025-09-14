import mysql.connector
from dotenv import load_dotenv
from prettytable import PrettyTable
import pandas as pd
import os

# Load environment variables
load_dotenv()

# Fetching values
db_pass = os.getenv("DB_PASSWORD")
db_name = os.getenv("DB_NAME")

# Connecting to database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=db_pass,
    database=db_name
)

cursor = conn.cursor()

def print_all():
    cursor.execute("SELECT * FROM Employee")
    rows = cursor.fetchall()

    # column names
    table = PrettyTable([desc[0] for desc in cursor.description])  

    for row in rows:
        table.add_row(row)

    print(table)

def create_log_table():
    cursor.execute(
        """
        CREATE TABLE dw_log (
            log_id INT AUTO_INCREMENT PRIMARY KEY,
            operation VARCHAR(20),
            table_name VARCHAR(50),
            record_id INT,
            log_message TEXT,
            log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

def log_to_table(operation, table, record_id, message):
    cursor.execute(
        """
        INSERT INTO dw_log (operation, table_name, record_id, log_message)
        VALUES (%s, %s, %s, %s)
        """,
        (operation, table, record_id, message)
    )
    conn.commit()

#log_to_table("EXTRACTION", "staging_finance", None, "Finance employees extracted successfully")
#log_to_table("VALIDATION", "employees", 3, "Invalid salary detected")

## -------Total Employees------- ##
cursor.execute("SELECT COUNT(*) FROM Employee")
total_employees = cursor.fetchone()[0]

print("Total Employees:", total_employees)

## -------Missing Values Per Column------- ##
cursor.execute("""
SELECT 
    SUM(CASE WHEN F_Name IS NULL THEN 1 ELSE 0 END) AS Missing_F_Name,
    SUM(CASE WHEN L_Name IS NULL THEN 1 ELSE 0 END) AS Missing_L_Name,
    SUM(CASE WHEN Department IS NULL THEN 1 ELSE 0 END) AS Missing_Department,
    SUM(CASE WHEN Age IS NULL THEN 1 ELSE 0 END) AS Missing_Age,
    SUM(CASE WHEN ManagerID IS NULL THEN 1 ELSE 0 END) AS Missing_ManagerID,
    SUM(CASE WHEN Salary IS NULL THEN 1 ELSE 0 END) AS Missing_Salary,
    SUM(CASE WHEN HireDate IS NULL THEN 1 ELSE 0 END) AS Missing_HireDate
FROM Employee;
""")

missing_counts = cursor.fetchone()

columns = [desc[0] for desc in cursor.description]
result = {
    "Column": columns,
    "Missing Count": missing_counts
}
print("\nTotal Null Values\n")
df = pd.DataFrame(result)
print(df)

## -------Statistics------- ##