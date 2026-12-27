# django-shop-api-demo

Practice project for a web development course: a small shop API with Django REST Framework.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # practice products
python manage.py runserver
```

API: http://127.0.0.1:8000/api/products/
Docs (Swagger): http://127.0.0.1:8000/api/docs/

React app: see [frontend/](frontend/). Django allows http://localhost:5173 (CORS_ALLOWED_ORIGINS).
