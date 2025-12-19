FROM gcc:latest

# Install dependencies for Crow (asio)
RUN apt-get update && apt-get install -y \
    libasio-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Download Crow header-only library (using a specific version for stability)
ADD https://github.com/CrowCpp/Crow/releases/download/v1.1.0/crow_all.h /usr/local/include/crow_all.h

COPY . /app

# Compile with pthread for Crow's multi-threading support
RUN g++ -o calcul_service main.cpp -lpthread

EXPOSE 8080

CMD ["./calcul_service"]
