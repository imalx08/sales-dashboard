import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { ResponsiveContainer, LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip } from "recharts";
import "./style.css";

const rs = (n) => "₹" + Math.round(n).toLocaleString("en-IN");
const blank = { order_date: "2025-12-01", customer: "", region: "South", product: "", category: "", quantity: 1, revenue: "" };

async function api(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const { detail } = await res.json().catch(() => ({}));
    throw new Error(typeof detail === "string" ? detail : "Request failed. Check your input.");
  }
  return res.status === 204 ? null : res.json();
}

function App() {
  const [region, setRegion] = useState("");
  const [data, setData] = useState(null);
  const [orders, setOrders] = useState([]);
  const [form, setForm] = useState(blank);
  const [error, setError] = useState("");

  async function load() {
    const [s, o] = await Promise.all([api("/api/summary?region=" + encodeURIComponent(region)), api("/api/orders")]);
    setData(s); setOrders(o);
  }
  const act = async (fn) => {
    try { setError(""); await fn(); await load(); } catch (e) { setError(e.message); }
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, [region]);
  if (!data) return <main>{error || "Loading sales..."}</main>;

  const submit = (e) => {
    e.preventDefault();
    act(async () => {
      const { id, ...body } = form;
      await api("/api/orders" + (id ? "/" + id : ""), { method: id ? "PUT" : "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      setForm(blank);
    });
  };
  const upload = (file) => {
    const body = new FormData(); body.append("file", file);
    act(() => api("/api/upload", { method: "POST", body }));
  };

  return (
    <main>
      <header>
        <h1>Retail sales</h1>
        <select aria-label="Region" value={region} onChange={(e) => setRegion(e.target.value)}>
          <option value="">All regions</option>
          {data.regions.map((r) => <option key={r}>{r}</option>)}
        </select>
        <label>Upload CSV <input type="file" accept=".csv" onChange={(e) => e.target.files[0] && upload(e.target.files[0])} /></label>
        <a href={"/api/report?region=" + encodeURIComponent(region)}>Download Excel report</a>
      </header>
      {error && <p role="alert">{error}</p>}
      <dl>
        {[["Revenue", rs(data.kpi.revenue)], ["Orders", data.kpi.orders], ["Customers", data.kpi.customers]].map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}
      </dl>
      <h2>Monthly revenue</h2>
      <ResponsiveContainer height={260}>
        <LineChart data={data.monthly}><XAxis dataKey="name" /><YAxis width={90} tickFormatter={rs} /><Tooltip formatter={rs} /><Line dataKey="revenue" stroke="#0f766e" strokeWidth={3} /></LineChart>
      </ResponsiveContainer>
      {[["Top products", data.products], ["Top customers", data.customers]].map(([title, rows]) => (
        <section key={title}>
          <h2>{title}</h2>
          <ResponsiveContainer height={rows.length * 34 + 20}>
            <BarChart data={rows} layout="vertical"><XAxis type="number" hide /><YAxis type="category" dataKey="name" width={100} /><Tooltip formatter={rs} /><Bar dataKey="revenue" fill="#0f766e" /></BarChart>
          </ResponsiveContainer>
        </section>
      ))}
      <h2>{form.id ? "Edit order " + form.id : "Add order"}</h2>
      <form onSubmit={submit}>
        {Object.keys(blank).map((k) => (
          <input key={k} aria-label={k} placeholder={k.replace("_", " ")} required step="any"
            type={k === "order_date" ? "date" : k === "quantity" || k === "revenue" ? "number" : "text"}
            value={form[k]} onChange={(e) => setForm({ ...form, [k]: e.target.value })} />
        ))}
        <button>{form.id ? "Save order" : "Add order"}</button>
      </form>
      <div className="scroll"><table><tbody>
        {orders.map((o) => (
          <tr key={o.id}>
            <td>{o.order_date}</td><td>{o.customer}</td><td>{o.region}</td><td>{o.product}</td><td>{o.quantity}</td><td>{rs(o.revenue)}</td>
            <td><button onClick={() => setForm(o)}>Edit</button> <button onClick={() => act(() => api("/api/orders/" + o.id, { method: "DELETE" }))}>Delete</button></td>
          </tr>
        ))}
      </tbody></table></div>
    </main>
  );
}
createRoot(document.getElementById("root")).render(<App />);
