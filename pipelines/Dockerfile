FROM python:3.14.11-slim-bookworm
WORKDIR /app/pipelines
ENV PATH="/app/pipelines/.venv/bin:$PATH"
RUN pip install --no-cache-dir uv==0.13.13
COPY pipelines/pyproject.toml pipelines/uv.lock pipelines/.python-version ./
RUN uv sync --locked --no-install-project
COPY pipelines/ ./
COPY db/ ../db/
RUN uv sync --locked
CMD ["mairie-pipeline", "--help"]
