# Tools to build Chromium. The checkout is mounted at /work; Chromium brings its own compiler and system libraries.
# The lib packages are for its programs that run during the build: they need the same ones as the browser.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash bzip2 ca-certificates curl file git gperf lsb-release patch pkg-config procps python3 xz-utils zip \
    libasound2 libatk-bridge2.0-0 libatomic1 libdbus-1-3 libgbm1 libglib2.0-0 libnss3 libx11-6 libxcomposite1 libxdamage1 libxext6 libxfixes3 \
    libxkbcommon0 libxrandr2 \
 && rm -rf /var/lib/apt/lists/*
ENV DEPOT_TOOLS_UPDATE=0
WORKDIR /work/src
