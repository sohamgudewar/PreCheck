import { test, expect } from "@playwright/test";

test("citizen-first Rahul demo reaches simulated timeline", async ({ page }) => {
  await page.addInitScript(() => localStorage.clear());
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Find the rejection before the application leaves your hands." })).toBeVisible();
  await page.getByRole("button", { name: "Check Rahul’s application" }).click();
  await expect(page.getByText("Rahul Patil", { exact: true })).toBeVisible();
  await expect(page.getByText("Maharashtra · Fictional demo student")).toBeVisible();
  await page.getByRole("button", { name: "Review Rahul’s scholarship application" }).click();
  await page.getByRole("button", { name: "See required documents" }).click();
  await expect(page.getByRole("heading", { name: "What Rahul needs" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Income certificate" })).toBeVisible();
  await page.getByRole("button", { name: "Run PreCheck" }).click();
  await expect(page.getByRole("heading", { name: "3 things need your attention" })).toBeVisible();
  await expect(page.getByText("Readiness score 58%", { exact: false })).toBeVisible();
  await page.getByRole("button", { name: "Try blocked submission" }).click();
  await expect(page.getByText("Server rejected submission:", { exact: false })).toBeVisible();

  const nameIssue = page.locator("details").filter({ hasText: "Your name does not match across documents" });
  await nameIssue.locator("summary").click();
  await expect(nameIssue.getByRole("heading", { name: "Why did PreCheck flag this?" })).toBeVisible();
  await nameIssue.getByRole("button", { name: "Fix name with demo document" }).click();
  await expect(page.getByText("Corrected demo document added.")).toBeVisible();
  const certificateIssue = page.locator("details").filter({ hasText: "Your income certificate is no longer valid" });
  await certificateIssue.locator("summary").click();
  await certificateIssue.getByRole("button", { name: "Replace expired certificate" }).click();
  await expect(page.getByText("Updated certificate added.")).toBeVisible();
  const missingIssue = page.locator("details").filter({ hasText: "A required document is missing" });
  await missingIssue.locator("summary").click();
  await missingIssue.getByRole("button", { name: "Add missing demo document" }).click();
  const bankIssue = page.locator("details").filter({ hasText: "Your bank account name needs checking" });
  await bankIssue.locator("summary").click();
  await bankIssue.getByRole("button", { name: "Use matching bank proof" }).click();

  await page.getByRole("button", { name: "Run PreCheck again" }).click();
  await expect(page.getByRole("heading", { name: "Ready to submit" })).toBeVisible();
  await expect(page.getByText("All mandatory PreCheck checks have passed.")).toBeVisible();
  await page.getByRole("button", { name: "Continue to simulated submission" }).click();
  await expect(page.getByRole("heading", { name: "Application timeline" })).toBeVisible();
  await expect(page.getByText("Demo processing complete", { exact: true })).toBeVisible();
});

for (const viewport of [{ width: 360, height: 800 }, { width: 390, height: 844 }, { width: 412, height: 915 }]) {
  test(`landing has no horizontal overflow at ${viewport.width}x${viewport.height}`, async ({ page }) => {
    await page.setViewportSize(viewport);
    await page.goto("/");
    const sizes = await page.evaluate(() => ({ scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth }));
    expect(sizes.scroll).toBeLessThanOrEqual(sizes.client);
    await expect(page.getByRole("button", { name: "Check Rahul’s application" })).toBeVisible();
  });
}

test("complete journey exposes Marathi language mode", async ({ page }) => {
  await page.addInitScript(() => localStorage.clear());
  await page.goto("/");
  await page.getByRole("button", { name: "मराठी" }).click();
  await expect(page.getByRole("heading", { name: "अर्ज पाठवण्यापूर्वीच संभाव्य नकाराचे कारण शोधा." })).toBeVisible();
  await page.getByRole("button", { name: "राहुलचा अर्ज तपासा" }).click();
  await expect(page.getByRole("heading", { name: "राहुल महाडीबीटी मॅट्रिकोत्तर शिष्यवृत्ती अर्जाची तयारी करत आहे." })).toBeVisible();
  await page.getByRole("button", { name: "राहुलचा शिष्यवृत्ती अर्ज तपासा" }).click();
  await expect(page.getByRole("heading", { name: "प्रकाशित मूलभूत पात्रता तपासा" })).toBeVisible();
});

test("farmer subsidy journey blocks, fixes and reaches ready", async ({ page }) => {
  await page.addInitScript(() => localStorage.clear());
  await page.goto("/");
  await page.getByRole("button", { name: "Check Sunita’s subsidy application" }).click();
  await expect(page.getByText("Sunita Jadhav", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Review Sunita’s subsidy application" }).click();
  await page.getByRole("button", { name: "See required documents" }).click();
  await expect(page.getByRole("heading", { name: "7/12 land extract" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Equipment testing certificate" })).toBeVisible();
  await page.getByRole("button", { name: "Run PreCheck" }).click();
  await expect(page.getByRole("heading", { name: "3 things need your attention" })).toBeVisible();
  await expect(page.getByText("Readiness score 58%", { exact: false })).toBeVisible();
  await page.getByRole("button", { name: "Try blocked submission" }).click();
  await expect(page.getByText("Server rejected submission:", { exact: false })).toBeVisible();

  const landIssue = page.locator("details").filter({ hasText: "The Aadhaar and 7/12 names do not match" });
  await landIssue.locator("summary").click();
  await landIssue.getByRole("button", { name: "Use a current matching 7/12" }).click();

  const missingIssue = page.locator("details").filter({ hasText: "A required document is missing" });
  await missingIssue.locator("summary").click();
  await missingIssue.getByRole("button", { name: "Add missing demo document" }).click();

  const bankIssue = page.locator("details").filter({ hasText: "Your bank account name needs checking" });
  await bankIssue.locator("summary").click();
  await bankIssue.getByRole("button", { name: "Use matching bank proof" }).click();

  await page.getByRole("button", { name: "Run PreCheck again" }).click();
  await expect(page.getByRole("heading", { name: "Ready to submit" })).toBeVisible();
  await expect(page.getByText("Readiness score 100%", { exact: false })).toBeVisible();
});
