import { useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router";
import { api, type Product, type Review } from "./api";
import { useAuth } from "./auth";
import { useCart } from "./cart";

const stars = (rating: number) => "★".repeat(Math.round(rating)) + "☆".repeat(5 - Math.round(rating));

export default function ProductPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const { add } = useCart();
  const [product, setProduct] = useState<Product | null>(null);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [related, setRelated] = useState<Product[]>([]);
  const [rating, setRating] = useState<{ average: number | null; count: number }>({ average: null, count: 0 });
  const [wished, setWished] = useState(false);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    api.get<Product>(`/products/${id}/`).then((r) => setProduct(r.data));
    api.get<{ results: Review[] }>(`/products/${id}/reviews/`).then((r) => setReviews(r.data.results));
    api.get<Product[]>(`/products/${id}/related/`).then((r) => setRelated(r.data));
    api.get(`/products/${id}/rating/`).then((r) => setRating(r.data));
  }, [id, version]);

  async function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    await api.post(`/products/${id}/reviews/`, Object.fromEntries(new FormData(form)));
    form.reset();
    setVersion(version + 1);
  }

  async function wish() {
    await api({ method: wished ? "delete" : "put", url: `/wishlist/${id}/` });
    setWished(!wished);
  }

  if (!product) return <p>Yüklənir...</p>;
  return (
    <>
      <h1>{product.name}</h1>
      <p>
        <span className="stars">{rating.average ? stars(rating.average) : "☆☆☆☆☆"}</span> {rating.average?.toFixed(1)} ({rating.count} rəy)
      </p>
      <p><strong>{product.price} AZN</strong></p>
      <p className="row">
        <button onClick={() => add(product)}>Səbətə at</button>
        {user && <button onClick={wish}>{wished ? "♥ İstək siyahısındadır" : "♡ İstək siyahısına"}</button>}
      </p>

      <h2>Rəylər</h2>
      {reviews.map((review) => (
        <article key={review.id}>
          <strong>{review.user}</strong> <span className="stars">{stars(review.rating)}</span>
          <p>{review.text}</p>
        </article>
      ))}
      {user && (
        <form onSubmit={send}>
          <label>
            Ulduz
            <select name="rating" defaultValue="5">
              {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n}</option>)}
            </select>
          </label>
          <label>Rəyiniz<textarea name="text" rows={2} /></label>
          <button>Göndər</button>
        </form>
      )}

      {related.length > 0 && <h2>Oxşar məhsullar</h2>}
      <ul>
        {related.map((item) => (
          <li key={item.id}><Link to={`/product/${item.id}`}>{item.name}</Link><span>{item.price} AZN</span></li>
        ))}
      </ul>
    </>
  );
}
