import { Navigate, Route, Routes } from "react-router-dom";
import { Typography } from "@mui/material";
import Layout from "./components/Layout.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import { MENU } from "./menu.js";
import Clients from "./pages/Clients.jsx";
import Services from "./pages/Services.jsx";
import Enquiries from "./pages/Enquiries.jsx";
import Leads from "./pages/Leads.jsx";
import Quotations from "./pages/Quotations.jsx";
import Projects from "./pages/Projects.jsx";

const PAGES = { "/clients": <Clients />, "/services": <Services />, "/enquiries": <Enquiries />, "/leads": <Leads />,"/quotations": <Quotations />, "/projects": <Projects /> };

export default function App() {
  const role = localStorage.getItem("role");
  const allowed = MENU.filter((item) => item.roles.includes(role));

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route element={localStorage.getItem("token") ? <Layout items={allowed} /> : <Navigate to="/login" />}>
        {allowed.map((item) => (
          <Route key={item.path} path={item.path}
            element={PAGES[item.path] || <Typography variant="h5">{item.label} (coming next)</Typography>} />
        ))}
        <Route path="*" element={<Navigate to={allowed[0]?.path || "/login"} />} />
      </Route>
    </Routes>
  );
}
