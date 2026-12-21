import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

// Every navigation entry plus representative detail pages: each must render a heading and no error state.
const ROUTES = ["/", "/overview", "/ecosystem", "/atlas", "/graph", "/cross-sector", "/generation", "/generation?region=17", "/international", "/reactors", "/fuel-cycle",
  "/materials", "/facilities", "/organizations", "/industries", "/economy", "/medicine", "/industrial", "/science", "/isotopes", "/waste", "/waste-governance",
  "/environment", "/segments/decommissioning", "/supply-chain", "/technology", "/cyber", "/cyber-defense", "/physical-security", "/safety", "/radiation-protection",
  "/incidents", "/regulations", "/emergency", "/resilience", "/simulation", "/research", "/emerging-tech", "/academy", "/reports", "/data", "/assistant",
  "/assessment", "/account", "/admin", "/search?q=technetium", "/browse/security", "/browse/applications",
  "/reactors/pwr", "/fuel-cycle/mining-and-milling", "/materials/uranium-ore-concentrate", "/waste/spent-nuclear-fuel", "/isotopes/tc-99m", "/applications/pet-imaging",
  "/industries/221113", "/industries/621512", "/ecosystem/power-generation-utilities", "/facilities/light-water-power-plant", "/organizations/nrc",
  "/technology/reactor-protection-system", "/cyber/ransomware", "/cyber-defense/cyber-governance-program", "/safety/defense-in-depth",
  "/physical-security/graded-approach", "/emergency/emergency-planning-zones", "/resilience/grid-reliability-contribution", "/radiation-protection/time-distance-shielding",
  "/environment/lifecycle-emissions", "/waste-governance/consent-based-siting", "/regulations/10-cfr-53", "/regulations/10-cfr-73-54", "/incidents/browns-ferry-fire-1975",
  "/academy/introduction-to-the-nuclear-sector"];

for (const route of ROUTES) {
  test(`renders ${route}`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    const res = await page.goto(route);
    expect(res?.status()).toBe(200);
    await expect(page.locator("h1").first()).toBeVisible();
    await expect(page.getByText("Something went wrong")).toHaveCount(0);
    await expect(page.getByText("data service is not reachable")).toHaveCount(0);
    expect(errors, errors.join("\n")).toEqual([]);
  });
}

test("unknown records show a not-found page, not an error", async ({ page }) => {
  await page.goto("/isotopes/not-a-real-isotope");
  await expect(page.getByText(/not found|could not be found|doesn’t exist|does not exist/i).first()).toBeVisible();
});

for (const route of ["/", "/overview", "/generation", "/isotopes/tc-99m", "/reactors/pwr", "/cyber-defense", "/regulations/10-cfr-53", "/assessment", "/academy/introduction-to-the-nuclear-sector", "/data", "/atlas"]) {
  for (const theme of ["light", "dark"] as const) {
    test(`no serious accessibility violations on ${route} (${theme})`, async ({ page }) => {
      await page.addInitScript((t) => localStorage.setItem("atlas.theme", t), theme);
      await page.goto(route);
      await expect(page.locator("h1").first()).toBeVisible();
      await page.waitForTimeout(1200);                       // let charts and the map finish their first paint
      const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).exclude(".maplibregl-map").exclude("[data-nextjs-dev-overlay]").exclude("nextjs-portal").analyze();
      const serious = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      expect(serious.map((v) => `${v.id}: ${v.nodes.length} × ${v.nodes[0]?.html.slice(0, 160)}`)).toEqual([]);
    });
  }
}
