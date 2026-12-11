# Build stage: install dependencies into a virtualenv (no root required)
FROM registry.access.redhat.com/hi/python:3.12-builder@sha256:c6d7f7aeae958db920ce44fa12de1569cff0a4c58e68875f6a0e4bdd473d7154 AS build
WORKDIR /opt/app-root/src
COPY --chown=65532:0 Pipfile Pipfile.lock ./
RUN python3.12 -m venv .venv && \
    .venv/bin/pip install -U pip setuptools pipenv && \
    VIRTUAL_ENV=/opt/app-root/src/.venv .venv/bin/pipenv install --deploy

# Runtime stage: distroless, non-root, no shell
FROM registry.access.redhat.com/hi/python:3.15.2-1796954696@sha256:678ae4991ad6792fea2eb75c15ff410f5b989052084244b2bc0ccb45575447dd
WORKDIR /opt/app-root/src
ENV PATH=/opt/app-root/src/.venv/bin:$PATH
COPY --from=build --chown=65532:0 /opt/app-root/src/.venv/ .venv/
COPY --chown=65532:0 summarizer.py prompt.txt ./
ENTRYPOINT ["python3", "summarizer.py"]
