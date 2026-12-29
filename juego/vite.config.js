import { viteSingleFile } from 'vite-plugin-singlefile';
export default { base: './', assetsInclude: ['**/*.bin'], plugins: [viteSingleFile()], build: { minify: process.env.LEGIBLE ? false : 'oxc', target: 'es2022', assetsInlineLimit: 1e9, chunkSizeWarningLimit: 1e6, outDir: '../dist', emptyOutDir: true }, json: { stringify: true } };
