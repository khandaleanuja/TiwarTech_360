from getpass import getpass

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

from db import query

load_dotenv()
name, email = input("Name: "), input("Email: ")
query("INSERT INTO users (name,email,password_hash,role) VALUES (%s,%s,%s,'super_admin')",
      (name, email, generate_password_hash(getpass("Password: "))))
print("Super admin created")
