import sqlite3

print("Opening the database...")
conn = sqlite3.connect('health_tracker.db')
cursor = conn.cursor()

# 1. Put a fake user into the database
print("Adding a fake patient...")
cursor.execute('''
    INSERT INTO users (name, email, password) 
    VALUES ('John Doe', 'john@email.com', 'secret123')
''')
conn.commit()

# 2. Ask the database to read the users back to us
print("Checking what is inside the database...")
cursor.execute('SELECT * FROM users')
user = cursor.fetchone()

print("--------------------------------------------------")
print(f"🎉 SUCCESS! The database remembered: {user}")
print("--------------------------------------------------")

conn.close()