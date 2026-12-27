import { useEffect, useState } from "react";
import { api, type Order } from "./api";

export default function Orders() {
  const [orders, setOrders] = useState<Order[] | null>(null);

  useEffect(() => {
    api.get<{ results: Order[] }>("/orders/").then((r) => setOrders(r.data.results));
  }, []);

  if (!orders) return <p>Yüklənir...</p>;
  return (
    <>
      <h1>Sifarişlərim</h1>
      {orders.map((order) => (
        <article key={order.id}>
          <strong>#{order.id}</strong> · {order.status_name} · {order.total} AZN
          <p>{order.items.map((item) => `${item.name} × ${item.quantity}`).join(", ")}</p>
        </article>
      ))}
    </>
  );
}
