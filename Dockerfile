# Dockerfile - 3D Slicer avec Plugin M1
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV DISPLAY=""
ENV QT_QPA_PLATFORM="offscreen"

LABEL maintainer="Your Name"
LABEL description="3D Slicer with M1 plugin"

# Dépendances système
RUN apt-get update && apt-get install -y \
    wget curl git \
    python3 python3-pip \
    libgl1 libxrender1 libxkbcommon-x11-0 \
    libdbus-1-3 libfontconfig1 libfreetype6 \
    libharfbuzz0b libxcb-xfixes0 libxcb-shape0 \
    ca-certificates \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Dépendances Python
RUN python3 -m pip install --no-cache-dir \
    TotalSegmentator \
    nibabel \
    numpy \
    scipy

# Créer les répertoires
RUN mkdir -p /opt /workspace /opt/plugins

# Télécharger 3D Slicer (version Linux)
# Utiliser wget avec vérification et meilleure gestion des erreurs
RUN cd /tmp && \
    echo "🔄 Téléchargement de Slicer 5.10.0..." && \
    wget --progress=dot:mega --timeout=60 -O slicer.tar.gz \
    "https://github.com/Slicer/Slicer/releases/download/v5.10.0/Slicer-5.10.0-linux-amd64.tar.gz" 2>&1 | grep -v "^--" && \
    FILE_SIZE=$(stat -f%z slicer.tar.gz 2>/dev/null || stat -c%s slicer.tar.gz) && \
    echo "✓ Taille du fichier: $FILE_SIZE bytes" && \
    if [ "$FILE_SIZE" -lt 100000000 ]; then \
        echo "✗ Erreur: fichier trop petit (possiblement une redirection HTML)"; \
        exit 1; \
    fi && \
    echo "📦 Extraction..." && \
    tar -xzf slicer.tar.gz -C /opt && \
    ls -la /opt/ && \
    rm slicer.tar.gz && \
    echo "✓ Slicer installé avec succès"

# Copier le plugin M1
COPY ./M1_percisio /opt/plugins/M1_percisio

# Vérifier que le plugin est présent
RUN ls -la /opt/plugins/M1_percisio/ || (echo "❌ Plugin non trouvé!" && exit 1)

# Copier le script de test
COPY ./test_m1.py /workspace/test_m1.py

# Rendre le script exécutable
RUN chmod +x /workspace/test_m1.py

# Définir le répertoire de travail
WORKDIR /workspace

# Point d'entrée
ENTRYPOINT ["/opt/Slicer-5.10.0-linux-amd64/bin/Slicer"]
CMD ["--headless", "--python-script", "/workspace/test_m1.py"]