FROM ghcr.io/astral-sh/uv:python3.12-bookworm

RUN apt-get update && apt-get install -y git

RUN apt-get install -y libxcb-cursor0

RUN apt install -y qt6-base-dev && apt-get install -y libxcb-cursor-dev

WORKDIR /ui

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_NO_DEV=1
ENV UV_TOOL_BIN_DIR=/usr/local/bin
ENV PYTHONUNBUFFERED=1
ENV PYQTGRAPH_QT_LIB=PySide6

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock,relabel=shared \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml,relabel=shared \
    uv sync --locked --no-install-project

COPY . /ui

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

ENV PATH=.venv/bin:$PATH

ENTRYPOINT []

CMD ["uv", "run", "main.py"]

