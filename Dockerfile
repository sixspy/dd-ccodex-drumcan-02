FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./backend
COPY frontend ./frontend
COPY fixtures ./fixtures
ENV DRUMCAN_DB=/data/drumcan.sqlite
ENV PYTHONPATH=/app/backend
EXPOSE 15311
CMD ["uvicorn", "drumcan.main:app", "--host", "0.0.0.0", "--port", "15311"]
