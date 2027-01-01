import { useEffect, useState } from "react";
import { Button } from "@mui/material";
import api from "../api.js";
import ResourcePage from "../components/ResourcePage.jsx";

export default function Enquiries() {
  const [services, setServices] = useState([]);
  const isClient = localStorage.getItem("role") === "client";

  useEffect(() => {
    api.get("/services").then((res) =>
      setServices(res.data.map((s) => ({ value: s.id, label: s.name }))));
  }, []);

  const fields = [
    { name: "service_id", label: "Service", options: services },
    { name: "contact_name", label: "Contact name" },
    { name: "contact_email", label: "Contact email" },
    { name: "requirements", label: "Requirements" },
  ];

  return (
    <ResourcePage title="Enquiries" url="/enquiries"
      columns={["id", "service", "contact_name", "requirements", "status"]}
      fields={isClient ? fields : undefined}
      actions={isClient ? undefined : (row, send) => row.status === "new" && (
        <Button onClick={async () => {
          if (await send("post", "/leads", { enquiry_id: row.id })) alert("Lead created");
        }}>Create lead</Button>
      )} />
  );
}
