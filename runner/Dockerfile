FROM python:3.12-slim
RUN pip install --no-cache-dir pytest==8.3.5
WORKDIR /opt/codeops
COPY sandbox_entry.py test_acceptance.py ./
ENV PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
USER 65532:65532
ENTRYPOINT ["python", "/opt/codeops/sandbox_entry.py"]
