FROM rockylinux:9.8

RUN dnf -y update && \
    dnf -y install curl python3 python3-pip && \
    dnf clean all

RUN curl -fsSL https://ollama.com/install.sh | sh

RUN pip3 install fastapi uvicorn requests

COPY app/main.py /app/main.py
COPY docker/Modelfile /app/Modelfile
COPY exaone-depression-q4.gguf /app/exaone-depression-q4.gguf

WORKDIR /app

CMD ollama serve & \
    sleep 5 && \
    ollama create depression-bot -f /app/Modelfile && \
    uvicorn main:app --host 0.0.0.0 --port 8000
