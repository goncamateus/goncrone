FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
RUN pip install --no-cache-dir aiohttp==3.14.5 pymavlink==2.4.50
WORKDIR /app
CMD ["python3", "-u", "ponte.py"]
