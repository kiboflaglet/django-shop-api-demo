import { useEffect, useState } from "react";
import { Link } from "react-router";
import { api, type Page, type Product } from "./api";

export default function Shop() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState<Page<Product> | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    api
      .get<Page<Product>>("/products/", { params: { search, page }, signal: controller.signal })
      .then((response) => {
        setData(response.data);
        setError("");
      })
      .catch(() => {
        if (!controller.signal.aborted) setError("Məhsulları yükləmək olmadı.");
      });
    return () => controller.abort();
  }, [search, page]);

  return (
    <>
      <h1>Meyvə mağazası</h1>
      <input
        aria-label="Axtarış"
        placeholder="Axtar..."
        value={search}
        onChange={(event) => {
          setSearch(event.target.value);
          setPage(1);
        }}
      />

      {error && <p className="error">{error}</p>}
      {!error && !data && <p>Yüklənir...</p>}
      {data && data.count === 0 && <p>Heç nə tapılmadı.</p>}

      {data && (
        <>
          <ul>
            {data.results.map((product) => (
              <li key={product.id}>
                <small>{product.category_name}</small>
                <strong><Link to={`/product/${product.id}`}>{product.name}</Link></strong>
                <span>{product.price} AZN</span>
                <span>{product.stock > 0 ? `Stokda: ${product.stock}` : "Bitib"}</span>
              </li>
            ))}
          </ul>
          <nav>
            <button disabled={!data.previous} onClick={() => setPage(page - 1)}>
              Əvvəlki
            </button>
            <span>Səhifə {page}</span>
            <button disabled={!data.next} onClick={() => setPage(page + 1)}>
              Növbəti
            </button>
          </nav>
        </>
      )}
    </>
  );
}
