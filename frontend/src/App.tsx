import { BrowserRouter, Link, Route, Routes } from "react-router";
import { useAuth } from "./auth";
import CartPage from "./CartPage";
import { useCart } from "./cart";
import Login from "./Login";
import Orders from "./Orders";
import ProductPage from "./ProductPage";
import ProtectedRoute from "./ProtectedRoute";
import Shop from "./Shop";

function Profile() {
  const { user } = useAuth();
  return (
    <>
      <h1>Salam, {user?.username}</h1>
      <p>Rolunuz: {user?.role === "admin" ? "admin" : "müştəri"}</p>
    </>
  );
}

export default function App() {
  const { user, logout } = useAuth();
  const { lines } = useCart();
  const count = lines.reduce((sum, line) => sum + line.quantity, 0);

  return (
    <BrowserRouter>
      <header>
        <Link to="/">Mağaza</Link>
        <Link to="/cart">Səbət ({count})</Link>
        <Link to="/orders">Sifarişlər</Link>
        <Link to="/profile">Profil</Link>
        <Link to="/admin">Admin</Link>
        {user ? <button onClick={logout}>Çıxış</button> : <Link to="/login">Daxil ol</Link>}
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Shop />} />
          <Route path="/login" element={<Login />} />
          <Route path="/product/:id" element={<ProductPage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route element={<ProtectedRoute />}>
            <Route path="/profile" element={<Profile />} />
            <Route path="/orders" element={<Orders />} />
          </Route>
          <Route element={<ProtectedRoute role="admin" />}>
            <Route path="/admin" element={<h1>Admin paneli</h1>} />
          </Route>
        </Routes>
      </main>
    </BrowserRouter>
  );
}
