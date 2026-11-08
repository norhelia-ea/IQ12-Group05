import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir:"./live-validation", workers:1, timeout:180000,
  use:{baseURL:"http://127.0.0.1:8000",channel:"chrome",headless:true,viewport:{width:1440,height:1000}},
  reporter:[["list"]], outputDir:"test-results/live-validation",
});
