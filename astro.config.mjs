import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://hongmingfang.fr',
  output: 'static',
  build: {
    format: 'directory',
  },
});
