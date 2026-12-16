FROM maven:3.9.13-eclipse-temurin-8-noble AS build

WORKDIR /app
COPY pom.xml ./
COPY src/ ./src/
RUN mvn -B clean package

FROM eclipse-temurin:8-jre-noble

WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends cowsay \
    && test -x /usr/games/cowsay \
    && rm -rf /var/lib/apt/lists/*

COPY --from=build /app/target/vulnado-0.0.1-SNAPSHOT.jar ./vulnado.jar
EXPOSE 8080
CMD ["java", "-jar", "vulnado.jar"]
