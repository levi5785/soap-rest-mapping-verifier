FROM python:3.11-slim
WORKDIR /app
COPY . .
ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1
RUN python3 -m soap_rest_mapping_verifier.cli --help > /dev/null
ENTRYPOINT ["python3", "-m", "soap_rest_mapping_verifier.cli"]
CMD ["audit"]
