import { useCallback, useEffect, useState } from "react";
import { Alert, Button, MenuItem, Paper, Stack, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, TextField, Typography } from "@mui/material";
import api from "../api.js";

// One page = title + optional "add" form + table
export default function ResourcePage({ title, url, columns, fields, postUrl, actions }) {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState({});
  const [error, setError] = useState("");

  const fail = (err) => setError(err.response?.data?.error || "Request failed");

  const load = useCallback(() => {
    api.get(url).then((res) => setRows(res.data)).catch(fail);
  }, [url]);

  useEffect(() => { load(); }, [load]);

  // Used by the form and by row buttons
  async function send(method, path, data) {
    try {
      setError("");
      await api[method](path, data);
      load();
      return true;
    } catch (err) {
      fail(err);
      return false;
    }
  }

  async function submit(e) {
    e.preventDefault();
    if (await send("post", postUrl || url, form)) setForm({});
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h5">{title}</Typography>
      {error && <Alert severity="error">{error}</Alert>}
      {fields && (
        <Stack component="form" direction="row" sx={{ flexWrap: "wrap", gap: 2 }} onSubmit={submit}>
          {fields.map((f) => (
            <TextField key={f.name} label={f.label} size="small" required={!f.optional} type={f.type} sx={{ minWidth: 220 }}
              slotProps={f.type === "date" ? { inputLabel: { shrink: true } } : undefined}
              select={!!f.options} value={form[f.name] || ""}
              onChange={(e) => setForm({ ...form, [f.name]: e.target.value })}>
              {f.options?.map((o) => <MenuItem key={o.value} value={o.value}>{o.label}</MenuItem>)}
            </TextField>
          ))}
          <Button type="submit" variant="contained">Add</Button>
        </Stack>
      )}
      <TableContainer component={Paper}>
        <Table size="small">
          <TableHead>
            <TableRow>
              {columns.map((c) => <TableCell key={c}>{c.replaceAll("_", " ")}</TableCell>)}
              {actions && <TableCell>action</TableCell>}
            </TableRow>
          </TableHead>
          <TableBody>
            {rows.map((row) => (
              <TableRow key={row.id}>
                {columns.map((c) => <TableCell key={c}>{String(row[c] ?? "-")}</TableCell>)}
                {actions && <TableCell>{actions(row, send)}</TableCell>}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Stack>
  );
}

export function Choice({ value, options, onChange }) {
  return (
    <TextField select size="small" value={value} onChange={(e) => onChange(e.target.value)} sx={{ minWidth: 140 }}>
      {options.map((o) => <MenuItem key={o} value={o}>{o}</MenuItem>)}
    </TextField>
  );
}
