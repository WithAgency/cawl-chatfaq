FROM modelw/base:2026.10

# Keep front/ as the sole Admin within the base image's writable /code tree.
RUN mkdir -p /code/front /code/widget
COPY --chown=user widget/package.json widget/pnpm-lock.yaml widget/pnpm-workspace.yaml /code/widget/
COPY --chown=user front/package.json front/pnpm-lock.yaml front/pnpm-workspace.yaml /code/front/

WORKDIR /code/widget
RUN CI=true corepack pnpm install --frozen-lockfile --ignore-scripts
COPY --chown=user widget/ ./
RUN corepack pnpm run package

WORKDIR /code/front
RUN CI=true corepack pnpm install --frozen-lockfile --ignore-scripts
COPY --chown=user front/ ./
RUN corepack pnpm run test
RUN modelw-docker build

CMD ["modelw-docker", "serve"]
