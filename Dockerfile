FROM python:3.13-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

# mysqlclient is compiled, so it needs these system packages.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential pkg-config default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

# Requirements first: this layer is rebuilt only when they change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt mysqlclient

COPY . .
RUN SECRET_KEY=only-for-build python manage.py collectstatic --noinput

RUN useradd --system app && chown -R app /app
USER app

CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
