FROM python:3.12-slim 
WORKDIR /app 
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt 
COPY . . 
RUN useradd --system --create-home --uid 10001 app \
    && mkdir -p /app/instance \
    && chown -R app:app /app/instance
USER app 
EXPOSE 8000 
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8000} 'app:create_app()'"]
