import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  build: { rollupOptions: { input: { main: 'index.html', mobility: 'prediction-lab/index.html' } } },
  css: {
    postcss: './postcss.config.cjs',
  },
})
