import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test } from "vitest";
import CartPage from "./CartPage";
import { CartProvider } from "./cart";

const show = () =>
  render(
    <MemoryRouter>
      <CartProvider>
        <CartPage />
      </CartProvider>
    </MemoryRouter>,
  );

beforeEach(() => localStorage.clear());
afterEach(cleanup);

test("an empty cart says so", () => {
  show();
  expect(screen.getByText("Səbət boşdur.")).toBeDefined();
});

test("plus changes the count and the total", async () => {
  localStorage.setItem("cart", JSON.stringify([{ product: 1, name: "Alma", price: "2.50", quantity: 1 }]));
  show();
  await userEvent.click(screen.getByRole("button", { name: "artır" }));
  expect(screen.getByText("Cəmi:", { exact: false }).textContent).toBe("Cəmi: 5.00 AZN");
});
