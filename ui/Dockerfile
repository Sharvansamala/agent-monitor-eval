FROM python:3.12-slim
RUN useradd -m -u 10001 viewer
WORKDIR /app
COPY server.py index.html ./
USER viewer
EXPOSE 8765
CMD ["python", "-u", "server.py"]
