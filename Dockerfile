# Static single-page app: nginx serves one self-contained index.html.
# No build step, no backend, no database, no secrets.
FROM nginx:1.27-alpine

# Replace the distro default site with our config (gzip + SPA fallback).
RUN rm -f /etc/nginx/conf.d/default.conf
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Ship only the app. Never copy sref-watcher.py (local dev git-watcher).
COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80

# Probe nginx on :80 so a dead public ingress is also caught.
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget --spider -q http://127.0.0.1/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
