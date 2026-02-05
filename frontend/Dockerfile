# Stage 1: Build
FROM node:22-slim AS build

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source and build
COPY . .
# Note: VITE_API_URL should be provided as a build arg or set in env during build
# For production, we usually bake in the API URL or use a runtime config trick.
# Here we'll assume it's set via environment during build.
RUN npm run build

# Stage 2: Serve
FROM nginx:stable-alpine

# Copy build files from Stage 1
COPY --from=build /app/dist /usr/share/nginx/html

# Copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
