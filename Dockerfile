FROM python:3.13-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1


COPY pyproject.toml README.md ./
COPY src ./src
COPY tests ./tests


RUN pip install --no-cache-dir .


RUN mkdir -p /app/data
VOLUME ["/app/data"]

CMD ["refparser", "run-daily"]
