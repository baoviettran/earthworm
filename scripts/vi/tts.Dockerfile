FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "piper-tts>=1.3,<2"
WORKDIR /work
COPY gen_audio.py /work/gen_audio.py
ENTRYPOINT ["python", "/work/gen_audio.py"]
