FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /tests
RUN pip install --no-cache-dir selenium==4.25.0 pytest==8.3.3
COPY test_app.py .
ENV APP_URL=http://notes-app:5000
CMD ["pytest", "-v", "--junitxml=/reports/report.xml", "test_app.py"]
