import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import type { Product } from "./api";

export type Line = { product: number; name: string; price: string; quantity: number };

type Cart = { lines: Line[]; add: (product: Product) => void; change: (id: number, by: number) => void; clear: () => void };

const CartContext = createContext<Cart | null>(null);

export function CartProvider({ children }: { children: ReactNode }) {
  const [lines, setLines] = useState<Line[]>(() => JSON.parse(localStorage.getItem("cart") ?? "[]"));

  useEffect(() => localStorage.setItem("cart", JSON.stringify(lines)), [lines]);

  function change(id: number, by: number) {
    setLines((old) =>
      old.map((line) => (line.product === id ? { ...line, quantity: line.quantity + by } : line)).filter((line) => line.quantity > 0),
    );
  }

  function add(product: Product) {
    setLines((old) =>
      old.some((line) => line.product === product.id)
        ? old.map((line) => (line.product === product.id ? { ...line, quantity: line.quantity + 1 } : line))
        : [...old, { product: product.id, name: product.name, price: product.price, quantity: 1 }],
    );
  }

  return <CartContext value={{ lines, add, change, clear: () => setLines([]) }}>{children}</CartContext>;
}

export function useCart() {
  const cart = useContext(CartContext);
  if (!cart) throw new Error("useCart needs CartProvider");
  return cart;
}
