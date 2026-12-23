import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { chmod, readdir, stat } from 'node:fs/promises'
import { resolve, join } from 'node:path'

async function readable(p: string) {
  const s = await stat(p)
  await chmod(p, s.mode | (s.isDirectory() ? 0o055 : 0o044))
  if (s.isDirectory()) for (const n of await readdir(p)) await readable(join(p, n))
}

export default defineConfig({
  plugins: [react(), { name: 'public-output-permissions', apply: 'build', async writeBundle(options) { if (options.dir) await readable(resolve(options.dir)) } }],
  build: { rollupOptions: { input: { main: 'index.html', mobility: 'prediction-lab/index.html', agent: 'mobility-agent/index.html' } } },
  css: {
    postcss: './postcss.config.cjs',
  },
})
