from dotenv import load_dotenv

load_dotenv()  # solo en local: carga .env si existe (en Render no hay .env)

from app import create_app

app = create_app()
