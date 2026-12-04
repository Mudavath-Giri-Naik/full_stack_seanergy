import {defineConfig} from '@playwright/test';
export default defineConfig({testDir:'./tests',use:{baseURL:process.env.DAY14_FRONTEND_ORIGIN || 'http://localhost:5173'},workers:1});
