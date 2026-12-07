# website

Static site for this study (Vite and TypeScript, no framework). `build/project_data.py` writes `public/data.json` from claims.json and the validated results; `build/check_projection.py` checks the projection back against them; `tools/check_export.py <export.json>` checks a downloaded export.

- Install: `npm ci`
- Build: `npm run build` (writes `dist/`)
- Check: `npm run check`
- Preview: `npm run preview` (127.0.0.1 only)
- Base path: `SITE_BASE` (default `./`)
- QA: `cd ../../toolkit/qa && node qa.mjs <package_dir>`
