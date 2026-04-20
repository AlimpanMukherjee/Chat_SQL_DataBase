import sqlite3

## Connect to sqlite
connection = sqlite3.connect("student.db")

## Create cursor object
cursor = connection.cursor()

## Create table
cursor.execute("DROP TABLE IF EXISTS STUDENT")

table_info = """CREATE TABLE STUDENT(
NAME VARCHAR(25),
CLASS VARCHAR(25),
SECTION VARCHAR(25),
MARKS INT
)"""

cursor.execute(table_info)

## Insert some rows
cursor.execute("""INSERT INTO STUDENT VALUES('Krish','Data Science','A',90)""")
cursor.execute("""INSERT INTO STUDENT VALUES('Krishna','Data Science','B',100)""")
cursor.execute("""INSERT INTO STUDENT VALUES('Jacob','Devops','A',80)""")
cursor.execute("""INSERT INTO STUDENT VALUES('John','Devops','A',70)""")
cursor.execute("""INSERT INTO STUDENT VALUES('Mukesh','Data Science','B',60)""")

connection.commit()

## Display the table
data = cursor.execute("SELECT * FROM STUDENT")
for row in data:
    print(row)

## Close the connection
connection.close()
