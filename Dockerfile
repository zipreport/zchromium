# Tools to build Chromium. The checkout is mounted at /work; Chromium brings its own compiler and system libraries.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash bzip2 ca-certificates curl file git gperf lsb-release patch pkg-config procps python3 xz-utils zip \
    libglib2.0-0 libnss3 libx11-6 libxext6 \
 && rm -rf /var/lib/apt/lists/*
ENV DEPOT_TOOLS_UPDATE=0
WORKDIR /work/src
