import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Alert, Button, Container, Stack, TextField, Typography } from "@mui/material";
import api from "../api.js";

const FIELDS = [
  ["company", "Company name", "text"],
  ["name", "Your name", "text"],
  ["email", "Email", "email"],
  ["password", "Password", "password"],
];

export default function Register() {
  const [form, setForm] = useState({});
  const [error, setError] = useState("");
  const navigate = useNavigate();

  async function submit(e) {
    e.preventDefault();
    try {
      await api.post("/auth/register", form);
      navigate("/login");
    } catch (err) {
      setError(err.response?.data?.error || "Cannot reach the server");
    }
  }

  return (
    <Container maxWidth="xs" sx={{ mt: 8 }}>
      <Stack component="form" spacing={2} onSubmit={submit}>
        <Typography variant="h5">Client Registration</Typography>
        {error && <Alert severity="error">{error}</Alert>}
        {FIELDS.map(([name, label, type]) => (
          <TextField key={name} label={label} type={type} required
            onChange={(e) => setForm({ ...form, [name]: e.target.value })} />
        ))}
        <Button type="submit" variant="contained">Register</Button>
        <Link to="/login">Back to login</Link>
      </Stack>
    </Container>
  );
}
