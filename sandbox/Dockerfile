FROM python:3.12-slim
RUN pip install --no-cache-dir pytest==8.4.2 && useradd -m -u 10001 dev && mkdir /work && chown dev:dev /work
USER dev
WORKDIR /work
ENV PYTHONDONTWRITEBYTECODE=1
