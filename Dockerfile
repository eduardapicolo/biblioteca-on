FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir "fastapi>=0.115" "uvicorn>=0.30"
COPY src ./src

RUN mkdir /data
ENV BIBLIOTECA_DB=/data/biblioteca.db
ENV BIBLIOTECA_CANAL=email
VOLUME /data
EXPOSE 8000

CMD ["uvicorn", "biblioteca.api.app:criar_app", "--factory", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
