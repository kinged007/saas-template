import { expect, type Page } from "playwright/test";

import { test } from "./fixtures";
import { IDENTITY, mockApi } from "./mock-api";

/**
 * i18n setup (#1957): the active locale follows saved user locale → workspace
 * default → browser → `en`, `<html lang dir>` follow it, and a change applies
 * without a page reload. Every API call is mocked.
 */
const html = (page: Page) => page.locator("html");
const PSEUDO_TITLE = /^\[Þáĝé ñöţ ƒöûñð~+\]$/;

test.describe("i18n", () => {
  test("English is the default and sets lang and dir", async ({ page }) => {
    await mockApi(page, { signedIn: true });
    await page.goto("/no-such-page");
    await expect(page.getByText("Page not found")).toBeVisible();
    await expect(html(page)).toHaveAttribute("lang", "en");
    await expect(html(page)).toHaveAttribute("dir", "ltr");
  });

  test("a saved user locale selects the pseudo-locale", async ({ page }) => {
    await mockApi(page, {
      signedIn: true,
      identity: { ...IDENTITY, profile: { ...IDENTITY.profile!, locale: "en-XA" } },
    });
    await page.goto("/no-such-page");
    await expect(page.getByText(PSEUDO_TITLE)).toBeVisible();
    await expect(html(page)).toHaveAttribute("lang", "en-XA");
  });

  test("the user locale wins over the workspace default", async ({ page }) => {
    await mockApi(page, {
      signedIn: true,
      identity: {
        ...IDENTITY,
        profile: { ...IDENTITY.profile!, locale: "en" },
        workspaces: [{ ...IDENTITY.workspaces[0], default_locale: "en-XA" }],
      },
    });
    await page.goto("/no-such-page");
    await expect(page.getByText("Page not found")).toBeVisible();
    await expect(html(page)).toHaveAttribute("lang", "en");
  });

  test("switching to a workspace with another default re-renders without a reload", async ({
    page,
  }) => {
    await mockApi(page, {
      signedIn: true,
      identity: {
        ...IDENTITY,
        single_workspace: false,
        workspaces: [
          { id: "ws-1", name: "Acme Corp", slug: "acme-corp", role: "owner" },
          { id: "ws-2", name: "Beta Corp", slug: "beta-corp", role: "owner", default_locale: "en-XA" },
        ],
      },
    });
    await page.goto("/");
    await expect(html(page)).toHaveAttribute("lang", "en");
    await page.evaluate(() => ((window as unknown as { __noReload: boolean }).__noReload = true));

    const trigger = page.locator('[data-sidebar="header"]').getByRole("combobox");
    await trigger.click();
    await page.getByRole("option", { name: /Beta Corp/ }).click();

    await expect(html(page)).toHaveAttribute("lang", "en-XA");
    expect(await page.evaluate(() => (window as unknown as { __noReload?: boolean }).__noReload)).toBe(
      true,
    );
  });

  test.describe("browser language", () => {
    test.use({ locale: "en-XA" });

    test("applies when neither user nor workspace has a locale", async ({ page }) => {
      await mockApi(page, { signedIn: true });
      await page.goto("/no-such-page");
      await expect(page.getByText(PSEUDO_TITLE)).toBeVisible();
    });
  });
});
