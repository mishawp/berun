import vue from '@vitejs/plugin-vue';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: { '/api': process.env.BERUN_API_URL || 'http://127.0.0.1:8000' },
  },
});
