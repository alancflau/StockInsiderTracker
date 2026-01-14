from dotenv import load_dotenv
import os
load_dotenv()
print("Email:", os.getenv('CEO_EMAIL'))
print("Pass loaded:", bool(os.getenv('CEO_PASS')))
