# SkillLens web

Next.js App Router. See the [main README](../README.md) for setup.

- `app/(app)`: signed-in pages inside the sidebar layout
- `app/(auth)`: sign in and register
- `components`: one file per page, plus shared pieces in `ui.tsx`, `motion.tsx`, `progress.tsx`, `charts.tsx`, `brand.tsx` and `metro-map.tsx`
- `lib/city`: the 3D city. `layout.ts` decides where everything stands (no three.js, so it is tested), `scene.ts` draws it, `shots.ts` places the camera
- `components/city`: the city on the dashboard and sign-in pages. three.js loads only when a city is on the page, and a browser without WebGL gets the flat line map
- `lib/api.ts`: every request goes through here, which also keeps the session alive
- `public/runner.js`: runs learners' Python, JavaScript and SQL in a Web Worker
- `scripts/copy-assets.mjs`: copies sql.js and the PDF worker into `public/` before `dev` and `build`

Colours are tokens in `app/globals.css`, with a light and a dark value for each. Put `data-area="dsa"` (or another area) on an element and `tone` classes inside it take that area's colour.
