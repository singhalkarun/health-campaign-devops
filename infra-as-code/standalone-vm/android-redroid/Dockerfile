# ws-scrcpy (github.com/NetrisTV/ws-scrcpy): Android screen in a browser.
FROM node:18-bookworm AS build
RUN apt-get update && apt-get install -y --no-install-recommends git python3 make g++ && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 https://github.com/NetrisTV/ws-scrcpy.git /src
WORKDIR /src
RUN npm install && npm run dist
WORKDIR /src/dist
RUN npm install --omit=dev

FROM node:18-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends adb && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/dist /app
WORKDIR /app
ENV ADB_TARGET=127.0.0.1:5555
CMD ["sh","-c","adb start-server; (while true; do adb connect $ADB_TARGET >/dev/null 2>&1; sleep 15; done) & exec node index.js"]
