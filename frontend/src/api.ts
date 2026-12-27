import axios from "axios";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 5000,
});

export type Product = {
  id: number;
  name: string;
  price: string;
  stock: number;
  category_name: string;
};

export type Page<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

export type Review = { id: number; user: string; rating: number; text: string };
export type Order = { id: number; status_name: string; total: string; items: { name: string; quantity: number }[] };
