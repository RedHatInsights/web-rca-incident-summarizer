# Build stage: install dependencies into a virtualenv (no root required)
FROM registry.access.redhat.com/hi/python:3.12-builder@sha256:ad1d0d6e707e674b5c85c0f0e2523dda96eddd6a495058282b4cc943b99c850e AS build
WORKDIR /opt/app-root/src
COPY --chown=65532:0 Pipfile Pipfile.lock ./
RUN python3.12 -m venv .venv && \
    .venv/bin/pip install -U pip setuptools pipenv && \
    VIRTUAL_ENV=/opt/app-root/src/.venv .venv/bin/pipenv install --deploy

# Runtime stage: distroless, non-root, no shell
FROM registry.access.redhat.com/hi/python:3.12@sha256:076d2dcf3780943c8e5fe7cb5afacf06b7cf67144ee1c43cf724913c0274af7e
WORKDIR /opt/app-root/src
ENV PATH=/opt/app-root/src/.venv/bin:$PATH
COPY --from=build --chown=65532:0 /opt/app-root/src/.venv/ .venv/
COPY --chown=65532:0 summarizer.py prompt.txt ./
ENTRYPOINT ["python3", "summarizer.py"]
