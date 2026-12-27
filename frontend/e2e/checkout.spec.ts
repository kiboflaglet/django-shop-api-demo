import { expect, test } from "@playwright/test";

test("a customer logs in and orders an apple", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("İstifadəçi adı").fill("aysel");
  await page.getByLabel("Parol").fill("Qara-Pisik-2026");
  await page.getByRole("button", { name: "Daxil ol" }).click();
  await expect(page.getByRole("heading", { name: "Salam, aysel" })).toBeVisible();

  await page.getByRole("link", { name: "Mağaza" }).click();
  await page.getByRole("link", { name: "Alma", exact: true }).click();
  await page.getByRole("button", { name: "Səbətə at" }).click();
  await page.getByRole("link", { name: "Səbət (1)" }).click();
  await page.getByLabel("Ünvan").fill("Bakı");
  await page.getByRole("button", { name: "Sifariş ver" }).click();

  await expect(page.getByRole("heading", { name: "Sifarişlərim" })).toBeVisible();
  await expect(page.getByText("Alma × 1").first()).toBeVisible();
});
