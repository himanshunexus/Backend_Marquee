FROM eclipse-temurin:25-jdk

WORKDIR /app

COPY src ./src

RUN mkdir -p out storage
RUN javac -d out src/Main.java

ENV PORT=8080
ENV STORAGE_DIR=/app/storage

EXPOSE 8080

CMD ["java", "-cp", "out", "Main"]
