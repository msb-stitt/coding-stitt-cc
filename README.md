# coding-stitt-cc

What [coding.stitt.cc](https://coding.stitt.cc/) serves, and how it is deployed. It is the
Cloudflare Pages project `coding-stitt-cc`, its figures and videos in the R2 bucket
`coding-stitt-cc-media`.

## What is where

- **The branch `site`** holds the books. Each book owns one folder, such as `ftc-lessons-java/`,
  and its own release workflow commits to it there with a deploy key. A book keeps its own
  `_redirects`, `_routes.json` and `_headers` in its folder.
- **`main`** holds what the books share: the welcome page, the 404 page and its picture in
  `site-root/`, the Function in `functions/` that serves media from R2, `wrangler.sh` and its
  lock, and `codingsite.combine`, which makes the site Pages serves from `site` and `site-root/`.
- **`.github/workflows/deploy.yml`** deploys it. `site`'s own workflow calls it on each push:

  ```yaml
  name: deploy
  on:
    push:
      branches: [site]
  jobs:
    deploy:
      uses: msb-stitt/coding-stitt-cc/.github/workflows/deploy.yml@main
      secrets: inherit
  ```

  The secret `CLOUDFLARE_API_TOKEN` deploys. The variable `PAGES_BRANCH` set to `main` deploys to
  coding.stitt.cc; unset, a push deploys a preview.

`site-root/not-found.png` is drawn by `cloudflare/not_found.py` in
[ftc31459-26-27-biobuzz](https://github.com/msb-stitt/ftc31459-26-27-biobuzz), at `aba822c9`.

## Checking it

`ninja check` runs ruff, mypy and the tests. To see the site as Pages will serve it, from a
checkout of `site` in `site/`:

```sh
npm ci
uv run python -m codingsite.combine --site site --out stage
./wrangler.sh pages dev
```

`wrangler.sh` takes the API token from `CLOUDFLARE_API_TOKEN`, or on a Mac from the login
Keychain, and keeps wrangler's own files in `.state/` here.
