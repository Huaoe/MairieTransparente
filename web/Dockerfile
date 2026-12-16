FROM node:26.15.0-bookworm-slim
WORKDIR /app/web
ENV NEXT_TELEMETRY_DISABLED=1
RUN chown node:node /app/web
USER node
COPY --chown=node:node web/package.json web/package-lock.json ./
RUN npm ci
COPY --chown=node:node web/ ./
COPY db/schema-version ../db/schema-version
RUN npm run build
CMD ["npm", "start"]
