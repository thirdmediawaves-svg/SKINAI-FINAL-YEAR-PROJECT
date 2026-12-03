// App shell: public website pages, sign in / sign up, and the role-protected dashboards.
import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { session } from "./api.js";
import { Footer, Navbar, useLogout } from "./components/Layout.jsx";
import { navigate, usePath } from "./router.jsx";
import Home from "./pages/Home.jsx";
import HowItWorks from "./pages/HowItWorks.jsx";
import Features from "./pages/Features.jsx";
import Ingredients from "./pages/Ingredients.jsx";
import { Article, NotFound, SkinGuide } from "./pages/Guide.jsx";
import Pricing from "./pages/Pricing.jsx";
import About from "./pages/About.jsx";
import { Contact, FAQ } from "./pages/Help.jsx";
import Privacy from "./pages/Privacy.jsx";
import { ForgotPasswordPage, LoginPage, RegisterPage, ResetPasswordPage } from "./pages/Auth.jsx";
import UserDashboard from "./pages/UserDashboard.jsx";
import AdminDashboard from "./pages/AdminDashboard.jsx";

const PAGES = {
  "/": [Home, "Read your skin before you shop for it"], "/how-it-works": [HowItWorks, "How it works"], "/features": [Features, "Features"],
  "/ingredients": [Ingredients, "Ingredient library"], "/skin-guide": [SkinGuide, "Skin guide"], "/pricing": [Pricing, "Pricing"], "/about": [About, "About"],
  "/faq": [FAQ, "FAQ"], "/contact": [Contact, "Contact"], "/privacy": [Privacy, "Privacy and terms"],
};
const TITLES = { "/login": "Log in", "/register": "Sign up", "/forgot-password": "Reset password", "/reset-password": "New password",
  "/dashboard": "My dashboard", "/admin": "Admin dashboard" };

function Redirect({ to }) {
  useEffect(() => { navigate(to); }, [to]);
  return null;
}

function App() {
  const raw = usePath();
  const path = raw.length > 1 ? raw.replace(/\/$/, "") : raw;
  const [user, setUser] = useState(session.token ? session.user : null);
  const logout = useLogout(setUser);

  useEffect(() => {
    const expired = () => setUser(null);
    const updated = () => setUser(session.user);
    window.addEventListener("session-expired", expired);
    window.addEventListener("session-updated", updated);
    return () => { window.removeEventListener("session-expired", expired); window.removeEventListener("session-updated", updated); };
  }, []);
  useEffect(() => {
    const t = path.startsWith("/skin-guide/") ? "Skin guide" : PAGES[path]?.[1] || TITLES[path] || "Page not found";
    document.title = `${t} | SkinAI`;
  }, [path]);

  if (path === "/login") return user ? <Redirect to={user.role === "admin" ? "/admin" : "/dashboard"} /> : <LoginPage onLogin={setUser} />;
  if (path === "/register") return user ? <Redirect to="/dashboard" /> : <RegisterPage />;
  if (path === "/forgot-password") return <ForgotPasswordPage />;
  if (path === "/reset-password") return <ResetPasswordPage />;

  let page;
  if (path === "/dashboard" || path === "/admin") {
    if (!user) page = <Redirect to="/login" />;                                       // protected route
    else if (path === "/admin" && user.role !== "admin") page = <Redirect to="/dashboard" />;
    else if (path === "/dashboard" && user.role === "admin") page = <Redirect to="/admin" />;
    else page = <div className="app">{user.role === "admin" ? <AdminDashboard /> : <UserDashboard user={user} />}</div>;
  } else if (path.startsWith("/skin-guide/")) {
    page = <Article slug={path.split("/")[2]} />;
  } else {
    const P = PAGES[path]?.[0] || NotFound;
    page = <P />;
  }
  return (
    <>
      <Navbar user={user} onLogout={logout} />
      <main key={path}>{page}</main>
      <Footer />
    </>
  );
}

createRoot(document.getElementById("root")).render(<App />);
