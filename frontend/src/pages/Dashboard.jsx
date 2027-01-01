import { useEffect, useState } from "react";
import { Card, CardContent, Stack, Typography } from "@mui/material";
import api from "../api.js";

export default function Dashboard() {
  const [data, setData] = useState(null);
  useEffect(() => { api.get("/dashboard").then((res) => setData(res.data)); }, []);
  if (!data) return <Typography>Loading...</Typography>;
  const { outstanding, ...groups } = data;

  return (
    <Stack direction="row" sx={{ flexWrap: "wrap", gap: 2 }}>
      <Card sx={{ minWidth: 220 }}>
        <CardContent>
          <Typography variant="h6">Outstanding</Typography>
          <Typography variant="h4">₹{outstanding}</Typography>
        </CardContent>
      </Card>
      {Object.entries(groups).map(([title, counts]) => (
        <Card key={title} sx={{ minWidth: 220 }}>
          <CardContent>
            <Typography variant="h6" sx={{ textTransform: "capitalize" }}>{title}</Typography>
            {Object.entries(counts).map(([label, total]) => (
              <Typography key={label}>{label}: {total}</Typography>
            ))}
          </CardContent>
        </Card>
      ))}
    </Stack>
  );
}
