# The release image: built by the pipeline from a clean checkout, tagged with the commit's SHA.
FROM python:3.12-slim

WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY artifacts/model.joblib artifacts/threshold.json artifacts/

# Run as an ordinary user, never root.
RUN useradd --create-home --uid 10001 qcare
USER qcare

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
