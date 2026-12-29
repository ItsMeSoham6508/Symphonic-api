# alpine linux ~
FROM python:3.12-alpine
WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip3 install -r requirements.txt
RUN apk add --no-cache ffmpeg

COPY . .

CMD uvicorn api_main:app --host=0.0.0.0
