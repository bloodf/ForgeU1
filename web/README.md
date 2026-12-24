# ForgeU1 website

The site uses Next.js App Router, TypeScript and Tailwind CSS v4. Run these commands from `web/` with Node.js 24 and pnpm installed.

```sh
pnpm install
pnpm dev
```

Edit guides in `../docs/` and `../docs/design/`. The site reads Markdown at build time and copies screenshots and images into the ignored `public/docs-assets/` directory before development and production builds. Restart the development server after changing the source files. Keep the navigation order and heading rules in `src/lib/docs.ts` aligned with `../scripts/build_docs_bundle.py`.

## Check a production build

```sh
pnpm lint
pnpm build
pnpm exec tsc --noEmit
python3 -B scripts/check-docs.py
```

The build needs network access for Google Fonts. It generates the homepage and 39 documentation pages. The documentation index is at `/docs`.

## Deploy to Vercel

Import the full Git repository. Select the Next.js framework preset and set **Root Directory** to `web`. Enable **Include source files outside of the Root Directory in the Build Step** so the build can read `../docs/`. Use `pnpm install --frozen-lockfile` and `pnpm build`. Leave the output directory at its Next.js default.

### Optional environment variables

- `GITHUB_TOKEN` — public-read fine-grained PAT to raise the GitHub API rate limit for `/api/device/firmware/*`.
- `PUBLIC_ORIGIN` — canonical origin used when building OTA callback URLs (defaults to `https://forgeu1.vercel.app`).
