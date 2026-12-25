import { expect, test } from "@playwright/test";

test.describe("Kestrel Goods storefront core flows", () => {
  test("homepage loads categories and featured products", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { name: /Gear engineered/i })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Shop by Category" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Featured Gear" })).toBeVisible();
    await expect(page.getByText("Bags & Packs").first()).toBeVisible();
  });

  test("customer can browse, add to cart, sign in, and place a simulated order", async ({ page }) => {
    await page.goto("/products?category=drinkware");
    await expect(page.getByRole("heading", { name: "Drinkware" })).toBeVisible();

    await page.getByText("Alpine 32oz Wide-Mouth Flask").first().click();
    await expect(page.getByTestId("product-price")).toBeVisible();
    await page.getByTestId("add-to-cart-button").click();

    await expect(page.getByLabel("Shopping cart")).toBeVisible();
    await page.getByRole("link", { name: "View Cart" }).click();
    await expect(page.getByRole("heading", { name: "Shopping Cart" })).toBeVisible();

    await page.getByRole("link", { name: "Proceed to Checkout" }).click();
    await expect(page).toHaveURL(/\/login/);

    await page.getByLabel("Email Address").fill("sam.chen@kestrelgoods.example");
    await page.getByLabel("Password").fill("CustomerPass123!");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/\/checkout/);
    await page.getByTestId("place-order-button").click();

    await expect(page).toHaveURL(/\/orders\/.*\/confirmation/);
    await expect(page.getByRole("heading", { name: "Order Confirmed!" })).toBeVisible();
  });

  test("admin can sign in and inspect dashboard overview", async ({ page }) => {
    await page.goto("/login?next=/admin");
    await page.getByLabel("Email Address").fill("admin@kestrelgoods.example");
    await page.getByLabel("Password").fill("AdminPass123!");
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL(/\/admin/);
    await expect(page.getByRole("heading", { name: "Dashboard Overview" })).toBeVisible();
    await expect(page.getByText("Revenue (Paid+)")).toBeVisible();
  });
});
