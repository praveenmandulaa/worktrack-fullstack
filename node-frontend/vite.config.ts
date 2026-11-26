import { defineConfig } from 'vite';
const proxy = { '/api': { target: 'http://localhost:3000', changeOrigin: true, rewrite: (path: string) => path.replace(/^\/api/, '') } };
export default defineConfig({server:{host:'localhost',port:5174,strictPort:true,proxy},preview:{host:'localhost',port:5174,strictPort:true,proxy}});
