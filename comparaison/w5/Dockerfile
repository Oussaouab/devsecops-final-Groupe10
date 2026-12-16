FROM maven:3.9.13-eclipse-temurin-8-noble@sha256:2f03e56f9b170eedbb03af53815f526845962673fda1515371a7550f30b007ea AS build

WORKDIR /app
COPY pom.xml ./
COPY src/ ./src/
RUN mvn -B clean package

FROM eclipse-temurin:8-jre-noble@sha256:86c21c69168641d5e17fe7b085ba308287437d7391275e3ba5f1b240909a7643

WORKDIR /app
COPY --from=build /app/target/vulnado-0.0.1-SNAPSHOT.jar ./vulnado.jar
USER 1000:1000
EXPOSE 8080
CMD ["java", "-jar", "vulnado.jar"]
