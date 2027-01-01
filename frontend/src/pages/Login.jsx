import { useState } from "react";
import { Link } from "react-router-dom";
import { Alert, Button, Container, Stack, TextField, Typography } from "@mui/material";
import api from "../api.js";

export default function Login() {
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    try {
      const { data } = await api.post("/auth/login", form);
      localStorage.setItem("token", data.token);
      localStorage.setItem("role", data.role);
      localStorage.setItem("name", data.name);
      window.location.href = "/";
    } catch (err) {
      setError(err.response?.data?.error || "Cannot reach the server");
    }
  }

  return (
    <Container maxWidth="xs" sx={{ mt: 10 }}>
      <Stack component="form" spacing={2} onSubmit={submit}>
        <Typography variant="h5">TiwariTech 360 Login</Typography>
        {error && <Alert severity="error">{error}</Alert>}
        <TextField label="Email" name="email" type="email" required onChange={change} />
        <TextField label="Password" name="password" type="password" required onChange={change} />
        <Button type="submit" variant="contained">Login</Button>
        <Link to="/register">New client? Register</Link>
      </Stack>
    </Container>
  );
}
