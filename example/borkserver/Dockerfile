FROM python:3.12-alpine

RUN apk add --no-cache netcat-openbsd
RUN adduser -D python

WORKDIR /app
COPY . .
RUN chown -R python:python /app

USER python

CMD ["python", "main.py"]
