# Usa uma imagem oficial do Python, versão enxuta (slim)
FROM python:3.12-slim

# Define que a saída do Python não fique presa no buffer (útil para ver logs no Docker)
ENV PYTHONUNBUFFERED=1

# Define a pasta de trabalho dentro do contêiner
WORKDIR /app

# Copia o arquivo de dependências para dentro do contêiner
COPY requirements.txt /app/

# Instala as dependências listadas
RUN pip install --no-cache-dir -r requirements.txt

# Copia o resto do código da sua máquina para dentro do contêiner
COPY . /app/