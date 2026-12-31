FROM python:3.14-slim

WORKDIR /Dacite-MCP

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8001

CMD ["python", "app.py", "--http"]