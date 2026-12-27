import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router";
import { isAxiosError } from "axios";
import { api } from "./api";
import { useCart } from "./cart";

export default function CartPage() {
  const { lines, change, clear } = useCart();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  // Only for showing. The server counts the real total itself.
  const total = lines.reduce((sum, line) => sum + Number(line.price) * line.quantity, 0);

  async function order(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const address = new FormData(event.currentTarget).get("address");
    setSending(true);
    try {
      await api.post("/orders/", { address, items: lines.map(({ product, quantity }) => ({ product, quantity })) });
      clear();
      navigate("/orders");
    } catch (e) {
      setError(isAxiosError(e) ? String(e.response?.data?.items ?? "Sifariş alınmadı.") : "Sifariş alınmadı.");
    } finally {
      setSending(false);
    }
  }

  if (lines.length === 0) return <p>Səbət boşdur.</p>;
  return (
    <>
      <h1>Səbət</h1>
      {lines.map((line) => (
        <p className="row" key={line.product}>
          <strong>{line.name}</strong>
          <button aria-label="azalt" onClick={() => change(line.product, -1)}>−</button>
          {line.quantity}
          <button aria-label="artır" onClick={() => change(line.product, 1)}>+</button>
          <span>{(Number(line.price) * line.quantity).toFixed(2)} AZN</span>
        </p>
      ))}
      <p>Cəmi: <strong>{total.toFixed(2)} AZN</strong></p>
      <form onSubmit={order}>
        <label>Ünvan<input name="address" required /></label>
        {error && <p className="error">{error}</p>}
        <button disabled={sending}>Sifariş ver</button>
      </form>
    </>
  );
}
