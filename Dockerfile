FROM python:3.12-slim
WORKDIR /srv
COPY app ./app
RUN useradd --no-create-home appuser
USER appuser
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["python", "app/main.py"]
