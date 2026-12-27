import { defineConfig } from "@playwright/test";

const python = process.env.PYTHON ?? "python";
const database = { SQLITE_PATH: "e2e.sqlite3" };
const user = `from django.contrib.auth.models import User; User.objects.filter(username='aysel').exists() or User.objects.create_user('aysel', password='Qara-Pisik-2026')`;

export default defineConfig({
  testDir: "./e2e",
  use: { baseURL: "http://localhost:5174", screenshot: "only-on-failure" },
  // Playwright starts both servers, with a database of their own.
  webServer: [
    {
      command: `${python} manage.py migrate -v0 && ${python} manage.py seed && ${python} manage.py shell -c "${user}" && ${python} manage.py runserver 8001 --noreload`,
      cwd: "..",
      env: { ...database, CORS_ALLOWED_ORIGINS: "http://localhost:5174" },
      url: "http://127.0.0.1:8001/api/products/",
    },
    {
      command: "npx vite --port 5174 --strictPort",
      env: { VITE_API_URL: "http://127.0.0.1:8001/api" },
      url: "http://localhost:5174",
    },
  ],
});
