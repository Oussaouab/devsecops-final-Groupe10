FROM maven:3.9.13-eclipse-temurin-8-noble@sha256:2f03e56f9b170eedbb03af53815f526845962673fda1515371a7550f30b007ea AS build

WORKDIR /app
COPY pom.xml ./
COPY src/ ./src/
RUN mvn -B clean package

FROM eclipse-temurin:8-jre-noble@sha256:0b48f7663ab10829210ecbf6352e0121ac17cf74bcf5ff86c7b2a7195258dd9e AS runtime

WORKDIR /app
RUN command -v wget
USER 1000:1000
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=4s --start-period=30s --retries=3 \
  CMD ["wget", "--no-proxy", "--quiet", "--output-document=/dev/null", "--timeout=3", "--tries=1", "--max-redirect=0", "http://127.0.0.1:8080/cowsay"]
CMD ["java", "-jar", "vulnado.jar"]

FROM runtime AS ci
COPY --chmod=0444 target/vulnado-0.0.1-SNAPSHOT.jar ./vulnado.jar

FROM runtime AS standalone
COPY --from=build --chmod=0444 /app/target/vulnado-0.0.1-SNAPSHOT.jar ./vulnado.jar
