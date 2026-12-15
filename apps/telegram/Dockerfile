FROM python:3.12-slim
WORKDIR /app
COPY apps/telegram/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY apps/telegram/bot.py ./bot.py
CMD ["python","bot.py"]
