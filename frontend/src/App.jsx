import { Navigate, Route, Routes } from "react-router-dom";
import { Typography } from "@mui/material";
import Layout from "./components/Layout.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import { MENU } from "./menu.js";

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
            element={<Typography variant="h5">{item.label} (step 6)</Typography>} />
        ))}
        <Route path="*" element={<Navigate to={allowed[0]?.path || "/login"} />} />
      </Route>
    </Routes>
  );
}
