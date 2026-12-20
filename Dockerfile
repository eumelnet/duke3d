FROM python:3.12-alpine AS build
WORKDIR /app
COPY build.py index.html ./
RUN python build.py

FROM nginxinc/nginx-unprivileged:stable-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 8080
