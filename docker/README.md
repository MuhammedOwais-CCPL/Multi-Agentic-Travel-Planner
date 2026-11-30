# docker/

Supporting Docker assets that don't belong to a single service.

The per-service images live next to their code (`backend/Dockerfile`,
`frontend/Dockerfile`), and the orchestrating `docker-compose.yml` lives at the
repository root. This folder is reserved for shared Docker concerns added in
later sprints, for example:

- database init scripts,
- an Nginx reverse-proxy config,
- production compose overrides (`docker-compose.prod.yml`).
