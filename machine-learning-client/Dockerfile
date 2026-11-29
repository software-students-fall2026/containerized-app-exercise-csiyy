FROM python:3.10-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY Pipfile Pipfile.lock ./
RUN pip install --no-cache-dir pipenv && pipenv install --system --deploy

COPY color_detection.py color_naming.py process_image.py worker.py ./

CMD ["python", "worker.py"]
