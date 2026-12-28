FROM python:3.12-alpine AS builder
WORKDIR /build
COPY server.py .
RUN python -m py_compile server.py

FROM python:3.12-alpine
ARG APP_VERSION=dev
LABEL org.bstu.course="RSIOT" org.bstu.variant="10" org.bstu.slug="241337-v10"
ENV APP_VERSION=${APP_VERSION} PORT=8090 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN adduser -D -u 10001 app
WORKDIR /app
COPY --from=builder /build/server.py .
USER 10001
EXPOSE 8090
CMD ["python", "server.py"]
